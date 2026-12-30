import { Bell, ChevronDown, ChevronRight, Menu, Search, SidebarClose } from 'lucide-react'
import { useLocation } from 'react-router-dom'
import { pageTitles } from './navigation'

interface HeaderProps {
  onToggleSidebar: () => void
}

export function Header({ onToggleSidebar }: HeaderProps) {
  const { pathname } = useLocation()
  const title = pathname === '/projects/new'
    ? 'Create Project'
    : pathname.startsWith('/projects/')
      ? 'Project Details'
      : pageTitles[pathname] ?? 'AI QA Agent'

  return (
    <header className="topbar">
      <div className="topbar-leading">
        <button
          className="icon-button"
          type="button"
          onClick={onToggleSidebar}
          aria-label="Toggle navigation sidebar"
          title="Toggle sidebar"
        >
          <span className="desktop-sidebar-toggle">
            <SidebarClose size={18} aria-hidden="true" />
          </span>
          <span className="mobile-sidebar-toggle">
            <Menu size={19} aria-hidden="true" />
          </span>
        </button>
        <div className="page-heading">
          <h1>{title}</h1>
          <div className="breadcrumbs" aria-label="Breadcrumb">
            <span>Workspace</span>
            <ChevronRight size={12} aria-hidden="true" />
            <span>{title}</span>
          </div>
        </div>
      </div>

      <div className="topbar-actions">
        <label className="project-select-wrap">
          <span className="sr-only">Select project</span>
          <select className="project-select" defaultValue="all">
            <option value="all">All projects</option>
            <option value="portal">Customer Portal</option>
            <option value="payments">Payments API</option>
            <option value="mobile">Mobile Banking</option>
          </select>
          <ChevronDown size={14} aria-hidden="true" />
        </label>

        <label className="header-search">
          <Search size={16} aria-hidden="true" />
          <span className="sr-only">Search workspace</span>
          <input type="search" placeholder="Search..." />
        </label>

        <button
          className="icon-button notification-button"
          type="button"
          aria-label="Notifications"
          title="Notifications"
        >
          <Bell size={18} aria-hidden="true" />
          <span className="notification-dot" aria-hidden="true" />
        </button>

        <button className="profile-button" type="button" aria-label="User profile: Alex Morgan">
          <span className="profile-avatar" aria-hidden="true">AM</span>
          <span className="profile-info">
            <span className="profile-name">Alex Morgan</span>
            <span className="profile-role">QA Administrator</span>
          </span>
          <ChevronDown className="profile-chevron" size={14} aria-hidden="true" />
        </button>
      </div>
    </header>
  )
}
