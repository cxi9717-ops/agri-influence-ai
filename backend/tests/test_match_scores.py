from decimal import Decimal

import pytest

from app.enums import CampaignObjective, FarmSizeUnit, SocialPlatform
from app.models import (
    Campaign,
    CampaignTargetCountry,
    CampaignTargetPlatform,
    CampaignTargetRegion,
    ContentCategory,
    Crop,
    FarmType,
    Influencer,
    InfluencerPlatform,
    TractorBrand,
)
from app.services.match_scores import (
    calculate_match_score,
    evaluate_geographic_eligibility,
)


def make_campaign() -> Campaign:
    return Campaign(
        id=1,
        name="Demo Campaign",
        product="Demo Product",
        objective=CampaignObjective.BRAND_AWARENESS,
    )


def make_influencer() -> Influencer:
    return Influencer(
        id=2,
        name="Demo Influencer",
        country_code="US",
        region="Iowa",
        language_code="en",
    )


def crop(record_id: int, name: str) -> Crop:
    return Crop(id=record_id, name=name, slug=name.casefold().replace(" ", "-"))


def category(record_id: int, name: str) -> ContentCategory:
    return ContentCategory(
        id=record_id,
        name=name,
        slug=name.casefold().replace(" ", "-"),
    )


def account(
    platform: SocialPlatform,
    *,
    followers: int | None = None,
    engagement: str | None = None,
    suffix: str = "one",
) -> InfluencerPlatform:
    return InfluencerPlatform(
        platform=platform,
        profile_url=f"https://example.com/{platform.value}/{suffix}",
        handle=f"demo-{suffix}",
        followers=followers,
        engagement_rate=Decimal(engagement) if engagement is not None else None,
    )


def target_platform(campaign: Campaign, platform: SocialPlatform) -> None:
    campaign.target_platforms.append(CampaignTargetPlatform(platform=platform))


def test_geographic_eligibility_accepts_normalized_region_match() -> None:
    campaign = make_campaign()
    campaign.target_countries = [CampaignTargetCountry(country_code="US")]
    campaign.target_regions = [
        CampaignTargetRegion(country_code="US", region="  Prince   Edward Island ")
    ]
    influencer = make_influencer()
    influencer.region = "prince edward island"

    eligible, reasons = evaluate_geographic_eligibility(campaign, influencer)

    assert eligible is True
    assert "matches a targeted campaign region" in reasons[0]


def test_geographic_eligibility_rejects_country_or_region_mismatch() -> None:
    campaign = make_campaign()
    campaign.target_countries = [CampaignTargetCountry(country_code="US")]
    campaign.target_regions = [CampaignTargetRegion(country_code="US", region="Iowa")]
    influencer = make_influencer()
    influencer.region = "Texas"

    result = calculate_match_score(campaign, influencer)

    assert result.eligible is False
    assert result.total_score is None
    assert result.breakdown is None


def test_no_geographic_restrictions_allow_influencer() -> None:
    campaign = make_campaign()
    influencer = make_influencer()
    influencer.region = None

    eligible, reasons = evaluate_geographic_eligibility(campaign, influencer)

    assert eligible is True
    assert reasons == ["Campaign has no geographic restrictions."]


def test_missing_region_is_ineligible_when_region_is_required() -> None:
    campaign = make_campaign()
    campaign.target_countries = [CampaignTargetCountry(country_code="US")]
    campaign.target_regions = [CampaignTargetRegion(country_code="US", region="Iowa")]
    influencer = make_influencer()
    influencer.region = None

    eligible, reasons = evaluate_geographic_eligibility(campaign, influencer)

    assert eligible is False
    assert "region is missing" in reasons[0]


