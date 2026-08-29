import { Link } from 'react-router-dom'
import type {
  AnalyticsBucket,
  AnalyticsOverview,
  AnalyticsSummary,
  RecommendationAnalytics,
} from '../../api/analytics'
import { PageState } from '../influencers/PageState'
import { useAnalytics } from './useAnalytics'

const kpis: Array<{ key: keyof AnalyticsSummary; label: string; note: string }> = [
  { key: 'total_influencers', label: 'Total Influencers', note: 'Current influencer pool' },
  { key: 'total_campaigns', label: 'Total Campaigns', note: 'All campaign records' },
  { key: 'active_campaigns', label: 'Active Campaigns', note: 'Currently active' },
  { key: 'total_collaborations', label: 'Total Collaborations', note: 'All partnerships' },
  { key: 'active_collaborations', label: 'Active Collaborations', note: 'Open pipeline work' },
  { key: 'completed_collaborations', label: 'Completed Collaborations', note: 'Completed partnerships' },
]

function AnalyticsLoading() {
  return (
    <div aria-label="Loading analytics" className="animate-pulse space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {Array.from({ length: 6 }, (_, index) => (
          <div key={index} className="h-28 rounded-xl border border-slate-200 bg-white" />
        ))}
      </div>
      <div className="grid gap-6 xl:grid-cols-2">
        {Array.from({ length: 4 }, (_, index) => (
          <div key={index} className="h-64 rounded-xl border border-slate-200 bg-white" />
        ))}
      </div>
    </div>
  )
}

function SummaryCards({ summary }: { summary: AnalyticsSummary }) {
  return (
    <section aria-labelledby="summary-heading">
      <h2 id="summary-heading" className="sr-only">Analytics summary</h2>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {kpis.map((kpi) => (
          <article key={kpi.key} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-slate-500">{kpi.label}</p>
            <p className="mt-2 text-3xl font-semibold tabular-nums text-slate-950">
              {summary[kpi.key].toLocaleString()}
            </p>
            <p className="mt-2 text-xs text-slate-400">{kpi.note}</p>
          </article>
        ))}
      </div>
    </section>
  )
}

function DistributionPanel({
  title,
  description,
  buckets,
}: {
  title: string
  description: string
  buckets: AnalyticsBucket[]
}) {
  const largest = Math.max(1, ...buckets.map((bucket) => bucket.count))
  return (
    <article className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h3 className="text-base font-semibold text-slate-900">{title}</h3>
      <p className="mt-1 text-xs leading-5 text-slate-500">{description}</p>
      <div className="mt-5 space-y-3">
        {buckets.map((bucket) => (
          <div key={bucket.key}>
            <div className="mb-1.5 flex items-center justify-between gap-4 text-sm">
              <span className="text-slate-600">{bucket.label}</span>
              <span className="font-semibold tabular-nums text-slate-900">{bucket.count}</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-emerald-600"
                style={{ width: `${(bucket.count / largest) * 100}%` }}
                aria-hidden="true"
              />
            </div>
          </div>
        ))}
      </div>
    </article>
  )
}

function DistributionGrid({ overview }: { overview: AnalyticsOverview }) {
  return (
    <section className="mt-8" aria-labelledby="distributions-heading">
      <div className="mb-4">
        <p className="text-sm font-medium text-emerald-700">Current portfolio</p>
        <h2 id="distributions-heading" className="mt-1 text-xl font-semibold text-slate-950">Distribution overview</h2>
      </div>
      <div className="grid gap-6 xl:grid-cols-2">
        <DistributionPanel title="Influencers by Platform" description={overview.platform_counting_note} buckets={overview.influencers_by_platform} />
        <DistributionPanel title="Influencers by Workflow Status" description="Influencers grouped by their current workflow state." buckets={overview.influencers_by_workflow_status} />
        <DistributionPanel title="Campaigns by Status" description="Campaign records grouped by their current status." buckets={overview.campaigns_by_status} />
        <DistributionPanel title="Collaborations by Status" description="Collaboration records grouped across the partnership pipeline." buckets={overview.collaborations_by_status} />
      </div>
    </section>
  )
}

function RecommendationSummary({ data }: { data: RecommendationAnalytics }) {
  return (
    <div className="grid gap-4 sm:grid-cols-3">
      <div className="rounded-lg bg-slate-50 p-4">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Eligible Recommendations</p>
        <p className="mt-2 text-2xl font-semibold tabular-nums text-slate-950">{data.eligible_recommendation_count}</p>
      </div>
      <div className="rounded-lg bg-slate-50 p-4">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Average Current Match Score</p>
        <p className="mt-2 text-2xl font-semibold tabular-nums text-slate-950">
          {data.average_match_score === null ? 'Not available' : `${data.average_match_score.toFixed(2)} / 100`}
        </p>
      </div>
      <div className="rounded-lg bg-slate-50 p-4">
        <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Scoring Version</p>
        <p className="mt-2 text-2xl font-semibold text-slate-950">{data.scoring_version}</p>
      </div>
    </div>
  )
}

