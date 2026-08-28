import type {
  Influencer,
  InfluencerPlatform,
} from '../../api/influencers'
import { Link } from 'react-router-dom'
import { compactNumber, PLATFORM_LABELS } from './presentation'
import { StatusBadge } from './StatusBadge'

function primaryPlatform(influencer: Influencer): InfluencerPlatform | null {
  if (influencer.platforms.length === 0) {
    return null
  }

  return influencer.platforms.reduce((currentPrimary, account) =>
    (account.followers ?? -1) > (currentPrimary.followers ?? -1)
      ? account
      : currentPrimary,
  )
}

function Categories({ influencer }: { influencer: Influencer }) {
  const visibleCategories = influencer.content_categories.slice(0, 2)
  const remainingCount = influencer.content_categories.length - visibleCategories.length

  if (visibleCategories.length === 0) {
    return <span className="text-sm text-slate-400">Not specified</span>
  }

  return (
    <div className="flex max-w-xs flex-wrap gap-1.5">
      {visibleCategories.map((category) => (
        <span
          key={category.id}
          className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-600"
        >
          {category.name}
        </span>
      ))}
      {remainingCount > 0 ? (
        <span className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-500">
          +{remainingCount}
        </span>
      ) : null}
    </div>
  )
}

interface InfluencerTableProps {
  influencers: Influencer[]
}

export function InfluencerTable({ influencers }: InfluencerTableProps) {
  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[1080px] border-collapse text-left">
          <thead>
            <tr className="border-b border-slate-200 bg-slate-50/80 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              <th className="px-5 py-3.5">Influencer</th>
              <th className="px-5 py-3.5">Primary platform</th>
              <th className="px-5 py-3.5">Location</th>
              <th className="px-5 py-3.5 text-right">Followers</th>
              <th className="px-5 py-3.5 text-right">Engagement</th>
              <th className="px-5 py-3.5">Content categories</th>
              <th className="px-5 py-3.5">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {influencers.map((influencer) => {
              const platform = primaryPlatform(influencer)
              return (
                <tr key={influencer.id} className="transition-colors hover:bg-slate-50/70">
                  <td className="px-5 py-4">
                    <Link
                      to={`/influencers/${influencer.id}`}
                      className="font-medium text-slate-900 transition hover:text-emerald-700 focus:outline-none focus:underline"
                    >
                      {influencer.name}
                    </Link>
                    <p className="mt-1 text-xs text-slate-500">
                      {influencer.email ?? 'No email on file'}
                    </p>
                  </td>
                  <td className="px-5 py-4">
                    {platform ? (
                      <div>
                        <p className="text-sm font-medium text-slate-700">
                          {PLATFORM_LABELS[platform.platform]}
                        </p>
                        <p className="mt-1 max-w-40 truncate text-xs text-slate-500">
                          @{platform.handle}
                        </p>
                      </div>
                    ) : (
                      <span className="text-sm text-slate-400">No account</span>
                    )}
                  </td>
                  <td className="px-5 py-4 text-sm text-slate-600">
                    {influencer.region
                      ? `${influencer.region}, ${influencer.country_code}`
                      : influencer.country_code}
                  </td>
                  <td className="px-5 py-4 text-right text-sm font-medium tabular-nums text-slate-800">
                    {platform?.followers == null
                      ? '—'
                      : compactNumber.format(platform.followers)}
                  </td>
                  <td className="px-5 py-4 text-right text-sm font-medium tabular-nums text-slate-800">
                    {platform?.engagement_rate == null
                      ? '—'
                      : `${Number(platform.engagement_rate).toFixed(2)}%`}
                  </td>
                  <td className="px-5 py-4">
                    <Categories influencer={influencer} />
                  </td>
                  <td className="px-5 py-4">
                    <StatusBadge status={influencer.workflow_status} />
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
