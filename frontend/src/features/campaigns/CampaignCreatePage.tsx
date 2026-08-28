import { useNavigate } from 'react-router-dom'
import { CampaignForm } from './CampaignForm'

export function CampaignCreatePage() {
  const navigate = useNavigate()

  return (
    <div className="mx-auto max-w-[1100px]">
      <p className="text-sm font-medium text-emerald-700">Campaign operations</p>
      <h1 className="mt-1 text-3xl font-semibold tracking-tight text-slate-950">
        Create campaign
      </h1>
      <p className="mb-6 mt-2 text-sm text-slate-500">
        Set the objective, audience targeting, budget, and timeline for a campaign.
      </p>
      <CampaignForm
        onCancel={() => navigate('/campaigns')}
        onSaved={(campaign) => navigate(`/campaigns/${campaign.id}`)}
      />
    </div>
  )
}
