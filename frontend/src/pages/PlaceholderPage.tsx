import { useLocation } from 'react-router-dom'
import { Sparkles } from 'lucide-react'
import { DemoBadge } from '../components/common/DemoBadge'
import { PageIntro } from '../components/common/PageIntro'
import { pageTitles } from '../components/layout/navigation'

const descriptions: Record<string, string> = {
  '/projects': 'Organize applications, environments, and quality initiatives in one workspace.',
  '/agents': 'Explore AI agents that help turn requirements into reliable QA workflows.',
  '/test-cases': 'Manage test coverage, review generated cases, and trace them back to requirements.',
  '/automation': 'Build and maintain automation scripts across your test projects.',
  '/execution': 'Choose a test suite and prepare your next execution.',
  '/reports': 'Review quality trends and share clear, evidence-based reports.',
  '/history': 'Browse previous runs and inspect their execution evidence.',
  '/settings': 'Manage workspace preferences and account settings.',
  '/help': 'Find guidance for using the AI QA Agent workspace.',
}

export function PlaceholderPage() {
  const { pathname } = useLocation()
  const title = pageTitles[pathname] ?? 'Page not found'
  const description = descriptions[pathname] ?? 'This destination is not available in the current workspace.'

  return (
    <>
      <PageIntro
        title={title}
        description={description}
        action={<DemoBadge />}
      />
      <section className="placeholder-card">
        <div className="placeholder-icon" aria-hidden="true">
          <Sparkles size={23} strokeWidth={1.8} />
        </div>
        <h3>{title} workspace</h3>
        <p>
          This page is ready for its next feature. The dashboard currently uses
          clearly labeled demonstration data and is not connected to a backend.
        </p>
      </section>
    </>
  )
}
