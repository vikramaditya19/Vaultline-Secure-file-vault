import { describe, expect, it } from 'vitest'
import { isValidEmail, validatePassword, passwordsMatch } from './validators'

describe('validators utility suite', () => {
  describe('isValidEmail', () => {
    it('approves standard email addresses', () => {
      expect(isValidEmail('user@vaultline.dev')).toBe(true)
      expect(isValidEmail('vikramaditya@gmail.com')).toBe(true)
      expect(isValidEmail('test.account+alias@sub.domain.org')).toBe(true)
    })

    it('rejects malformed email strings', () => {
      expect(isValidEmail('not-an-email')).toBe(false)
      expect(isValidEmail('missing@domain')).toBe(false)
      expect(isValidEmail('@nodomain.com')).toBe(false)
      expect(isValidEmail('')).toBe(false)
    })
  })

  describe('validatePassword', () => {
    it('accepts strong passwords meeting all requirements', () => {
      expect(validatePassword('StrongVaultPassword2026!')).toBeNull()
      expect(validatePassword('SecureCode42')).toBeNull()
    })

    it('rejects passwords shorter than 10 characters', () => {
      const error = validatePassword('Short1A')
      expect(error).toContain('Use at least 10 characters')
    })

    it('requires both uppercase and lowercase characters', () => {
      const errorAllLower = validatePassword('alllowercase1234')
      expect(errorAllLower).toContain('Mix uppercase and lowercase')

      const errorAllUpper = validatePassword('ALLUPPERCASE1234')
      expect(errorAllUpper).toContain('Mix uppercase and lowercase')
    })

    it('requires at least one number', () => {
      const errorNoNum = validatePassword('PasswordWithoutNumbers')
      expect(errorNoNum).toContain('Include at least one number')
    })
  })

  describe('passwordsMatch', () => {
    it('returns true when password and confirmation match', () => {
      expect(passwordsMatch('VaultlineKey2026', 'VaultlineKey2026')).toBe(true)
    })

    it('returns false when password and confirmation differ', () => {
      expect(passwordsMatch('VaultlineKey2026', 'WrongPassword2026')).toBe(false)
    })

    it('returns false for empty passwords', () => {
      expect(passwordsMatch('', '')).toBe(false)
    })
  })
})
