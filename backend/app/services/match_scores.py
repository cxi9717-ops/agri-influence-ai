from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Campaign, Influencer
from app.schemas import MatchScoreBreakdown, MatchScoreResponse, ScoreDimension

SCORING_VERSION = "v1"
TWO_PLACES = Decimal("0.01")


class InfluencerNotFoundError(Exception):
    pass


class CampaignNotFoundError(Exception):
    pass


def _round(value: Decimal) -> Decimal:
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def _dimension(score: Decimal, maximum: int, reasons: list[str]) -> ScoreDimension:
    bounded = min(Decimal(maximum), max(Decimal(0), score))
    return ScoreDimension(
        score=float(_round(bounded)),
        maximum_score=float(maximum),
        reasons=reasons,
    )


def _normalize_country(value: str | None) -> str | None:
    normalized = value.strip().upper() if value else ""
    return normalized or None


def _normalize_region(value: str | None) -> str | None:
    normalized = " ".join(value.split()).casefold() if value else ""
    return normalized or None


def evaluate_geographic_eligibility(
    campaign: Campaign,
    influencer: Influencer,
) -> tuple[bool, list[str]]:
    target_countries = {
        country
        for target in campaign.target_countries
        if (country := _normalize_country(target.country_code)) is not None
    }
    regions_by_country: dict[str, set[str]] = defaultdict(set)
    region_labels_by_country: dict[str, list[str]] = defaultdict(list)
    for target in campaign.target_regions:
        country = _normalize_country(target.country_code)
        region = _normalize_region(target.region)
        if country and region:
            target_countries.add(country)
            regions_by_country[country].add(region)
            region_labels_by_country[country].append(target.region.strip())

    if not target_countries:
        return True, ["Campaign has no geographic restrictions."]

    influencer_country = _normalize_country(influencer.country_code)
    if influencer_country is None:
        return False, ["Campaign has geographic restrictions, but influencer country is missing."]
    if influencer_country not in target_countries:
        return False, [f"Influencer country {influencer_country} is not targeted by this campaign."]

    required_regions = regions_by_country.get(influencer_country, set())
    if not required_regions:
        return True, [
            f"Influencer country {influencer_country} matches a target country with no regional restriction."
        ]

    influencer_region = _normalize_region(influencer.region)
    if influencer_region is None:
        return False, [
            f"Campaign requires a region match in {influencer_country}, but influencer region is missing."
        ]
    if influencer_region not in required_regions:
        targets = ", ".join(sorted(set(region_labels_by_country[influencer_country])))
        return False, [
            f"Influencer region {influencer.region.strip()}, {influencer_country} does not match targeted regions: {targets}."
        ]
    return True, [
        f"Influencer region {influencer.region.strip()}, {influencer_country} matches a targeted campaign region."
    ]


def _lookup_fit(
    target_records: list,
    influencer_records: list,
    maximum: int,
    label: str,
) -> ScoreDimension:
    if not target_records:
        return _dimension(
            Decimal(maximum),
            maximum,
            [f"Campaign has no {label} restriction."],
        )
    target_by_id = {record.id: record.name for record in target_records}
    influencer_ids = {record.id for record in influencer_records}
    matched_ids = target_by_id.keys() & influencer_ids
    score = Decimal(maximum) * Decimal(len(matched_ids)) / Decimal(len(target_by_id))
    matched_names = sorted(target_by_id[record_id] for record_id in matched_ids)
    missing_names = sorted(
        name for record_id, name in target_by_id.items() if record_id not in matched_ids
    )
    reasons = [
        f"Matched {len(matched_ids)} of {len(target_by_id)} targeted {label}: "
        + (", ".join(matched_names) if matched_names else "none")
        + "."
    ]
    if missing_names:
        reasons.append(f"Unmatched targeted {label}: {', '.join(missing_names)}.")
    return _dimension(score, maximum, reasons)


def _platform_fit(campaign: Campaign, influencer: Influencer) -> ScoreDimension:
    targets = {target.platform for target in campaign.target_platforms}
    if not targets:
        return _dimension(
            Decimal(15), 15, ["Campaign has no platform restriction."]
        )
    available = {account.platform for account in influencer.platforms}
    matched = targets & available
    score = Decimal(15) * Decimal(len(matched)) / Decimal(len(targets))
    names = ", ".join(sorted(platform.value for platform in matched)) or "none"
    return _dimension(
        score,
        15,
        [f"Matched {len(matched)} of {len(targets)} targeted platforms: {names}."],
    )


def _eligible_accounts(campaign: Campaign, influencer: Influencer) -> list:
    targets = {target.platform for target in campaign.target_platforms}
    if not targets:
        return list(influencer.platforms)
    return [account for account in influencer.platforms if account.platform in targets]


