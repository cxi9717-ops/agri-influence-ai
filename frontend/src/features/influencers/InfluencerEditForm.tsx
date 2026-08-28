import { useState, type FormEvent } from 'react'
import {
  updateInfluencer,
  type Influencer,
  type InfluencerUpdate,
  type WorkflowStatus,
} from '../../api/influencers'

const STATUSES: Array<{ value: WorkflowStatus; label: string }> = [
  { value: 'new', label: 'New' },
  { value: 'shortlisted', label: 'Shortlisted' },
  { value: 'contacted', label: 'Contacted' },
  { value: 'negotiating', label: 'Negotiating' },
  { value: 'product_sent', label: 'Product Sent' },
  { value: 'content_creating', label: 'Content Creating' },
  { value: 'published', label: 'Published' },
  { value: 'completed', label: 'Completed' },
  { value: 'rejected', label: 'Rejected' },
]

const fieldClass =
  'mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100'

interface EditValues {
  name: string
  email: string
  country_code: string
  region: string
  language_code: string
  farm_size: string
  farm_size_unit: '' | 'acres' | 'hectares'
  workflow_status: WorkflowStatus
  notes: string
}

interface InfluencerEditFormProps {
  influencer: Influencer
  onCancel: () => void
  onSaved: (influencer: Influencer) => void
}

export function InfluencerEditForm({
  influencer,
  onCancel,
  onSaved,
}: InfluencerEditFormProps) {
  const [values, setValues] = useState<EditValues>({
    name: influencer.name,
    email: influencer.email ?? '',
    country_code: influencer.country_code,
    region: influencer.region ?? '',
    language_code: influencer.language_code,
    farm_size: influencer.farm_size ?? '',
    farm_size_unit: influencer.farm_size_unit ?? '',
    workflow_status: influencer.workflow_status,
    notes: influencer.notes ?? '',
  })
  const [error, setError] = useState<string | null>(null)
  const [isSaving, setIsSaving] = useState(false)

  function updateValue<Key extends keyof EditValues>(
    key: Key,
    value: EditValues[Key],
  ) {
    setValues((current) => ({ ...current, [key]: value }))
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const hasFarmSize = values.farm_size.trim().length > 0
    if (hasFarmSize !== Boolean(values.farm_size_unit)) {
      setError('Farm size and unit must be provided together.')
      return
    }

    const payload: InfluencerUpdate = {
      name: values.name.trim(),
      email: values.email.trim() || null,
      country_code: values.country_code.trim().toUpperCase(),
      region: values.region.trim() || null,
      language_code: values.language_code.trim().toLowerCase(),
      farm_size: hasFarmSize ? values.farm_size.trim() : null,
      farm_size_unit: values.farm_size_unit || null,
      workflow_status: values.workflow_status,
      notes: values.notes.trim() || null,
    }

    setIsSaving(true)
    setError(null)
    try {
      onSaved(await updateInfluencer(influencer.id, payload))
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : 'Unable to save changes')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mb-6 rounded-xl border border-emerald-200 bg-white p-5 shadow-sm"
      aria-label="Edit influencer"
    >
      <div className="mb-5">
        <h2 className="text-base font-semibold text-slate-900">Edit profile</h2>
        <p className="mt-1 text-sm text-slate-500">
          Update profile details and workflow information. Platform accounts and agricultural tags are currently read-only.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <label className="text-xs font-medium text-slate-600">
          Name
          <input required maxLength={200} value={values.name} onChange={(event) => updateValue('name', event.target.value)} className={fieldClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Email
          <input type="email" value={values.email} onChange={(event) => updateValue('email', event.target.value)} className={fieldClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Workflow status
          <select value={values.workflow_status} onChange={(event) => updateValue('workflow_status', event.target.value as WorkflowStatus)} className={fieldClass}>
            {STATUSES.map((status) => <option key={status.value} value={status.value}>{status.label}</option>)}
          </select>
        </label>
        <label className="text-xs font-medium text-slate-600">
          Country code
          <input required minLength={2} maxLength={2} value={values.country_code} onChange={(event) => updateValue('country_code', event.target.value)} className={fieldClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          State / province
          <input maxLength={100} value={values.region} onChange={(event) => updateValue('region', event.target.value)} className={fieldClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Language code
          <input required minLength={2} maxLength={10} value={values.language_code} onChange={(event) => updateValue('language_code', event.target.value)} className={fieldClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Farm size
          <input type="number" min="0.01" step="0.01" value={values.farm_size} onChange={(event) => updateValue('farm_size', event.target.value)} className={fieldClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Farm-size unit
          <select value={values.farm_size_unit} onChange={(event) => updateValue('farm_size_unit', event.target.value as EditValues['farm_size_unit'])} className={fieldClass}>
            <option value="">No unit</option>
            <option value="acres">Acres</option>
            <option value="hectares">Hectares</option>
          </select>
        </label>
        <label className="text-xs font-medium text-slate-600 sm:col-span-2 lg:col-span-3">
          Notes
          <textarea rows={4} maxLength={10000} value={values.notes} onChange={(event) => updateValue('notes', event.target.value)} className={fieldClass} />
        </label>
      </div>

      {error ? <p className="mt-4 text-sm font-medium text-rose-700" role="alert">{error}</p> : null}

      <div className="mt-5 flex justify-end gap-3 border-t border-slate-100 pt-4">
        <button type="button" onClick={onCancel} disabled={isSaving} className="rounded-lg px-4 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100 disabled:opacity-50">Cancel</button>
        <button type="submit" disabled={isSaving} className="rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-60">
          {isSaving ? 'Saving…' : 'Save changes'}
        </button>
      </div>
    </form>
  )
}