function RecommendationSection({ data }: { data: RecommendationAnalytics }) {
  return (
    <section className="mt-8 rounded-xl border border-slate-200 bg-white p-5 shadow-sm" aria-labelledby="recommendation-analytics-heading">
      <div className="flex flex-col justify-between gap-3 border-b border-slate-100 pb-5 sm:flex-row sm:items-start">
        <div>
          <p className="text-sm font-medium text-emerald-700">Dynamic campaign fit</p>
          <h2 id="recommendation-analytics-heading" className="mt-1 text-xl font-semibold text-slate-950">Current Recommendation Analytics</h2>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">{data.score_semantics.current_match_score}</p>
        </div>
        <span className="self-start rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-800">Active campaigns only</span>
      </div>
      <div className="mt-5"><RecommendationSummary data={data} /></div>
      {data.average_match_score === null ? (
        <p className="mt-5 rounded-lg border border-dashed border-slate-300 bg-slate-50 px-5 py-8 text-center text-sm text-slate-500">No eligible recommendations available</p>
      ) : null}

      <div className="mt-7 grid gap-7 xl:grid-cols-2">
        <div>
          <h3 className="text-base font-semibold text-slate-900">Top Recommendations</h3>
          <p className="mt-1 text-xs text-slate-500">Campaign–Influencer pairs ranked by Current Match Score.</p>
          {data.top_recommendations.length === 0 ? (
            <p className="mt-4 rounded-lg bg-slate-50 px-4 py-6 text-center text-sm text-slate-500">No current recommendation pairs.</p>
          ) : (
            <ol className="mt-4 divide-y divide-slate-100">
              {data.top_recommendations.map((item, index) => (
                <li key={`${item.campaign_id}-${item.influencer_id}`} className="flex items-center gap-3 py-3 first:pt-0">
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-emerald-50 text-xs font-semibold text-emerald-800">{index + 1}</span>
                  <div className="min-w-0 flex-1">
                    <Link to={`/influencers/${item.influencer_id}`} className="font-medium text-slate-900 hover:text-emerald-700">{item.influencer_name}</Link>
                    <p className="truncate text-xs text-slate-500">for <Link to={`/campaigns/${item.campaign_id}`} className="hover:text-emerald-700">{item.campaign_name}</Link></p>
                  </div>
                  <div className="shrink-0 text-right">
                    <p className="font-semibold tabular-nums text-slate-900">{item.total_score.toFixed(2)} / 100</p>
                    <p className="text-[11px] text-slate-400">Current Match Score · {item.scoring_version}</p>
                  </div>
                </li>
              ))}
            </ol>
          )}
        </div>

        <div>
          <h3 className="text-base font-semibold text-slate-900">Top Campaigns by Average Recommendation Score</h3>
          <p className="mt-1 text-xs text-slate-500">Recommendation fit for Active campaigns, not marketing performance.</p>
          {data.top_campaigns.length === 0 ? (
            <p className="mt-4 rounded-lg bg-slate-50 px-4 py-6 text-center text-sm text-slate-500">No Active campaigns have eligible recommendations.</p>
          ) : (
            <ol className="mt-4 divide-y divide-slate-100">
              {data.top_campaigns.map((campaign, index) => (
                <li key={campaign.campaign_id} className="flex items-center gap-3 py-3 first:pt-0">
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-slate-100 text-xs font-semibold text-slate-600">{index + 1}</span>
                  <div className="min-w-0 flex-1">
                    <Link to={`/campaigns/${campaign.campaign_id}`} className="font-medium text-slate-900 hover:text-emerald-700">{campaign.campaign_name}</Link>
                    <p className="text-xs text-slate-500">{campaign.eligible_influencer_count} eligible influencer{campaign.eligible_influencer_count === 1 ? '' : 's'}</p>
                  </div>
                  <p className="shrink-0 font-semibold tabular-nums text-slate-900">{campaign.average_match_score.toFixed(2)} / 100</p>
                </li>
              ))}
            </ol>
          )}
        </div>
      </div>
    </section>
  )
}

export function AnalyticsPage() {
  const { overview, recommendations, error, loading, retry } = useAnalytics()
  return (
    <div className="mx-auto max-w-[1500px]">
      <div className="mb-7">
        <p className="text-sm font-medium text-emerald-700">Marketing operations</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight text-slate-950">Basic Analytics</h1>
        <p className="mt-2 text-sm text-slate-500">A current view of the influencer pool, campaign activity, collaboration pipeline, and recommendation fit.</p>
      </div>
      {loading ? <AnalyticsLoading /> : null}
      {!loading && error ? <PageState title="Analytics could not be loaded" description={error} actionLabel="Retry" onAction={retry} /> : null}
      {!loading && !error && overview && recommendations ? (
        <>
          <SummaryCards summary={overview.summary} />
          <DistributionGrid overview={overview} />
          <RecommendationSection data={recommendations} />
        </>
      ) : null}
    </div>
  )
}