def _follower_fit(campaign: Campaign, influencer: Influencer) -> ScoreDimension:
    minimum = campaign.preferred_min_followers
    maximum = campaign.preferred_max_followers
    if minimum is None and maximum is None:
        return _dimension(
            Decimal(30), 30, ["Campaign has no preferred follower limits."]
        )

    follower_values = [
        account.followers
        for account in _eligible_accounts(campaign, influencer)
        if account.followers is not None
    ]
    if not follower_values:
        return _dimension(
            Decimal(0), 30, ["No follower data is available on eligible platform accounts."]
        )

    followers = max(follower_values)
    if minimum is not None and followers < minimum:
        score = Decimal(0) if minimum == 0 else Decimal(30) * Decimal(followers) / Decimal(minimum)
        reason = f"Highest eligible follower count {followers:,} is below the preferred minimum {minimum:,}."
    elif maximum is not None and followers > maximum:
        score = Decimal(30) * Decimal(maximum) / Decimal(followers)
        reason = f"Highest eligible follower count {followers:,} is above the preferred maximum {maximum:,}."
    else:
        score = Decimal(30)
        reason = f"Highest eligible follower count {followers:,} is within the preferred range."
    return _dimension(score, 30, [reason])


def _engagement_fit(campaign: Campaign, influencer: Influencer) -> ScoreDimension:
    values_by_platform: dict[object, list[Decimal]] = defaultdict(list)
    for account in _eligible_accounts(campaign, influencer):
        if account.engagement_rate is not None:
            values_by_platform[account.platform].append(Decimal(account.engagement_rate))
    if not values_by_platform:
        return _dimension(
            Decimal(0), 20, ["No engagement data is available on eligible platform accounts."]
        )

    platform_averages = [
        sum(values, Decimal(0)) / Decimal(len(values))
        for values in values_by_platform.values()
    ]
    average = sum(platform_averages, Decimal(0)) / Decimal(len(platform_averages))
    if average >= Decimal("5"):
        score = Decimal(20)
    elif average >= Decimal("3"):
        score = Decimal(16)
    elif average >= Decimal("1.5"):
        score = Decimal(12)
    elif average > 0:
        score = Decimal(6)
    else:
        score = Decimal(0)
    return _dimension(
        score,
        20,
        [
            f"Platform-balanced eligible engagement rate is {_round(average)}% across {len(platform_averages)} platform(s)."
        ],
    )


def _profile_completeness(influencer: Influencer) -> ScoreDimension:
    checks = [
        (bool(influencer.farm_types), "farm type"),
        (
            influencer.farm_size is not None and influencer.farm_size_unit is not None,
            "farm size and unit",
        ),
        (bool(influencer.crops), "crops"),
        (bool(influencer.tractor_brands), "tractor brands"),
        (bool(influencer.content_categories), "content categories"),
    ]
    populated = [label for present, label in checks if present]
    missing = [label for present, label in checks if not present]
    reasons = [
        f"Populated {len(populated)} of 5 agricultural profile areas: "
        + (", ".join(populated) if populated else "none")
        + "."
    ]
    if missing:
        reasons.append(f"Missing profile areas: {', '.join(missing)}.")
    return _dimension(Decimal(len(populated)), 5, reasons)


def calculate_match_score(
    campaign: Campaign,
    influencer: Influencer,
) -> MatchScoreResponse:
    eligible, eligibility_reasons = evaluate_geographic_eligibility(
        campaign, influencer
    )
    if not eligible:
        return MatchScoreResponse(
            campaign_id=campaign.id,
            influencer_id=influencer.id,
            eligible=False,
            eligibility_reasons=eligibility_reasons,
            total_score=None,
            scoring_version=SCORING_VERSION,
            breakdown=None,
        )

    breakdown = MatchScoreBreakdown(
        crop=_lookup_fit(campaign.target_crops, influencer.crops, 10, "crops"),
        content_category=_lookup_fit(
            campaign.target_content_categories,
            influencer.content_categories,
            20,
            "content categories",
        ),
        platform=_platform_fit(campaign, influencer),
        follower_range=_follower_fit(campaign, influencer),
        engagement=_engagement_fit(campaign, influencer),
        profile_completeness=_profile_completeness(influencer),
    )
    scores = [
        breakdown.crop.score,
        breakdown.content_category.score,
        breakdown.platform.score,
        breakdown.follower_range.score,
        breakdown.engagement.score,
        breakdown.profile_completeness.score,
    ]
    total = min(Decimal(100), max(Decimal(0), sum(Decimal(str(score)) for score in scores)))
    return MatchScoreResponse(
        campaign_id=campaign.id,
        influencer_id=influencer.id,
        eligible=True,
        eligibility_reasons=eligibility_reasons,
        total_score=float(_round(total)),
        scoring_version=SCORING_VERSION,
        breakdown=breakdown,
    )


def get_match_score(
    session: Session,
    campaign_id: int,
    influencer_id: int,
) -> MatchScoreResponse:
    campaign = session.scalar(
        select(Campaign)
        .where(Campaign.id == campaign_id)
        .options(
            selectinload(Campaign.target_countries),
            selectinload(Campaign.target_regions),
            selectinload(Campaign.target_crops),
            selectinload(Campaign.target_platforms),
            selectinload(Campaign.target_content_categories),
        )
    )
    if campaign is None:
        raise CampaignNotFoundError(f"Campaign {campaign_id} was not found")

    influencer = session.scalar(
        select(Influencer)
        .where(Influencer.id == influencer_id)
        .options(
            selectinload(Influencer.platforms),
            selectinload(Influencer.farm_types),
            selectinload(Influencer.crops),
            selectinload(Influencer.tractor_brands),
            selectinload(Influencer.content_categories),
        )
    )
    if influencer is None:
        raise InfluencerNotFoundError(f"Influencer {influencer_id} was not found")
    return calculate_match_score(campaign, influencer)
