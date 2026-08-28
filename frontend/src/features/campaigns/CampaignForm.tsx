import { useState, type FormEvent } from 'react'
import {
  saveCampaign,
  type Campaign,
  type CampaignLookup,
  type CampaignObjective,
  type CampaignPayload,
  type CampaignStatus,
  type SocialPlatform,
} from '../../api/campaigns'
import { useCampaignLookups } from './useCampaignLookups'

const objectives: Array<[CampaignObjective, string]> = [
  ['brand_awareness', 'Brand Awareness'],
  ['product_review', 'Product Review'],
  ['lead_generation', 'Lead Generation'],
  ['product_launch', 'Product Launch'],
  ['dealer_promotion', 'Dealer Promotion'],
]
const statuses: Array<[CampaignStatus, string]> = [
  ['draft', 'Draft'],
  ['planning', 'Planning'],
  ['active', 'Active'],
  ['completed', 'Completed'],
  ['archived', 'Archived'],
]
const platforms: SocialPlatform[] = ['youtube', 'instagram', 'facebook', 'tiktok']
const inputClass =
  'mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:border-emerald-600 focus:ring-2 focus:ring-emerald-100'

interface CampaignFormProps {
  campaign?: Campaign
  onSaved: (campaign: Campaign) => void
  onCancel: () => void
}

interface FormValues {
  name: string
  product: string
  description: string
  objective: CampaignObjective
  status: CampaignStatus
  min: string
  max: string
  start: string
  end: string
  budget: string
  currency: string
  countries: string
  regions: string
  cropIds: number[]
  categoryIds: number[]
  selectedPlatforms: SocialPlatform[]
}

function initialValues(campaign?: Campaign): FormValues {
  return {
    name: campaign?.name ?? '',
    product: campaign?.product ?? '',
    description: campaign?.description ?? '',
    objective: campaign?.objective ?? 'brand_awareness',
    status: campaign?.status ?? 'draft',
    min: campaign?.preferred_min_followers?.toString() ?? '',
    max: campaign?.preferred_max_followers?.toString() ?? '',
    start: campaign?.start_date ?? '',
    end: campaign?.end_date ?? '',
    budget: campaign?.budget_amount ?? '',
    currency: campaign?.budget_currency ?? '',
    countries: campaign?.target_countries.map((item) => item.country_code).join(', ') ?? '',
    regions:
      campaign?.target_regions
        .map((item) => `${item.country_code}:${item.region}`)
        .join('\n') ?? '',
    cropIds: campaign?.target_crops.map((item) => item.id) ?? [],
    categoryIds: campaign?.target_content_categories.map((item) => item.id) ?? [],
    selectedPlatforms: campaign?.target_platforms.map((item) => item.platform) ?? [],
  }
}

function parseCountries(value: string): string[] {
  if (!value.trim()) return []

  const countries = value.split(',').map((item) => item.trim().toUpperCase())

  if (countries.some((country) => !country || !/^[A-Z]{2}$/.test(country))) {
    throw new Error('Countries must be comma-separated two-letter codes, such as US, CA.')
  }
  if (new Set(countries).size !== countries.length) {
    throw new Error('Target countries must not contain duplicates.')
  }
  return countries
}

function parseRegions(
  value: string,
  countries: string[],
): Array<{ country_code: string; region: string }> {
  const regions = value
    .split('\n')
    .map((line, index) => ({ line: line.trim(), number: index + 1 }))
    .filter((item) => item.line.length > 0)
    .map(({ line, number }) => {
      const separator = line.indexOf(':')
      if (
        separator <= 0 ||
        separator === line.length - 1 ||
        separator !== line.lastIndexOf(':')
      ) {
        throw new Error(`Region line ${number} must use COUNTRY:Region, such as US:Iowa.`)
      }
      const countryCode = line.slice(0, separator).trim().toUpperCase()
      const region = line.slice(separator + 1).trim()
      if (!/^[A-Z]{2}$/.test(countryCode) || !region) {
        throw new Error(`Region line ${number} must use a two-letter country code and a region.`)
      }
      if (!countries.includes(countryCode)) {
        throw new Error(`Region line ${number} uses ${countryCode}, which is not a target country.`)
      }
      return { country_code: countryCode, region }
    })

  const keys = regions.map((item) => `${item.country_code}:${item.region.toLocaleLowerCase()}`)
  if (new Set(keys).size !== keys.length) {
    throw new Error('Target regions must not contain duplicates.')
  }
  return regions
}

