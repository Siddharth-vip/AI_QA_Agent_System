import type { ReactNode } from 'react'

interface PageIntroProps {
  title: string
  description: string
  action?: ReactNode
}

export function PageIntro({ title, description, action }: PageIntroProps) {
  return (
    <div className="page-intro">
      <div>
        <h2>{title}</h2>
        <p>{description}</p>
      </div>
      {action}
    </div>
  )
}
