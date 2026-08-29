import { useState } from 'react'
import { Link } from 'react-router-dom'
import {
  type CampaignRecommendation,
  type MatchScoreBreakdown,
  type RecommendationPlatform,
} from '../../api/campaigns'
import { compactNumber, PLATFORM_LABELS } from '../influencers/presentation'
import { useCampaignRecommendations } from './useCampaignRecommendations'
import type { Collaboration } from '../../api/collaborations'
import { CollaborationDialog } from '../collaborations/CollaborationDialog'
import { CollaborationForm } from '../collaborations/CollaborationForm'

const breakdownLabels: Array<[keyof MatchScoreBreakdown, string]> = [
  ['crop', 'Crop Fit'],
  ['content_category', 'Content Category Relevance'],
  ['platform', 'Platform Fit'],
  ['follower_range', 'Follower Range Fit'],
  ['engagement', 'Engagement Quality'],
  ['profile_completeness', 'Profile Completeness'],
]

function highestFollowerAccount(
  platforms: RecommendationPlatform[],
): RecommendationPlatform | null {
  return platforms.reduce<RecommendationPlatform | null>((highest, account) => {
    if (account.followers === null) return highest
    if (highest === null || account.followers > (highest.followers ?? -1)) return account
    return highest
  }, null)
}

