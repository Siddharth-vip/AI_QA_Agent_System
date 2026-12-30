import { Sparkles } from 'lucide-react'
import { NavLink } from 'react-router-dom'
import { primaryNavigation, secondaryNavigation } from './navigation'

interface SidebarProps {
  collapsed: boolean
  mobileOpen: boolean
  onNavigate: () => void
}

export function Sidebar({ collapsed, mobileOpen, onNavigate }: SidebarProps) {
  return (
    <aside
      className={`app-sidebar${collapsed ? ' is-collapsed' : ''}${mobileOpen ? ' mobile-open' : ''}`}
      aria-label="Main navigation"
    >
      <div className="sidebar-brand">
        <div className="brand-mark" aria-hidden="true">
          <Sparkles size={19} strokeWidth={2.2} />
        </div>
        <span className="brand-title">AI QA Agent</span>
      </div>

      <nav className="sidebar-nav">
        <p className="sidebar-section-label">Workspace</p>
        {primaryNavigation.map(({ label, path, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            end={path === '/'}
            className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
            onClick={onNavigate}
            title={collapsed ? label : undefined}
          >
            <Icon className="nav-icon" size={18} strokeWidth={1.8} aria-hidden="true" />
            <span className="nav-label">{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        {secondaryNavigation.map(({ label, path, icon: Icon }) => (
          <NavLink
            key={path}
            to={path}
            className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
            onClick={onNavigate}
            title={collapsed ? label : undefined}
          >
            <Icon className="nav-icon" size={18} strokeWidth={1.8} aria-hidden="true" />
            <span className="nav-label">{label}</span>
          </NavLink>
        ))}
        <div className="sidebar-version">AI QA Agent · v1.0.0</div>
      </div>
    </aside>
  )
}
