import {
  ArrowUpRight,
  Bot,
  CheckCircle2,
  FolderKanban,
  ListChecks,
} from 'lucide-react'
import type { DashboardStat } from '../../types'

const iconByType = {
  projects: FolderKanban,
  cases: ListChecks,
  executions: Bot,
  passRate: CheckCircle2,
} as const

interface StatCardProps {
  stat: DashboardStat
}

export function StatCard({ stat }: StatCardProps) {
  const Icon = iconByType[stat.icon]

  return (
    <article className="stat-card">
      <div className="stat-topline">
        <span className="stat-label">{stat.label}</span>
        <span className={`stat-icon ${stat.tone}`}>
          <Icon size={17} strokeWidth={1.9} aria-hidden="true" />
        </span>
      </div>
      <div className="stat-value">{stat.value}</div>
      <div className="stat-bottomline">
        <span className="stat-trend">
          <ArrowUpRight size={13} aria-hidden="true" />
          {stat.trend}
        </span>
        <span>{stat.helper}</span>
      </div>
    </article>
  )
}