@pytest.mark.parametrize(
    ("influencer_crop_ids", "expected"),
    [([1, 2], 10.0), ([1], 5.0), ([3], 0.0)],
)
def test_crop_fit_full_partial_and_none(
    influencer_crop_ids: list[int],
    expected: float,
) -> None:
    campaign = make_campaign()
    campaign.target_crops = [crop(1, "Corn"), crop(2, "Soybeans")]
    influencer = make_influencer()
    influencer.crops = [crop(record_id, f"Crop {record_id}") for record_id in influencer_crop_ids]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.crop.score == expected


@pytest.mark.parametrize(
    ("influencer_category_ids", "expected"),
    [([1, 2], 20.0), ([2], 10.0)],
)
def test_content_category_fit_full_and_partial(
    influencer_category_ids: list[int],
    expected: float,
) -> None:
    campaign = make_campaign()
    campaign.target_content_categories = [
        category(1, "AgTech"),
        category(2, "Tractor Reviews"),
    ]
    influencer = make_influencer()
    influencer.content_categories = [
        category(record_id, f"Category {record_id}")
        for record_id in influencer_category_ids
    ]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.content_category.score == expected


def test_multiple_accounts_on_one_platform_count_as_one_platform_match() -> None:
    campaign = make_campaign()
    target_platform(campaign, SocialPlatform.YOUTUBE)
    target_platform(campaign, SocialPlatform.INSTAGRAM)
    influencer = make_influencer()
    influencer.platforms = [
        account(SocialPlatform.YOUTUBE, suffix="one"),
        account(SocialPlatform.YOUTUBE, suffix="two"),
    ]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.platform.score == 7.5


def test_all_target_platforms_receive_full_platform_fit() -> None:
    campaign = make_campaign()
    target_platform(campaign, SocialPlatform.YOUTUBE)
    target_platform(campaign, SocialPlatform.INSTAGRAM)
    influencer = make_influencer()
    influencer.platforms = [
        account(SocialPlatform.YOUTUBE, suffix="youtube"),
        account(SocialPlatform.INSTAGRAM, suffix="instagram"),
    ]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.platform.score == 15.0
    assert result.breakdown.platform.maximum_score == 15.0


def test_no_target_platforms_matched_receives_zero_platform_fit() -> None:
    campaign = make_campaign()
    target_platform(campaign, SocialPlatform.YOUTUBE)
    target_platform(campaign, SocialPlatform.INSTAGRAM)
    influencer = make_influencer()
    influencer.platforms = [account(SocialPlatform.FACEBOOK)]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.platform.score == 0.0
    assert result.breakdown.platform.maximum_score == 15.0


@pytest.mark.parametrize(
    ("minimum", "maximum", "followers", "expected"),
    [
        (10_000, 100_000, 50_000, 30.0),
        (10_000, 100_000, 5_000, 15.0),
        (10_000, 100_000, 200_000, 15.0),
        (10_000, None, 5_000, 15.0),
        (10_000, None, 20_000, 30.0),
        (None, 100_000, 50_000, 30.0),
        (None, 100_000, 200_000, 15.0),
        (10_000, 100_000, 0, 0.0),
    ],
)
def test_follower_range_rules(
    minimum: int | None,
    maximum: int | None,
    followers: int,
    expected: float,
) -> None:
    campaign = make_campaign()
    campaign.preferred_min_followers = minimum
    campaign.preferred_max_followers = maximum
    influencer = make_influencer()
    influencer.platforms = [account(SocialPlatform.YOUTUBE, followers=followers)]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.follower_range.score == expected


def test_follower_fit_uses_highest_targeted_account_and_ignores_untargeted() -> None:
    campaign = make_campaign()
    campaign.preferred_min_followers = 10_000
    campaign.preferred_max_followers = 100_000
    target_platform(campaign, SocialPlatform.YOUTUBE)
    influencer = make_influencer()
    influencer.platforms = [
        account(SocialPlatform.YOUTUBE, followers=20_000, suffix="one"),
        account(SocialPlatform.YOUTUBE, followers=50_000, suffix="two"),
        account(SocialPlatform.INSTAGRAM, followers=500_000, suffix="three"),
    ]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.follower_range.score == 30.0
    assert "50,000" in result.breakdown.follower_range.reasons[0]


