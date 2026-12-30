import { Navigate, Route, Routes } from 'react-router-dom'
import { AppLayout } from '../components/layout/AppLayout'
import { AgentsPage } from '../pages/Agents/AgentsPage'
import { DashboardPage } from '../pages/Dashboard/DashboardPage'
import { HistoryPage } from '../pages/History/HistoryPage'
import { PlaceholderPage } from '../pages/PlaceholderPage'
import { CreateProjectPage } from '../pages/Projects/CreateProjectPage'
import { ProjectDetailsPage } from '../pages/Projects/ProjectDetailsPage'
import { ProjectsPage } from '../pages/Projects/ProjectsPage'
import { ReportsPage } from '../pages/Reports/ReportsPage'
import { SettingsPage } from '../pages/Settings/SettingsPage'
import { WorkflowPage } from '../pages/Workflow/WorkflowPage'
import { ProjectsProvider } from '../services/ProjectsProvider'

export function AppRoutes() {
  return (
    <ProjectsProvider>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="workflow" element={<WorkflowPage />} />
          <Route path="projects" element={<ProjectsPage />} />
          <Route path="projects/new" element={<CreateProjectPage />} />
          <Route path="projects/:projectId" element={<ProjectDetailsPage />} />
          <Route path="agents" element={<AgentsPage />} />
          <Route path="test-cases" element={<Navigate to="/workflow" replace />} />
          <Route path="automation" element={<Navigate to="/workflow" replace />} />
          <Route path="execution" element={<Navigate to="/workflow" replace />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="history" element={<HistoryPage />} />
          <Route path="settings" element={<SettingsPage />} />
          <Route path="help" element={<PlaceholderPage />} />
          <Route path="*" element={<Navigate to="/workflow" replace />} />
        </Route>
      </Routes>
    </ProjectsProvider>
  )
}
