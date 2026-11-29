import { Link, Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { VaultlineLogo } from '../components/common/VaultlineLogo'
import './AuthLayout.css'

export function AuthLayout() {
  const { isAuthenticated } = useAuth()

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />
  }

  return (
    <div className="auth-layout">
      <div className="auth-layout__panel">
        <Link to="/" className="auth-layout__brand" title="Back to Vaultline Home">
          <VaultlineLogo size={36} />
          <span>Vaultline</span>
        </Link>
        <Outlet />
      </div>
    </div>
  )
}
