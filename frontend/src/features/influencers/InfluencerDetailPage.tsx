import { useState, type ReactNode } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import type { Influencer, LookupValue } from '../../api/influencers'
import { InfluencerEditForm } from './InfluencerEditForm'
import { LoadingState, PageState } from './PageState'
import { formatMetric, PLATFORM_LABELS } from './presentation'
import { StatusBadge } from './StatusBadge'
import { useInfluencer } from './useInfluencer'

function DetailSection({
  title,
  description,
  children,
}: {
  title: string
  description?: string
  children: ReactNode
}) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="border-b border-slate-100 px-5 py-4">
        <h2 className="text-base font-semibold text-slate-900">{title}</h2>
        {description ? <p className="mt-1 text-sm text-slate-500">{description}</p> : null}
      </div>
      <div className="p-5">{children}</div>
    </section>
  )
}

function Definition({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div>
      <dt className="text-xs font-medium uppercase tracking-wide text-slate-400">{label}</dt>
      <dd className="mt-1.5 text-sm font-medium text-slate-800">{children}</dd>
    </div>
  )
}

function TagList({ values }: { values: LookupValue[] }) {
  if (values.length === 0) {
    return <span className="text-sm text-slate-400">Not specified</span>
  }
  return (
    <div className="flex flex-wrap gap-2">
      {values.map((value) => (
        <span key={value.id} className="rounded-md bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
          {value.name}
        </span>
      ))}
    </div>
  )
}

