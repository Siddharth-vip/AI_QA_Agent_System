import { useState } from 'react'
import { Outlet } from 'react-router-dom'
import { Header } from './Header'
import { Sidebar } from './Sidebar'

export function AppLayout() {
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  function toggleSidebar() {
    if (window.matchMedia('(max-width: 980px)').matches) {
      setMobileOpen((open) => !open)
      return
    }
    setCollapsed((isCollapsed) => !isCollapsed)
  }

  function closeMobileNavigation() {
    setMobileOpen(false)
  }

  return (
    <div className="app-shell">
      <Sidebar
        collapsed={collapsed}
        mobileOpen={mobileOpen}
        onNavigate={closeMobileNavigation}
      />
      <button
        className={`mobile-sidebar-backdrop${mobileOpen ? ' visible' : ''}`}
        type="button"
        aria-label="Close navigation menu"
        onClick={closeMobileNavigation}
        tabIndex={mobileOpen ? 0 : -1}
      />
      <div className={`app-main${collapsed ? ' sidebar-collapsed' : ''}`}>
        <Header
          onToggleSidebar={toggleSidebar}
        />
        <main className="page-content">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
