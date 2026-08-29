import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { fetchCampaigns, type Campaign } from '../../api/campaigns'
import {
  deleteCollaboration,
  fetchCollaborations,
  type Collaboration,
  type CollaborationStatus,
} from '../../api/collaborations'
import { fetchInfluencers, type Influencer } from '../../api/influencers'
import { LoadingState, PageState } from '../influencers/PageState'
import { CollaborationDialog } from './CollaborationDialog'
import { CollaborationForm } from './CollaborationForm'
import {
  COLLABORATION_STATUS_LABELS,
  COLLABORATION_TYPE_LABELS,
  collaborationStatuses,
} from './presentation'

function costLabel(collaboration: Collaboration): string {
  if (!collaboration.agreed_cost || !collaboration.currency) return 'Not agreed'
  return `${collaboration.currency} ${Number(collaboration.agreed_cost).toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })}`
}

export function CollaborationsPage() {
  const [collaborations, setCollaborations] = useState<Collaboration[]>([])
  const [campaigns, setCampaigns] = useState<Campaign[]>([])
  const [influencers, setInfluencers] = useState<Influencer[]>([])
  const [campaignFilter, setCampaignFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState<CollaborationStatus | ''>('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [mutationError, setMutationError] = useState<string | null>(null)
  const [editing, setEditing] = useState<Collaboration | null>(null)
  const [creating, setCreating] = useState(false)
  const [version, setVersion] = useState(0)

  const reload = useCallback(() => {
    setLoading(true)
    setError(null)
    setVersion((value) => value + 1)
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    Promise.all([
      fetchCollaborations(
        {
          campaign_id: campaignFilter ? Number(campaignFilter) : undefined,
          status: statusFilter || undefined,
        },
        controller.signal,
      ),
      fetchCampaigns(controller.signal),
      fetchInfluencers({}, controller.signal),
    ])
      .then(([collaborationData, campaignData, influencerData]) => {
        setCollaborations(collaborationData)
        setCampaigns(campaignData)
        setInfluencers(influencerData)
      })
      .catch((reason: unknown) => {
        if (!(reason instanceof DOMException && reason.name === 'AbortError')) {
          setError(reason instanceof Error ? reason.message : 'Unable to load collaborations')
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false)
      })
    return () => controller.abort()
  }, [campaignFilter, statusFilter, version])

  const campaignsById = useMemo(
    () => new Map(campaigns.map((campaign) => [campaign.id, campaign])),
    [campaigns],
  )
  const influencersById = useMemo(
    () => new Map(influencers.map((influencer) => [influencer.id, influencer])),
    [influencers],
  )

  async function remove(collaboration: Collaboration) {
    const influencer = influencersById.get(collaboration.influencer_id)?.name ?? 'this influencer'
    const campaign = campaignsById.get(collaboration.campaign_id)?.name ?? 'this campaign'
    if (!window.confirm(`Delete the collaboration between ${influencer} and ${campaign}?`)) return
    setMutationError(null)
    try {
      await deleteCollaboration(collaboration.id)
      setCollaborations((items) => items.filter((item) => item.id !== collaboration.id))
    } catch (reason) {
      setMutationError(reason instanceof Error ? reason.message : 'Unable to delete collaboration')
    }
  }

  return (
    <div className="mx-auto max-w-[1500px]">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-start">
        <div>
          <p className="text-sm font-medium text-emerald-700">Partnership operations</p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-slate-950">Collaborations</h1>
          <p className="mt-2 text-sm text-slate-500">Manage selected influencers from agreement through publication.</p>
        </div>
        <button type="button" onClick={() => setCreating(true)} disabled={loading || campaigns.length === 0 || influencers.length === 0} className="self-start rounded-lg bg-emerald-700 px-4 py-2.5 text-sm font-medium text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-50">
          Create collaboration
        </button>
      </div>

      <div className="mt-6 grid gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-[minmax(0,1fr)_minmax(0,1fr)_auto] sm:items-end">
        <label className="text-sm font-medium text-slate-700">
          Campaign
          <select value={campaignFilter} onChange={(event) => { setLoading(true); setError(null); setCampaignFilter(event.target.value) }} className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm">
            <option value="">All campaigns</option>
            {campaigns.map((campaign) => <option key={campaign.id} value={campaign.id}>{campaign.name}</option>)}
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700">
          Status
          <select value={statusFilter} onChange={(event) => { setLoading(true); setError(null); setStatusFilter(event.target.value as CollaborationStatus | '') }} className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm">
            <option value="">All statuses</option>
            {collaborationStatuses.map((status) => <option key={status} value={status}>{COLLABORATION_STATUS_LABELS[status]}</option>)}
          </select>
        </label>
        <button type="button" onClick={() => { setLoading(true); setError(null); setCampaignFilter(''); setStatusFilter('') }} className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">Clear filters</button>
      </div>

      {mutationError ? <p role="alert" className="mt-4 rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{mutationError}</p> : null}
      {loading ? <div className="mt-6"><LoadingState /></div> : null}
      {!loading && error ? <div className="mt-6"><PageState title="Collaborations could not be loaded" description={error} actionLabel="Retry" onAction={reload} /></div> : null}
      {!loading && !error && collaborations.length === 0 ? (
        <div className="mt-6"><PageState title="No collaborations found" description={campaignFilter || statusFilter ? 'No collaborations match the selected filters.' : 'Start from a campaign recommendation or create a collaboration here.'} actionLabel={campaignFilter || statusFilter ? 'Clear filters' : 'Create collaboration'} onAction={() => { if (campaignFilter || statusFilter) { setLoading(true); setError(null); setCampaignFilter(''); setStatusFilter('') } else { setCreating(true) } }} /></div>
      ) : null}

      {!loading && !error && collaborations.length > 0 ? (
        <div className="mt-6 overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
          <table className="min-w-[1050px] w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500"><tr><th className="px-5 py-3">Influencer</th><th className="px-5 py-3">Campaign</th><th className="px-5 py-3">Type</th><th className="px-5 py-3">Status</th><th className="px-5 py-3">Historical selection score</th><th className="px-5 py-3">Agreed cost</th><th className="px-5 py-3">Deadline</th><th className="px-5 py-3 text-right">Actions</th></tr></thead>
            <tbody className="divide-y divide-slate-100">
              {collaborations.map((collaboration) => (
                <tr key={collaboration.id} className="text-slate-700">
                  <td className="px-5 py-4 font-medium"><Link to={`/influencers/${collaboration.influencer_id}`} className="text-slate-950 hover:text-emerald-700">{influencersById.get(collaboration.influencer_id)?.name ?? `Influencer ${collaboration.influencer_id}`}</Link></td>
                  <td className="px-5 py-4"><Link to={`/campaigns/${collaboration.campaign_id}`} className="hover:text-emerald-700">{campaignsById.get(collaboration.campaign_id)?.name ?? `Campaign ${collaboration.campaign_id}`}</Link></td>
                  <td className="px-5 py-4">{COLLABORATION_TYPE_LABELS[collaboration.collaboration_type]}</td>
                  <td className="px-5 py-4"><span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium">{COLLABORATION_STATUS_LABELS[collaboration.status]}</span></td>
                  <td className="px-5 py-4 tabular-nums">{collaboration.match_score_at_selection ? `${Number(collaboration.match_score_at_selection).toFixed(2)} / 100 · ${collaboration.match_score_version_at_selection}` : 'Not captured'}</td>
                  <td className="px-5 py-4 tabular-nums">{costLabel(collaboration)}</td>
                  <td className="px-5 py-4">{collaboration.deadline ?? 'Not set'}</td>
                  <td className="px-5 py-4"><div className="flex justify-end gap-2"><button type="button" onClick={() => setEditing(collaboration)} className="font-medium text-emerald-700 hover:text-emerald-900">Edit</button><button type="button" onClick={() => void remove(collaboration)} className="font-medium text-red-600 hover:text-red-800">Delete</button></div></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}

      {creating ? (
        <CollaborationDialog
          title="Create collaboration"
          description="Select an existing campaign and influencer, then capture the initial agreement details."
          onClose={() => setCreating(false)}
        >
          <CollaborationForm
            campaigns={campaigns}
            influencers={influencers}
            onCancel={() => setCreating(false)}
            onSaved={() => {
              setCreating(false)
              reload()
            }}
          />
        </CollaborationDialog>
      ) : null}
      {editing ? (
        <CollaborationDialog
          title="Edit collaboration"
          description="Update workflow and agreement details. The historical selection score will not be recalculated."
          onClose={() => setEditing(null)}
        >
          <CollaborationForm
            collaboration={editing}
            campaigns={campaigns}
            influencers={influencers}
            onCancel={() => setEditing(null)}
            onSaved={() => {
              setEditing(null)
              reload()
            }}
          />
        </CollaborationDialog>
      ) : null}
    </div>
  )
}
