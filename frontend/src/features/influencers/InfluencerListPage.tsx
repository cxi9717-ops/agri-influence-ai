import { useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  influencerFiltersToSearchParams,
  type InfluencerFilters as FilterValues,
  type SocialPlatform,
  type WorkflowStatus,
} from '../../api/influencers'
import { InfluencerFilters } from './InfluencerFilters'
import { InfluencerTable } from './InfluencerTable'
import { LoadingState, PageState } from './PageState'
import { useInfluencers } from './useInfluencers'

export function InfluencerListPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const queryString = searchParams.toString()
  const filters = useMemo<FilterValues>(
    () => {
      const currentParams = new URLSearchParams(queryString)
      return {
        search: currentParams.get('search') ?? undefined,
        platform:
          (currentParams.get('platform') as SocialPlatform | null) ?? undefined,
        country: currentParams.get('country') ?? undefined,
        region: currentParams.get('region') ?? undefined,
        crop: currentParams.get('crop') ?? undefined,
        category: currentParams.get('category') ?? undefined,
        min_followers: currentParams.get('min_followers') ?? undefined,
        max_followers: currentParams.get('max_followers') ?? undefined,
        status:
          (currentParams.get('status') as WorkflowStatus | null) ?? undefined,
      }
    },
    [queryString],
  )
  const hasActiveFilters = queryString.length > 0
  const { data: influencers, error, isLoading, reload } = useInfluencers(filters)

  function applyFilters(nextFilters: FilterValues) {
    setSearchParams(influencerFiltersToSearchParams(nextFilters))
  }

  function clearFilters() {
    setSearchParams(new URLSearchParams())
  }

  return (
    <div className="mx-auto max-w-[1500px]">
      <div className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="text-sm font-medium text-emerald-700">Influencer intelligence</p>
          <h1 className="mt-1 text-2xl font-semibold tracking-tight text-slate-950 sm:text-3xl">
            Influencer Database
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">
            Review agricultural creators, audience signals, content focus, and relationship status across North America.
          </p>
        </div>

        {!isLoading && !error ? (
          <div className="flex items-center gap-2 self-start rounded-lg border border-slate-200 bg-white px-3.5 py-2 shadow-sm sm:self-auto">
            <span className="text-lg font-semibold tabular-nums text-slate-900">
              {influencers.length}
            </span>
            <span className="text-xs font-medium uppercase tracking-wide text-slate-500">
              Profiles
            </span>
          </div>
        ) : null}
      </div>

      <InfluencerFilters
        key={queryString}
        initialValues={filters}
        hasActiveFilters={hasActiveFilters}
        onApply={applyFilters}
        onClear={clearFilters}
      />

      {isLoading ? <LoadingState /> : null}
      {!isLoading && error ? (
        <PageState
          title="Influencer data could not be loaded"
          description={`${error}. Confirm that the backend is running, then try again.`}
          actionLabel="Try again"
          onAction={reload}
        />
      ) : null}
      {!isLoading && !error && influencers.length === 0 ? (
        <PageState
          title={hasActiveFilters ? 'No matching influencers' : 'No influencers yet'}
          description={
            hasActiveFilters
              ? 'Try changing or clearing one or more filters.'
              : 'Influencer profiles will appear here after they are added through the API or demo seed script.'
          }
          actionLabel={hasActiveFilters ? 'Clear filters' : undefined}
          onAction={hasActiveFilters ? clearFilters : undefined}
        />
      ) : null}
      {!isLoading && !error && influencers.length > 0 ? (
        <InfluencerTable influencers={influencers} />
      ) : null}
    </div>
  )
}