function InfluencerDetails({ influencer }: { influencer: Influencer }) {
  return (
    <div className="grid gap-6 xl:grid-cols-3">
      <div className="space-y-6 xl:col-span-2">
        <DetailSection title="Profile Overview">
          <dl className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            <Definition label="Location">
              {influencer.region
                ? `${influencer.region}, ${influencer.country_code}`
                : influencer.country_code}
            </Definition>
            <Definition label="Email">{influencer.email ?? 'Not provided'}</Definition>
            <Definition label="Language">{influencer.language_code}</Definition>
            <Definition label="Workflow"><StatusBadge status={influencer.workflow_status} /></Definition>
          </dl>
        </DetailSection>

        <DetailSection
          title="Social Platforms"
          description="Connected public profiles used for influencer evaluation."
        >
          {influencer.platforms.length === 0 ? (
            <p className="text-sm text-slate-500">No social platform accounts are recorded.</p>
          ) : (
            <div className="grid gap-3 sm:grid-cols-2">
              {influencer.platforms.map((platform) => (
                <div key={platform.id} className="rounded-lg border border-slate-200 p-4">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="text-sm font-semibold text-slate-900">{PLATFORM_LABELS[platform.platform]}</p>
                      <p className="mt-1 text-xs text-slate-500">@{platform.handle}</p>
                    </div>
                    <a href={platform.profile_url} target="_blank" rel="noreferrer" className="text-xs font-semibold text-emerald-700 hover:text-emerald-900 hover:underline">
                      Open profile
                    </a>
                  </div>
                  <p className="mt-3 truncate text-xs text-slate-400" title={platform.profile_url}>{platform.profile_url}</p>
                </div>
              ))}
            </div>
          )}
        </DetailSection>

        <DetailSection title="Audience & Performance" description="Current metrics recorded for each social account.">
          {influencer.platforms.length === 0 ? (
            <p className="text-sm text-slate-500">Performance data is not available.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full min-w-[620px] text-left text-sm">
                <thead className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-400">
                  <tr><th className="pb-3 font-medium">Platform</th><th className="pb-3 text-right font-medium">Followers</th><th className="pb-3 text-right font-medium">Average views</th><th className="pb-3 text-right font-medium">Engagement</th></tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {influencer.platforms.map((platform) => (
                    <tr key={platform.id}>
                      <td className="py-3 font-medium text-slate-800">{PLATFORM_LABELS[platform.platform]}</td>
                      <td className="py-3 text-right tabular-nums text-slate-600">{formatMetric(platform.followers)}</td>
                      <td className="py-3 text-right tabular-nums text-slate-600">{formatMetric(platform.average_views)}</td>
                      <td className="py-3 text-right tabular-nums text-slate-600">{platform.engagement_rate == null ? '—' : `${Number(platform.engagement_rate).toFixed(2)}%`}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </DetailSection>

        <DetailSection title="Collaboration History" description="Campaign relationships will be shown here in a future module.">
          <div className="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-5 py-8 text-center">
            <p className="text-sm font-medium text-slate-700">No collaboration history yet</p>
            <p className="mt-1 text-xs text-slate-500">Campaign history is intentionally not implemented in this feature.</p>
          </div>
        </DetailSection>
      </div>

      <div className="space-y-6">
        <DetailSection title="Agricultural Profile">
          <dl className="space-y-5">
            <Definition label="Farm size">
              {influencer.farm_size && influencer.farm_size_unit
                ? `${Number(influencer.farm_size).toLocaleString()} ${influencer.farm_size_unit}`
                : 'Not specified'}
            </Definition>
            <Definition label="Farm types"><TagList values={influencer.farm_types} /></Definition>
            <Definition label="Crops"><TagList values={influencer.crops} /></Definition>
            <Definition label="Tractor brands"><TagList values={influencer.tractor_brands} /></Definition>
            <Definition label="Content categories"><TagList values={influencer.content_categories} /></Definition>
          </dl>
        </DetailSection>

        <DetailSection title="Notes">
          <p className={`whitespace-pre-wrap text-sm leading-6 ${influencer.notes ? 'text-slate-700' : 'text-slate-400'}`}>
            {influencer.notes ?? 'No internal notes have been added.'}
          </p>
        </DetailSection>
      </div>
    </div>
  )
}

export function InfluencerDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const influencerId = id && /^\d+$/.test(id) && Number(id) > 0 ? Number(id) : null
  const { data: influencer, error, isLoading, reload, setData } = useInfluencer(influencerId)
  const [isEditing, setIsEditing] = useState(false)

  if (influencerId === null) {
    return (
      <div className="mx-auto max-w-[1500px]">
        <PageState
          title="Invalid influencer ID"
          description="The requested influencer address is not valid."
          actionLabel="Back to influencers"
          onAction={() => navigate('/influencers')}
        />
      </div>
    )
  }

  if (isLoading || (influencer !== null && influencer.id !== influencerId)) {
    return <div className="mx-auto max-w-[1500px]"><LoadingState /></div>
  }
  if (error || !influencer) {
    return (
      <div className="mx-auto max-w-[1500px]">
        <PageState
          title="Influencer could not be loaded"
          description={error ?? 'The requested influencer was not found.'}
          actionLabel="Try again"
          onAction={reload}
        />
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-[1500px]">
      <Link to="/influencers" className="text-sm font-medium text-slate-500 hover:text-emerald-700">← Back to influencers</Link>
      <div className="mb-6 mt-4 flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
        <div>
          <p className="text-sm font-medium text-emerald-700">Influencer profile</p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-slate-950">{influencer.name}</h1>
          <p className="mt-2 text-sm text-slate-500">Profile ID {influencer.id} · Last updated {new Date(influencer.updated_at).toLocaleDateString()}</p>
        </div>
        <button type="button" onClick={() => setIsEditing((current) => !current)} className="self-start rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700">
          {isEditing ? 'Close editor' : 'Edit profile'}
        </button>
      </div>

      {isEditing ? (
        <InfluencerEditForm
          influencer={influencer}
          onCancel={() => setIsEditing(false)}
          onSaved={(updatedInfluencer) => {
            setData(updatedInfluencer)
            setIsEditing(false)
          }}
        />
      ) : null}

      <InfluencerDetails influencer={influencer} />
    </div>
  )
}
