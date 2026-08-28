import { Navigate, Route, Routes } from 'react-router-dom'
import { DashboardLayout } from './components/DashboardLayout'
import { InfluencerListPage } from './features/influencers/InfluencerListPage'

function App() {
  return (
    <Routes>
      <Route element={<DashboardLayout />}>
        <Route path="/influencers" element={<InfluencerListPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/influencers" replace />} />
    </Routes>
  )
}

export default App
