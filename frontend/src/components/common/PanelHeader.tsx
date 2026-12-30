import type { ReactNode } from 'react'

interface PanelHeaderProps {
  title: string
  description?: string
  action?: ReactNode
}

export function PanelHeader({ title, description, action }: PanelHeaderProps) {
  return (
    <div className="panel-header">
      <div>
        <h3 className="panel-title">{title}</h3>
        {description && <p className="panel-description">{description}</p>}
      </div>
      {action}
    </div>
  )
}
