
import { BrowserRouter, Routes, Route } from 'react-router-dom'

import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import DashboardLayout from './layouts/DashboardLayout'
import DashboardPage from './pages/DashboardPage'
import ScannerPage from './pages/ScannerPage'
import HistoryPage from './pages/HistoryPage'
import ThreatAnalysisPage from './pages/ThreatAnalysisPage'
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />

        <Route path="/dashboard" element={<DashboardLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="scanner" element={<ScannerPage />} />
          <Route path="domains" element={<DomainIntelligencePage />} />
          <Route path="history" element={<HistoryPage />} />
          <Route path="threats" element={<ThreatAnalysisPage />} />
          <Route path="reports" element={<ReportsPage />} />
<Route path="model-performance" element={<ReportsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
import DomainIntelligencePage from './pages/DomainIntelligencePage'
import ReportsPage from './pages/ReportsPage'