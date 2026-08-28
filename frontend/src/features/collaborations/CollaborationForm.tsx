import { useState, type FormEvent } from 'react'
import {
  createCollaboration,
  updateCollaboration,
  type Collaboration,
  type CollaborationStatus,
  type CollaborationType,
} from '../../api/collaborations'
import {
  COLLABORATION_STATUS_LABELS,
  COLLABORATION_TYPE_LABELS,
  collaborationStatuses,
  collaborationTypes,
} from './presentation'

interface CollaborationFormProps {
  campaigns: Array<{ id: number; name: string }>
  influencers: Array<{ id: number; name: string }>
  collaboration?: Collaboration
  presetCampaignId?: number
  presetInfluencerId?: number
  selectionScore?: number
  onCancel: () => void
  onSaved: (collaboration: Collaboration) => void
}

const inputClass =
  'mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100'

function optionalValue(value: string): string | null {
  const trimmed = value.trim()
  return trimmed || null
}

export function CollaborationForm({
  campaigns,
  influencers,
  collaboration,
  presetCampaignId,
  presetInfluencerId,
  selectionScore,
  onCancel,
  onSaved,
}: CollaborationFormProps) {
  const editing = collaboration !== undefined
  const [campaignId, setCampaignId] = useState(
    String(collaboration?.campaign_id ?? presetCampaignId ?? campaigns[0]?.id ?? ''),
  )
  const [influencerId, setInfluencerId] = useState(
    String(collaboration?.influencer_id ?? presetInfluencerId ?? influencers[0]?.id ?? ''),
  )
  const [type, setType] = useState<CollaborationType>(
    collaboration?.collaboration_type ?? 'product_review',
  )
  const [status, setStatus] = useState<CollaborationStatus>(
    collaboration?.status ?? 'shortlisted',
  )
  const [cost, setCost] = useState(collaboration?.agreed_cost ?? '')
  const [currency, setCurrency] = useState(collaboration?.currency ?? '')
  const [deadline, setDeadline] = useState(collaboration?.deadline ?? '')
  const [notes, setNotes] = useState(collaboration?.notes ?? '')
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  const selectedCampaign = campaigns.find((item) => item.id === Number(campaignId))
  const selectedInfluencer = influencers.find((item) => item.id === Number(influencerId))
  const identitiesLocked = editing || presetCampaignId !== undefined || presetInfluencerId !== undefined

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError(null)
    if (!campaignId || !influencerId) {
      setError('Select both a campaign and an influencer.')
      return
    }
    if ((cost.trim() === '') !== (currency.trim() === '')) {
      setError('Agreed cost and currency must be provided together.')
      return
    }
    if (cost && Number(cost) < 0) {
      setError('Agreed cost cannot be negative.')
      return
    }

    setSaving(true)
    try {
      const shared = {
        collaboration_type: type,
        status,
        agreed_cost: optionalValue(cost),
        currency: optionalValue(currency)?.toUpperCase() ?? null,
        deadline: optionalValue(deadline),
        notes: optionalValue(notes),
      }
      const saved = editing
        ? await updateCollaboration(collaboration.id, shared)
        : await createCollaboration({
            ...shared,
            campaign_id: Number(campaignId),
            influencer_id: Number(influencerId),
            capture_match_score: selectionScore !== undefined,
          })
      onSaved(saved)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Unable to save collaboration')
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={submit} className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="text-sm font-medium text-slate-700">
          Campaign
          {identitiesLocked ? (
            <span className="mt-1.5 block rounded-lg bg-slate-100 px-3 py-2 text-slate-800">
              {selectedCampaign?.name ?? `Campaign ${campaignId}`}
            </span>
          ) : (
            <select value={campaignId} onChange={(event) => setCampaignId(event.target.value)} className={inputClass} required>
              <option value="">Select campaign</option>
              {campaigns.map((campaign) => <option key={campaign.id} value={campaign.id}>{campaign.name}</option>)}
            </select>
          )}
        </label>
        <label className="text-sm font-medium text-slate-700">
          Influencer
          {identitiesLocked ? (
            <span className="mt-1.5 block rounded-lg bg-slate-100 px-3 py-2 text-slate-800">
              {selectedInfluencer?.name ?? `Influencer ${influencerId}`}
            </span>
          ) : (
            <select value={influencerId} onChange={(event) => setInfluencerId(event.target.value)} className={inputClass} required>
              <option value="">Select influencer</option>
              {influencers.map((influencer) => <option key={influencer.id} value={influencer.id}>{influencer.name}</option>)}
            </select>
          )}
        </label>
      </div>

      {selectionScore !== undefined ? (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3">
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">Historical selection score</p>
          <p className="mt-1 text-sm text-emerald-900">
            {selectionScore.toFixed(2)} / 100 will be captured by the backend when this collaboration starts.
          </p>
        </div>
      ) : null}

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="text-sm font-medium text-slate-700">
          Collaboration type
          <select value={type} onChange={(event) => setType(event.target.value as CollaborationType)} className={inputClass}>
            {collaborationTypes.map((value) => <option key={value} value={value}>{COLLABORATION_TYPE_LABELS[value]}</option>)}
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700">
          Status
          <select value={status} onChange={(event) => setStatus(event.target.value as CollaborationStatus)} className={inputClass}>
            {collaborationStatuses.map((value) => <option key={value} value={value}>{COLLABORATION_STATUS_LABELS[value]}</option>)}
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700">
          Agreed cost
          <input type="number" min="0" step="0.01" value={cost} onChange={(event) => setCost(event.target.value)} className={inputClass} placeholder="2500.00" />
        </label>
        <label className="text-sm font-medium text-slate-700">
          Currency
          <input value={currency} onChange={(event) => setCurrency(event.target.value)} className={inputClass} maxLength={3} placeholder="USD" />
        </label>
        <label className="text-sm font-medium text-slate-700 sm:col-span-2">
          Deadline
          <input type="date" value={deadline} onChange={(event) => setDeadline(event.target.value)} className={inputClass} />
        </label>
        <label className="text-sm font-medium text-slate-700 sm:col-span-2">
          Notes
          <textarea value={notes} onChange={(event) => setNotes(event.target.value)} className={`${inputClass} min-h-28 resize-y`} maxLength={10000} placeholder="Agreement context, next steps, or internal notes" />
        </label>
      </div>

      {error ? <p role="alert" className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700">{error}</p> : null}
      <div className="flex justify-end gap-3 border-t border-slate-200 pt-4">
        <button type="button" onClick={onCancel} className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50">Cancel</button>
        <button type="submit" disabled={saving} className="rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-60">
          {saving ? 'Saving…' : editing ? 'Save changes' : 'Start collaboration'}
        </button>
      </div>
    </form>
  )
}
