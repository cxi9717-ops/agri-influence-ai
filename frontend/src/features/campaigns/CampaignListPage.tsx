import { Link, useNavigate } from 'react-router-dom'
import { type Campaign, type CampaignStatus } from '../../api/campaigns'
import { LoadingState, PageState } from '../influencers/PageState'
import { useCampaigns } from './useCampaigns'

const statusLabels: Record<CampaignStatus, string> = {
  draft: 'Draft',
  planning: 'Planning',
  active: 'Active',
  completed: 'Completed',
  archived: 'Archived',
}
const objectiveLabels: Record<Campaign['objective'], string> = {
  brand_awareness: 'Brand Awareness',
  product_review: 'Product Review',
  lead_generation: 'Lead Generation',
  product_launch: 'Product Launch',
  dealer_promotion: 'Dealer Promotion',
}

function shortDate(value: string | null) {
  return value ? new Date(`${value}T00:00:00`).toLocaleDateString() : 'Not set'
}

function CampaignTable({ campaigns }: { campaigns: Campaign[] }) {
  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[900px] text-left">
          <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-5 py-3">Campaign</th>
              <th className="px-5 py-3">Objective</th>
              <th className="px-5 py-3">Status</th>
              <th className="px-5 py-3">Timeline</th>
              <th className="px-5 py-3 text-right">Targeting</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {campaigns.map((campaign) => (
              <tr key={campaign.id} className="hover:bg-slate-50">
                <td className="px-5 py-4">
                  <Link
                    to={`/campaigns/${campaign.id}`}
                    className="font-medium text-slate-900 hover:text-emerald-700"
                  >
                    {campaign.name}
                  </Link>
                  <p className="mt-1 text-xs text-slate-500">{campaign.product}</p>
                </td>
                <td className="px-5 py-4 text-sm text-slate-600">
                  {objectiveLabels[campaign.objective]}
                </td>
                <td className="px-5 py-4">
                  <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-medium text-slate-700">
                    {statusLabels[campaign.status]}
                  </span>
                </td>
                <td className="px-5 py-4 text-sm text-slate-600">
                  {shortDate(campaign.start_date)} – {shortDate(campaign.end_date)}
                </td>
                <td className="px-5 py-4 text-right text-sm tabular-nums text-slate-600">
                  {campaign.target_countries.length} countries ·{' '}
                  {campaign.target_platforms.length} platforms
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export function CampaignListPage() {
  const navigate = useNavigate()
  const { data, error, isLoading, reload } = useCampaigns()

  return (
    <div className="mx-auto max-w-[1500px]">
      <div className="mb-7 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="text-sm font-medium text-emerald-700">Campaign operations</p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-slate-950">Campaigns</h1>
          <p className="mt-2 text-sm text-slate-500">
            Plan and manage agricultural technology influencer campaigns.
          </p>
        </div>
        <Link to="/campaigns/new" className="self-start rounded-lg bg-emerald-700 px-4 py-2.5 text-sm font-medium text-white hover:bg-emerald-800">
          Create campaign
        </Link>
      </div>
      {isLoading ? (
        <LoadingState />
      ) : error ? (
        <PageState title="Campaigns could not be loaded" description={error} actionLabel="Try again" onAction={reload} />
      ) : data.length === 0 ? (
        <PageState
          title="No campaigns yet"
          description="Create your first campaign to start organizing objectives, targeting, budget, and timing."
          actionLabel="Create campaign"
          onAction={() => navigate('/campaigns/new')}
        />
      ) : (
        <CampaignTable campaigns={data} />
      )}
    </div>
  )
}
