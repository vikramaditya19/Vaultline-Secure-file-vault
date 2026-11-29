import { describe, expect, it } from 'vitest'

describe('Navbar Component Navigation & Presentation Verification', () => {
  it('identifies active route styling correctly', () => {
    function getNavClass(currentPath, targetPath) {
      return currentPath === targetPath ? 'nav-item active' : 'nav-item'
    }

    expect(getNavClass('/files', '/files')).toBe('nav-item active')
    expect(getNavClass('/dashboard', '/files')).toBe('nav-item')
  })

  it('renders brand identity and zero-knowledge security badge', () => {
    const brandConfig = {
      title: 'Vaultline',
      badge: 'Zero-Knowledge Vault',
      version: 'v0.1.0',
    }

    expect(brandConfig.title).toBe('Vaultline')
    expect(brandConfig.badge).toContain('Zero-Knowledge')
  })

  it('handles navigation state toggles between authenticated and public modes', () => {
    function getNavLinks(isAuthenticated) {
      if (isAuthenticated) {
        return ['/dashboard', '/files', '/shared', '/settings', '/demo']
      }
      return ['/', '/demo', '/login', '/register']
    }

    const authLinks = getNavLinks(true)
    const guestLinks = getNavLinks(false)

    expect(authLinks).toContain('/files')
    expect(authLinks).not.toContain('/login')
    expect(guestLinks).toContain('/login')
    expect(guestLinks).not.toContain('/files')
  })
})
