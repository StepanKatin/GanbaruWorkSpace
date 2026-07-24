import { NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'
import { nextcloudUrl } from '../config'
import { isAdmin } from '../roles'

export function AppShell() {
  const { user, logout } = useAuth()
  if (!user) return null

  return (
    <div className="shell">
      <header className="shell__top">
        <div className="shell__brand">
          <span className="shell__logo">Ganbaru</span>
          <span className="shell__product">Work Space</span>
        </div>
        <nav className="shell__nav" aria-label="Основное">
          <NavLink to="/" end>
            Профиль
          </NavLink>
          <NavLink to="/telemetry">Telemetry</NavLink>
          {isAdmin(user.role) ? <NavLink to="/users">Пользователи</NavLink> : null}
          <a href={nextcloudUrl()} target="_blank" rel="noreferrer">
            Nextcloud
          </a>
        </nav>
        <div className="shell__user">
          <span>
            {user.name}
            <em>{user.role}</em>
          </span>
          <button className="btn btn--ghost btn--small" type="button" onClick={() => void logout()}>
            Выйти
          </button>
        </div>
      </header>
      <main className="shell__main">
        <Outlet />
      </main>
    </div>
  )
}
