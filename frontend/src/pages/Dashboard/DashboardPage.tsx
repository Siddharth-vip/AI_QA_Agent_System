import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Play } from 'lucide-react'
import { DemoBadge } from '../../components/common/DemoBadge'
import { PageIntro } from '../../components/common/PageIntro'
import { QuickActions } from '../../components/common/QuickActions'
import { RecentExecutionsTable } from '../../components/common/RecentExecutionsTable'
import { ExecutionTrendsChart } from '../../components/charts/ExecutionTrendsChart'
import { ResultsDistributionChart } from '../../components/charts/ResultsDistributionChart'
import { StatCard } from '../../components/charts/StatCard'
import { api } from '../../services/api'
import { demoDashboardStats } from '../../services/dashboardDemoData'
import type { DashboardStat, DashboardSummary } from '../../types'

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null)

  useEffect(() => {
    api.getDashboardSummary().then(setSummary).catch(() => {})
  }, [])

  const hasLiveRuns = Boolean(summary && summary.total_runs > 0)
  const liveStats: DashboardStat[] = summary
    ? [
        {
          label: 'Total Projects',
          value: String(summary.total_projects),
          trend: 'Live',
          helper: 'PostgreSQL',
          tone: 'blue',
          icon: 'projects',
        },
        {
          label: 'Generated Test Cases',
          value: String(summary.total_test_cases),
          trend: `${summary.total_runs} runs`,
          helper: 'All workflows',
          tone: 'violet',
          icon: 'cases',
        },
        {
          label: 'Total Executions',
          value: String(summary.total_executions),
          trend: 'Playwright',
          helper: 'Wrapper runs',
          tone: 'cyan',
          icon: 'executions',
        },
        {
          label: 'Overall Pass Rate',
          value: `${summary.overall_pass_rate}%`,
          trend: 'Actual',
          helper: 'Execution results',
          tone: 'green',
          icon: 'passRate',
        },
      ]
    : demoDashboardStats

  return (
    <>
      <PageIntro
        title="Dashboard Overview"
        description="Track quality signals or launch the integrated 6-stage AI QA workflow."
        action={
          <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
            {!hasLiveRuns && <DemoBadge />}
            <Link className="project-primary-button" to="/workflow">
              <Play size={15} /> Open QA Workflow
            </Link>
          </div>
        }
      />

      <section className="stats-grid" aria-label="Workspace statistics">
        {(hasLiveRuns ? liveStats : demoDashboardStats).map((stat) => (
          <StatCard key={stat.label} stat={stat} />
        ))}
      </section>

      <section className="charts-grid" aria-label="Test execution charts">
        <ExecutionTrendsChart />
        <ResultsDistributionChart />
      </section>

      <RecentExecutionsTable />
      <QuickActions />
    </>
  )
}
