import { useCallback, useEffect, useState, type ReactNode } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import {
  fetchCampaign,
  type Campaign,
  type CampaignStatus,
} from '../../api/campaigns'
import { LoadingState, PageState } from '../influencers/PageState'
import { CampaignForm } from './CampaignForm'
import { CampaignRecommendations } from './CampaignRecommendations'

const objectiveLabels: Record<Campaign['objective'], string> = {
  brand_awareness: 'Brand Awareness',
  product_review: 'Product Review',
  lead_generation: 'Lead Generation',
  product_launch: 'Product Launch',
  dealer_promotion: 'Dealer Promotion',
}
const statusLabels: Record<CampaignStatus, string> = {
  draft: 'Draft',
  planning: 'Planning',
  active: 'Active',
  completed: 'Completed',
  archived: 'Archived',
}

function Detail({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-base font-semibold text-slate-900">{title}</h2>
      <div className="mt-4">{children}</div>
    </section>
  )
}

function Tags({ values }: { values: string[] }) {
  return values.length ? (
    <div className="flex flex-wrap gap-2">
      {values.map((value) => (
        <span key={value} className="rounded-md bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
          {value}
        </span>
      ))}
    </div>
  ) : (
    <span className="text-sm text-slate-400">Not specified</span>
  )
}

function LoadError({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="flex min-h-80 flex-col items-center justify-center rounded-xl border border-slate-200 bg-white px-6 text-center shadow-sm">
      <h2 className="text-base font-semibold text-slate-900">Campaign could not be loaded</h2>
      <p className="mt-2 max-w-md text-sm leading-6 text-slate-500">{message}</p>
      <div className="mt-5 flex flex-wrap justify-center gap-3">
        <button type="button" onClick={onRetry} className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700">
          Retry
        </button>
        <Link to="/campaigns" className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">
          Back to campaigns
        </Link>
      </div>
    </div>
  )
}

export function CampaignDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const campaignId = id && /^\d+$/.test(id) && Number(id) > 0 ? Number(id) : null
  const [campaign, setCampaign] = useState<Campaign | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(false)
  const [version, setVersion] = useState(0)
  const retry = useCallback(() => {
    setLoading(true)
    setError(null)
    setVersion((value) => value + 1)
  }, [])

  useEffect(() => {
    if (campaignId === null) return
    const controller = new AbortController()
    fetchCampaign(campaignId, controller.signal)
      .then(setCampaign)
      .catch((reason: unknown) => {
        if (!(reason instanceof DOMException && reason.name === 'AbortError')) {
          setError(reason instanceof Error ? reason.message : 'Unable to load campaign')
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })

    return () => controller.abort()
  }, [campaignId, version])

  if (campaignId === null) {
    return (
      <div className="mx-auto max-w-[1500px]">
        <PageState
          title="Invalid campaign ID"
          description="The requested campaign address is not valid."
          actionLabel="Back to campaigns"
          onAction={() => navigate('/campaigns')}
        />
      </div>
    )
  }
  if (loading || (campaign !== null && campaign.id !== campaignId)) {
    return <div className="mx-auto max-w-[1500px]"><LoadingState /></div>
  }
  if (error || !campaign) {
    return (
      <div className="mx-auto max-w-[1500px]">
        <LoadError message={error ?? 'Campaign not found.'} onRetry={retry} />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-[1500px]">
      <Link to="/campaigns" className="text-sm font-medium text-slate-500 hover:text-emerald-700">← Back to campaigns</Link>
      <div className="mb-6 mt-4 flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
        <div>
          <p className="text-sm font-medium text-emerald-700">Campaign detail</p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-slate-950">{campaign.name}</h1>
          <p className="mt-2 text-sm text-slate-500">{campaign.product} · {objectiveLabels[campaign.objective]}</p>
        </div>
        <button type="button" onClick={() => setEditing((value) => !value)} className="self-start rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700">
          {editing ? 'Close editor' : 'Edit campaign'}
        </button>
      </div>

      {editing ? (
        <CampaignForm
          campaign={campaign}
          onCancel={() => setEditing(false)}
          onSaved={(updated) => {
            setCampaign(updated)
            setEditing(false)
          }}
        />
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          <Detail title="Campaign Overview">
            <dl className="grid gap-5 sm:grid-cols-2">
              <div><dt className="text-xs uppercase tracking-wide text-slate-400">Product</dt><dd className="mt-1 text-sm font-medium text-slate-800">{campaign.product}</dd></div>
              <div><dt className="text-xs uppercase tracking-wide text-slate-400">Objective</dt><dd className="mt-1 text-sm font-medium text-slate-800">{objectiveLabels[campaign.objective]}</dd></div>
              <div><dt className="text-xs uppercase tracking-wide text-slate-400">Status</dt><dd className="mt-1 text-sm font-medium text-slate-800">{statusLabels[campaign.status]}</dd></div>
              <div><dt className="text-xs uppercase tracking-wide text-slate-400">Follower range</dt><dd className="mt-1 text-sm font-medium text-slate-800">{campaign.preferred_min_followers?.toLocaleString() ?? 'No minimum'} – {campaign.preferred_max_followers?.toLocaleString() ?? 'No maximum'}</dd></div>
            </dl>
            {campaign.description ? <p className="mt-6 border-t border-slate-100 pt-5 text-sm leading-6 text-slate-600">{campaign.description}</p> : null}
          </Detail>
          <Detail title="Timeline & Budget">
            <dl className="grid gap-5 sm:grid-cols-2">
              <div><dt className="text-xs uppercase tracking-wide text-slate-400">Start date</dt><dd className="mt-1 text-sm font-medium text-slate-800">{campaign.start_date ?? 'Not set'}</dd></div>
              <div><dt className="text-xs uppercase tracking-wide text-slate-400">End date</dt><dd className="mt-1 text-sm font-medium text-slate-800">{campaign.end_date ?? 'Not set'}</dd></div>
              <div><dt className="text-xs uppercase tracking-wide text-slate-400">Budget</dt><dd className="mt-1 text-sm font-medium text-slate-800">{campaign.budget_amount && campaign.budget_currency ? `${campaign.budget_currency} ${Number(campaign.budget_amount).toLocaleString()}` : 'Not specified'}</dd></div>
            </dl>
          </Detail>
          <Detail title="Countries"><Tags values={campaign.target_countries.map((item) => item.country_code)} /></Detail>
          <Detail title="Regions"><Tags values={campaign.target_regions.map((item) => `${item.region}, ${item.country_code}`)} /></Detail>
          <Detail title="Crops"><Tags values={campaign.target_crops.map((item) => item.name)} /></Detail>
          <Detail title="Platforms"><Tags values={campaign.target_platforms.map((item) => item.platform)} /></Detail>
          <Detail title="Content Categories"><Tags values={campaign.target_content_categories.map((item) => item.name)} /></Detail>
        </div>
      )}
      <CampaignRecommendations
        key={`${campaign.id}-${campaign.updated_at}`}
        campaignId={campaign.id}
        campaignName={campaign.name}
      />
    </div>
  )
}