def test_missing_follower_data_scores_zero_when_campaign_has_limits() -> None:
    campaign = make_campaign()
    campaign.preferred_min_followers = 10_000
    influencer = make_influencer()
    influencer.platforms = [account(SocialPlatform.YOUTUBE, followers=None)]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.follower_range.score == 0.0
    assert "No follower data" in result.breakdown.follower_range.reasons[0]


@pytest.mark.parametrize(
    ("engagement", "expected"),
    [
        ("5.00", 20.0),
        ("4.99", 16.0),
        ("3.00", 16.0),
        ("2.99", 12.0),
        ("1.50", 12.0),
        ("1.49", 6.0),
        ("0.01", 6.0),
        ("0.00", 0.0),
    ],
)
def test_engagement_scoring_bands(engagement: str, expected: float) -> None:
    campaign = make_campaign()
    influencer = make_influencer()
    influencer.platforms = [account(SocialPlatform.YOUTUBE, engagement=engagement)]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.engagement.score == expected


def test_missing_engagement_data_scores_zero() -> None:
    result = calculate_match_score(make_campaign(), make_influencer())

    assert result.breakdown is not None
    assert result.breakdown.engagement.score == 0.0


def test_engagement_averages_within_platform_before_averaging_platforms() -> None:
    campaign = make_campaign()
    influencer = make_influencer()
    influencer.platforms = [
        account(SocialPlatform.YOUTUBE, engagement="8", suffix="one"),
        account(SocialPlatform.YOUTUBE, engagement="2", suffix="two"),
        account(SocialPlatform.INSTAGRAM, engagement="3", suffix="three"),
    ]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.engagement.score == 16.0
    assert "4.00%" in result.breakdown.engagement.reasons[0]


@pytest.mark.parametrize("populated_count", range(6))
def test_profile_completeness_from_zero_to_five(populated_count: int) -> None:
    influencer = make_influencer()
    if populated_count >= 1:
        influencer.farm_types = [FarmType(id=1, name="Row Crop", slug="row-crop")]
    if populated_count >= 2:
        influencer.farm_size = Decimal("500")
        influencer.farm_size_unit = FarmSizeUnit.ACRES
    if populated_count >= 3:
        influencer.crops = [crop(1, "Corn")]
    if populated_count >= 4:
        influencer.tractor_brands = [
            TractorBrand(id=1, name="Demo Tractor", slug="demo-tractor")
        ]
    if populated_count >= 5:
        influencer.content_categories = [category(1, "AgTech")]

    result = calculate_match_score(make_campaign(), influencer)

    assert result.breakdown is not None
    assert result.breakdown.profile_completeness.score == float(populated_count)


def test_unrestricted_dimensions_receive_full_points_and_total_is_bounded() -> None:
    campaign = make_campaign()
    influencer = make_influencer()
    influencer.farm_types = [FarmType(id=1, name="Row Crop", slug="row-crop")]
    influencer.farm_size = Decimal("500")
    influencer.farm_size_unit = FarmSizeUnit.ACRES
    influencer.crops = [crop(1, "Corn")]
    influencer.tractor_brands = [
        TractorBrand(id=1, name="Demo Tractor", slug="demo-tractor")
    ]
    influencer.content_categories = [category(1, "AgTech")]
    influencer.platforms = [account(SocialPlatform.YOUTUBE, engagement="5")]

    result = calculate_match_score(campaign, influencer)

    assert result.breakdown is not None
    assert result.breakdown.crop.score == 10.0
    assert result.breakdown.content_category.score == 20.0
    assert result.breakdown.platform.score == 15.0
    assert result.breakdown.follower_range.score == 30.0
    assert result.total_score == 100.0
    assert result.scoring_version == "v1"