function validateForm(values: FormValues): void {
  if (!values.name.trim() || !values.product.trim()) {
    throw new Error('Campaign name and product are required.')
  }
  const minimum = values.min === '' ? null : Number(values.min)
  const maximum = values.max === '' ? null : Number(values.max)
  if (minimum !== null && (!Number.isInteger(minimum) || minimum < 0)) {
    throw new Error('Minimum followers must be a non-negative whole number.')
  }
  if (maximum !== null && (!Number.isInteger(maximum) || maximum < 0)) {
    throw new Error('Maximum followers must be a non-negative whole number.')
  }
  if (minimum !== null && maximum !== null && minimum > maximum) {
    throw new Error('Minimum followers cannot exceed maximum followers.')
  }
  if (values.start && values.end && values.start > values.end) {
    throw new Error('Campaign end date cannot be before its start date.')
  }
  if (Boolean(values.budget) !== Boolean(values.currency.trim())) {
    throw new Error('Budget amount and currency must be provided together.')
  }
  if (values.currency && !/^[A-Za-z]{3}$/.test(values.currency.trim())) {
    throw new Error('Currency must be a three-letter code, such as USD or CAD.')
  }
}

function LookupChoices({
  legend,
  options,
  selectedIds,
  onChange,
}: {
  legend: string
  options: CampaignLookup[]
  selectedIds: number[]
  onChange: (ids: number[]) => void
}) {
  return (
    <fieldset className="text-xs font-medium text-slate-600 sm:col-span-2 lg:col-span-3">
      <legend>{legend}</legend>
      {options.length === 0 ? (
        <p className="mt-2 text-sm font-normal text-slate-500">No active options are available.</p>
      ) : (
        <div className="mt-2 flex flex-wrap gap-x-5 gap-y-3">
          {options.map((option) => (
            <label
              key={option.id}
              className="flex items-center gap-2 text-sm font-normal text-slate-700"
            >
              <input
                type="checkbox"
                checked={selectedIds.includes(option.id)}
                onChange={(event) =>
                  onChange(
                    event.target.checked
                      ? [...selectedIds, option.id]
                      : selectedIds.filter((id) => id !== option.id),
                  )
                }
              />
              {option.name}
            </label>
          ))}
        </div>
      )}
    </fieldset>
  )
}

