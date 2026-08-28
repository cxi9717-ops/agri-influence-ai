import { Navigate, Route, Routes } from 'react-router-dom'
import { DashboardLayout } from './components/DashboardLayout'
import { InfluencerDetailPage } from './features/influencers/InfluencerDetailPage'
import { InfluencerListPage } from './features/influencers/InfluencerListPage'

function App() {
  return (
    <Routes>
      <Route element={<DashboardLayout />}>
        <Route path="/influencers" element={<InfluencerListPage />} />
        <Route path="/influencers/:id" element={<InfluencerDetailPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/influencers" replace />} />
    </Routes>
  )
}

export default App