function RecommendationLoading() {
  return (
    <div className="grid gap-4 lg:grid-cols-2" aria-label="Loading recommended influencers">
      {Array.from({ length: 2 }, (_, index) => (
        <div key={index} className="animate-pulse rounded-xl border border-slate-200 bg-white p-5">
          <div className="h-5 w-48 rounded bg-slate-200" />
          <div className="mt-3 h-4 w-28 rounded bg-slate-100" />
          <div className="mt-6 grid grid-cols-3 gap-3">
            {Array.from({ length: 6 }, (__, itemIndex) => (
              <div key={itemIndex} className="h-14 rounded bg-slate-100" />
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}

function RecommendationMessage({
  title,
  description,
  actionLabel,
  onAction,
}: {
  title: string
  description: string
  actionLabel?: string
  onAction?: () => void
}) {
  return (
    <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-6 py-10 text-center">
      <h3 className="text-sm font-semibold text-slate-900">{title}</h3>
      <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-slate-500">{description}</p>
      {actionLabel && onAction ? (
        <button type="button" onClick={onAction} className="mt-4 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700">
          {actionLabel}
        </button>
      ) : null}
    </div>
  )
}

function RecommendationCard({
  recommendation,
  rank,
  campaignName,
  onStart,
}: {
  recommendation: CampaignRecommendation
  rank: number
  campaignName: string
  onStart: (recommendation: CampaignRecommendation) => void
}) {
  const followerAccount = highestFollowerAccount(recommendation.platforms)
  const location = recommendation.region
    ? `${recommendation.region}, ${recommendation.country}`
    : recommendation.country

  return (
    <article className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
        <div className="flex min-w-0 gap-3">
          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-emerald-50 text-sm font-semibold text-emerald-800">
            {rank}
          </span>
          <div className="min-w-0">
            <Link to={`/influencers/${recommendation.influencer_id}`} className="font-semibold text-slate-950 hover:text-emerald-700">
              {recommendation.name}
            </Link>
            <p className="mt-1 text-sm text-slate-500">{location}</p>
            <span className="mt-2 inline-flex rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-800">
              Geographically eligible
            </span>
          </div>
        </div>
        <div className="shrink-0 text-left sm:text-right">
          <p className="text-3xl font-semibold tabular-nums text-slate-950">
            {recommendation.total_score.toFixed(2)}
            <span className="text-sm font-medium text-slate-400"> / 100</span>
          </p>
          <p className="mt-1 text-xs uppercase tracking-wide text-slate-400">
            Match Score · {recommendation.scoring_version}
          </p>
        </div>
      </div>

      <div className="mt-5 grid gap-4 border-y border-slate-100 py-4 sm:grid-cols-2">
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-400">Relevant platforms</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {recommendation.platforms.length > 0 ? recommendation.platforms.map((account) => (
              <span key={account.id} className="rounded-md bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                {PLATFORM_LABELS[account.platform]} · @{account.handle}
              </span>
            )) : <span className="text-sm text-slate-400">No relevant accounts</span>}
          </div>
        </div>
        <div>
          <p className="text-xs font-medium uppercase tracking-wide text-slate-400">Highest eligible followers</p>
          <p className="mt-2 text-sm font-semibold tabular-nums text-slate-800">
            {followerAccount?.followers == null
              ? 'Not available'
              : `${compactNumber.format(followerAccount.followers)} · ${PLATFORM_LABELS[followerAccount.platform]}`}
          </p>
        </div>
      </div>

      <div className="mt-5 grid grid-cols-2 gap-2 sm:grid-cols-3">
        {breakdownLabels.map(([key, label]) => {
          const dimension = recommendation.breakdown[key]
          return (
            <div key={key} className="rounded-lg bg-slate-50 px-3 py-2.5">
              <p className="text-[11px] font-medium leading-4 text-slate-500">{label}</p>
              <p className="mt-1 text-sm font-semibold tabular-nums text-slate-900">
                {dimension.score.toFixed(2)} / {dimension.maximum_score}
              </p>
            </div>
          )
        })}
      </div>

      <div className="mt-5">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-400">Top match reasons</p>
        <ul className="mt-2 space-y-1.5 text-sm leading-5 text-slate-600">
          {recommendation.match_reasons.slice(0, 3).map((reason) => (
            <li key={reason} className="flex gap-2">
              <span className="text-emerald-600" aria-hidden="true">•</span>
              <span>{reason}</span>
            </li>
          ))}
        </ul>
      </div>
      <div className="mt-5 flex justify-end border-t border-slate-100 pt-4">
        <button
          type="button"
          onClick={() => onStart(recommendation)}
          className="rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800"
          aria-label={`Start collaboration with ${recommendation.name} for ${campaignName}`}
        >
          Start Collaboration
        </button>
      </div>
    </article>
  )
}

export function CampaignRecommendations({
  campaignId,
  campaignName,
}: {
  campaignId: number
  campaignName: string
}) {
  const { data, error, isLoading, retry } = useCampaignRecommendations(campaignId)
  const [selected, setSelected] = useState<CampaignRecommendation | null>(null)
  const [created, setCreated] = useState<Collaboration | null>(null)

  return (
    <section className="mt-8 border-t border-slate-200 pt-8" aria-labelledby="recommended-influencers-title">
      <div className="mb-5 flex flex-col justify-between gap-3 sm:flex-row sm:items-end">
        <div>
          <p className="text-sm font-medium text-emerald-700">Campaign matching</p>
          <h2 id="recommended-influencers-title" className="mt-1 text-2xl font-semibold tracking-tight text-slate-950">
            Recommended Influencers
          </h2>
          <p className="mt-2 text-sm text-slate-500">
            Geographically eligible influencers ranked by the deterministic Match Score.
          </p>
        </div>
        {!isLoading && !error ? (
          <button type="button" onClick={retry} className="self-start rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
            Refresh matches
          </button>
        ) : null}
      </div>

      {created ? (
        <div className="mb-5 flex flex-col justify-between gap-3 rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm text-emerald-900 sm:flex-row sm:items-center">
          <span>Collaboration started. The historical selection score was captured by the backend.</span>
          <Link to="/collaborations" className="font-semibold text-emerald-800 hover:text-emerald-950">View collaborations</Link>
        </div>
      ) : null}

      {isLoading ? (
        <RecommendationLoading />
      ) : error ? (
        <RecommendationMessage title="Recommendations could not be loaded" description={error} actionLabel="Try again" onAction={retry} />
      ) : data.length === 0 ? (
        <RecommendationMessage title="No eligible influencers found" description="No influencers currently satisfy this campaign’s geographic targeting. Update the campaign geography or add matching influencers to see recommendations." />
      ) : (
        <div className="grid gap-4 xl:grid-cols-2">
          {data.map((recommendation, index) => (
            <RecommendationCard
              key={recommendation.influencer_id}
              recommendation={recommendation}
              rank={index + 1}
              campaignName={campaignName}
              onStart={setSelected}
            />
          ))}
        </div>
      )}
      {selected ? (
        <CollaborationDialog
          title="Start collaboration"
          description="The campaign, influencer, and current Match Score are already selected. Add the initial agreement details below."
          onClose={() => setSelected(null)}
        >
          <CollaborationForm
            campaigns={[{ id: campaignId, name: campaignName }]}
            influencers={[{ id: selected.influencer_id, name: selected.name }]}
            presetCampaignId={campaignId}
            presetInfluencerId={selected.influencer_id}
            selectionScore={selected.total_score}
            onCancel={() => setSelected(null)}
            onSaved={(collaboration) => {
              setCreated(collaboration)
              setSelected(null)
            }}
          />
        </CollaborationDialog>
      ) : null}
    </section>
  )
}
