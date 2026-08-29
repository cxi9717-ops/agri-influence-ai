import { Navigate, Route, Routes } from 'react-router-dom'
import { DashboardLayout } from './components/DashboardLayout'
import { InfluencerDetailPage } from './features/influencers/InfluencerDetailPage'
import { InfluencerListPage } from './features/influencers/InfluencerListPage'
import { CampaignListPage } from './features/campaigns/CampaignListPage'
import { CampaignDetailPage } from './features/campaigns/CampaignDetailPage'
import { CampaignCreatePage } from './features/campaigns/CampaignCreatePage'
import { CollaborationsPage } from './features/collaborations/CollaborationsPage'
import { AnalyticsPage } from './features/analytics/AnalyticsPage'

function App() {
  return (
    <Routes>
      <Route element={<DashboardLayout />}>
        <Route path="/influencers" element={<InfluencerListPage />} />
        <Route path="/influencers/:id" element={<InfluencerDetailPage />} />
        <Route path="/campaigns" element={<CampaignListPage />} />
        <Route path="/campaigns/new" element={<CampaignCreatePage />} />
        <Route path="/campaigns/:id" element={<CampaignDetailPage />} />
        <Route path="/collaborations" element={<CollaborationsPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/influencers" replace />} />
    </Routes>
  )
}

export default App
