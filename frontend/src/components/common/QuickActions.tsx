import { ArrowRight, Bot, FolderPlus, ListPlus, Play } from 'lucide-react'
import { Link } from 'react-router-dom'
import { quickActions } from '../../services/dashboardDemoData'
import type { QuickActionItem } from '../../types'

const iconByType = {
  project: FolderPlus,
  cases: ListPlus,
  automation: Bot,
  play: Play,
} satisfies Record<QuickActionItem['icon'], typeof FolderPlus>

export function QuickActions() {
  return (
    <section className="quick-actions-section" aria-labelledby="quick-actions-title">
      <div className="section-heading">
        <h3 id="quick-actions-title">Quick Actions</h3>
        <p>Jump into your QA workflow</p>
      </div>
      <div className="quick-actions-grid">
        {quickActions.map((action) => {
          const Icon = iconByType[action.icon]
          return (
            <Link className="quick-action" to={action.href} key={action.title}>
              <span className={`quick-action-icon ${action.tone}`}>
                <Icon size={18} strokeWidth={1.9} aria-hidden="true" />
              </span>
              <span className="quick-action-copy">
                <span className="quick-action-title">{action.title}</span>
                <span className="quick-action-description">{action.description}</span>
              </span>
              <ArrowRight className="quick-action-arrow" size={15} aria-hidden="true" />
            </Link>
          )
        })}
      </div>
    </section>
  )
}