export function CampaignForm({ campaign, onSaved, onCancel }: CampaignFormProps) {
  const [values, setValues] = useState(() => initialValues(campaign))
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const lookups = useCampaignLookups()

  function set<Key extends keyof FormValues>(key: Key, value: FormValues[Key]) {
    setValues((current) => ({ ...current, [key]: value }))
  }

  async function submit(event: FormEvent) {
    event.preventDefault()
    setError(null)

    let payload: CampaignPayload
    try {
      validateForm(values)
      const targetCountries = parseCountries(values.countries)
      payload = {
        name: values.name.trim(),
        product: values.product.trim(),
        description: values.description.trim() || null,
        objective: values.objective,
        status: values.status,
        preferred_min_followers: values.min ? Number(values.min) : null,
        preferred_max_followers: values.max ? Number(values.max) : null,
        start_date: values.start || null,
        end_date: values.end || null,
        budget_amount: values.budget || null,
        budget_currency: values.currency.trim().toUpperCase() || null,
        target_countries: targetCountries,
        target_regions: parseRegions(values.regions, targetCountries),
        target_crop_ids: values.cropIds,
        target_platforms: values.selectedPlatforms,
        target_content_category_ids: values.categoryIds,
      }
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Please review the targeting values.')
      return
    }

    setSaving(true)
    try {
      onSaved(await saveCampaign(campaign?.id ?? null, payload))
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Unable to save campaign')
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={submit} className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <label className="text-xs font-medium text-slate-600">
          Campaign name
          <input required value={values.name} onChange={(e) => set('name', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Product
          <input required value={values.product} onChange={(e) => set('product', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Objective
          <select value={values.objective} onChange={(e) => set('objective', e.target.value as CampaignObjective)} className={inputClass}>
            {objectives.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
        <label className="text-xs font-medium text-slate-600">
          Status
          <select value={values.status} onChange={(e) => set('status', e.target.value as CampaignStatus)} className={inputClass}>
            {statuses.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select>
        </label>
        <label className="text-xs font-medium text-slate-600">
          Start date
          <input type="date" value={values.start} onChange={(e) => set('start', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          End date
          <input type="date" value={values.end} onChange={(e) => set('end', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Minimum followers
          <input type="number" min="0" step="1" value={values.min} onChange={(e) => set('min', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Maximum followers
          <input type="number" min="0" step="1" value={values.max} onChange={(e) => set('max', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Budget amount
          <input type="number" min="0" step="0.01" value={values.budget} onChange={(e) => set('budget', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Currency
          <input maxLength={3} value={values.currency} onChange={(e) => set('currency', e.target.value)} placeholder="USD" className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600 sm:col-span-2 lg:col-span-3">
          Description
          <textarea rows={3} value={values.description} onChange={(e) => set('description', e.target.value)} className={inputClass} />
        </label>
        <label className="text-xs font-medium text-slate-600">
          Target countries
          <input value={values.countries} onChange={(e) => set('countries', e.target.value)} placeholder="US, CA" className={inputClass} />
          <span className="mt-1 block font-normal text-slate-400">Comma-separated two-letter codes</span>
        </label>
        <label className="text-xs font-medium text-slate-600 sm:col-span-2">
          Target regions
          <textarea rows={3} value={values.regions} onChange={(e) => set('regions', e.target.value)} placeholder={'US:Iowa\nCA:Ontario'} className={inputClass} />
          <span className="mt-1 block font-normal text-slate-400">One COUNTRY:Region entry per line</span>
        </label>

        {lookups.isLoading ? (
          <p className="text-sm text-slate-500 sm:col-span-2 lg:col-span-3">Loading targeting options…</p>
        ) : lookups.error ? (
          <div className="sm:col-span-2 lg:col-span-3" role="alert">
            <p className="text-sm font-medium text-rose-700">{lookups.error}</p>
            <button type="button" onClick={lookups.retry} className="mt-2 text-sm font-medium text-emerald-700 hover:text-emerald-800">Retry targeting options</button>
          </div>
        ) : (
          <>
            <LookupChoices legend="Target crops" options={lookups.crops} selectedIds={values.cropIds} onChange={(ids) => set('cropIds', ids)} />
            <LookupChoices legend="Content categories" options={lookups.categories} selectedIds={values.categoryIds} onChange={(ids) => set('categoryIds', ids)} />
          </>
        )}

        <fieldset className="text-xs font-medium text-slate-600 sm:col-span-2 lg:col-span-3">
          <legend>Target platforms</legend>
          <div className="mt-2 flex flex-wrap gap-3">
            {platforms.map((platform) => (
              <label key={platform} className="flex items-center gap-2 text-sm font-normal capitalize text-slate-700">
                <input
                  type="checkbox"
                  checked={values.selectedPlatforms.includes(platform)}
                  onChange={(event) => set('selectedPlatforms', event.target.checked ? [...values.selectedPlatforms, platform] : values.selectedPlatforms.filter((item) => item !== platform))}
                />
                {platform}
              </label>
            ))}
          </div>
        </fieldset>
      </div>

      {error ? <p className="mt-4 text-sm font-medium text-rose-700" role="alert">{error}</p> : null}
      <div className="mt-5 flex justify-end gap-3 border-t border-slate-100 pt-4">
        <button type="button" onClick={onCancel} className="rounded-lg px-4 py-2 text-sm text-slate-600 hover:bg-slate-100">Cancel</button>
        <button disabled={saving || lookups.isLoading || Boolean(lookups.error)} className="rounded-lg bg-emerald-700 px-4 py-2 text-sm font-medium text-white disabled:opacity-60">
          {saving ? 'Saving…' : 'Save campaign'}
        </button>
      </div>
    </form>
  )
}
