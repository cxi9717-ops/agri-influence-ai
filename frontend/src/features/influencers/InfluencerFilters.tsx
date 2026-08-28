import { useState, type FormEvent } from 'react'
import type {
  InfluencerFilters as FilterValues,
  SocialPlatform,
  WorkflowStatus,
} from '../../api/influencers'

const PLATFORMS: Array<{ value: SocialPlatform; label: string }> = [
  { value: 'youtube', label: 'YouTube' },
  { value: 'instagram', label: 'Instagram' },
  { value: 'facebook', label: 'Facebook' },
  { value: 'tiktok', label: 'TikTok' },
]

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

const controlClass =
  'mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100'

interface InfluencerFiltersProps {
  initialValues: FilterValues
  hasActiveFilters: boolean
  onApply: (filters: FilterValues) => void
  onClear: () => void
}

export function InfluencerFilters({
  initialValues,
  hasActiveFilters,
  onApply,
  onClear,
}: InfluencerFiltersProps) {
  const [values, setValues] = useState<FilterValues>(initialValues)
  const [rangeError, setRangeError] = useState<string | null>(null)

  function updateValue<Key extends keyof FilterValues>(
    key: Key,
    value: FilterValues[Key],
  ) {
    setValues((current) => ({ ...current, [key]: value }))
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (
      values.min_followers &&
      values.max_followers &&
      Number(values.min_followers) > Number(values.max_followers)
    ) {
      setRangeError('Minimum followers cannot exceed maximum followers.')
      return
    }
    setRangeError(null)
    onApply(values)
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mb-5 rounded-xl border border-slate-200 bg-white p-4 shadow-sm"
    >
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <label className="text-xs font-medium text-slate-600 sm:col-span-2">
          Search
          <input
            type="search"
            value={values.search ?? ''}
            onChange={(event) => updateValue('search', event.target.value)}
            placeholder="Name, email, or platform handle"
            className={controlClass}
          />
        </label>

        <label className="text-xs font-medium text-slate-600">
          Platform
          <select
            value={values.platform ?? ''}
            onChange={(event) => {
              const value = event.target.value
              updateValue('platform', value ? (value as SocialPlatform) : undefined)
            }}
            className={controlClass}
          >
            <option value="">All platforms</option>
            {PLATFORMS.map((platform) => (
              <option key={platform.value} value={platform.value}>
                {platform.label}
              </option>
            ))}
          </select>
        </label>

        <label className="text-xs font-medium text-slate-600">
          Workflow status
          <select
            value={values.status ?? ''}
            onChange={(event) => {
              const value = event.target.value
              updateValue('status', value ? (value as WorkflowStatus) : undefined)
            }}
            className={controlClass}
          >
            <option value="">All statuses</option>
            {STATUSES.map((status) => (
              <option key={status.value} value={status.value}>
                {status.label}
              </option>
            ))}
          </select>
        </label>

        <label className="text-xs font-medium text-slate-600">
          Country
          <select
            value={values.country ?? ''}
            onChange={(event) => updateValue('country', event.target.value)}
            className={controlClass}
          >
            <option value="">All countries</option>
            <option value="US">United States</option>
            <option value="CA">Canada</option>
          </select>
        </label>

        <label className="text-xs font-medium text-slate-600">
          State / province
          <input
            value={values.region ?? ''}
            onChange={(event) => updateValue('region', event.target.value)}
            placeholder="e.g. Iowa or Ontario"
            className={controlClass}
          />
        </label>

        <label className="text-xs font-medium text-slate-600">
          Crop type
          <input
            value={values.crop ?? ''}
            onChange={(event) => updateValue('crop', event.target.value)}
            placeholder="e.g. Corn"
            className={controlClass}
          />
        </label>

        <label className="text-xs font-medium text-slate-600">
          Content category
          <input
            value={values.category ?? ''}
            onChange={(event) => updateValue('category', event.target.value)}
            placeholder="e.g. Precision Agriculture"
            className={controlClass}
          />
        </label>

        <label className="text-xs font-medium text-slate-600">
          Minimum followers
          <input
            type="number"
            min="0"
            value={values.min_followers ?? ''}
            onChange={(event) => updateValue('min_followers', event.target.value)}
            placeholder="No minimum"
            className={controlClass}
          />
        </label>

        <label className="text-xs font-medium text-slate-600">
          Maximum followers
          <input
            type="number"
            min="0"
            value={values.max_followers ?? ''}
            onChange={(event) => updateValue('max_followers', event.target.value)}
            placeholder="No maximum"
            className={controlClass}
          />
        </label>
      </div>

      {rangeError ? (
        <p className="mt-3 text-sm font-medium text-rose-700" role="alert">
          {rangeError}
        </p>
      ) : null}

      <div className="mt-4 flex flex-wrap items-center justify-end gap-3 border-t border-slate-100 pt-4">
        {hasActiveFilters ? (
          <button
            type="button"
            onClick={onClear}
            className="rounded-lg px-3.5 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 hover:text-slate-900 focus:outline-none focus:ring-2 focus:ring-slate-300"
          >
            Clear filters
          </button>
        ) : null}
        <button
          type="submit"
          className="rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white transition hover:bg-emerald-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 focus:ring-offset-2"
        >
          Apply filters
        </button>
      </div>
    </form>
  )
}
