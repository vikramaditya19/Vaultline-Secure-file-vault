import { describe, expect, it } from 'vitest'
import {
  formatBytes,
  formatDate,
  formatRelativeTime,
  initialsFromEmail,
  extensionFromFilename,
} from './formatters'

describe('formatters utility suite', () => {
  describe('formatBytes', () => {
    it('formats zero bytes correctly', () => {
      expect(formatBytes(0)).toBe('0 B')
    })

    it('formats small byte values without units', () => {
      expect(formatBytes(512)).toBe('512 B')
    })

    it('formats kilobytes accurately', () => {
      expect(formatBytes(1024)).toBe('1.0 KB')
      expect(formatBytes(2048)).toBe('2.0 KB')
      expect(formatBytes(15360)).toBe('15 KB')
    })

    it('formats megabytes and gigabytes', () => {
      expect(formatBytes(1024 * 1024)).toBe('1.0 MB')
      expect(formatBytes(50 * 1024 * 1024)).toBe('50 MB')
      expect(formatBytes(2 * 1024 * 1024 * 1024)).toBe('2.0 GB')
    })
  })

  describe('formatDate', () => {
    it('returns an em-dash for undefined or null dates', () => {
      expect(formatDate(null)).toBe('—')
      expect(formatDate(undefined)).toBe('—')
      expect(formatDate('')).toBe('—')
    })

    it('formats valid ISO date strings', () => {
      const formatted = formatDate('2026-09-14T10:00:00.000Z')
      expect(formatted).toContain('2026')
      expect(formatted).toContain('Sep')
    })
  })

  describe('formatRelativeTime', () => {
    it('returns "just now" for times under a minute ago', () => {
      const now = new Date().toISOString()
      expect(formatRelativeTime(now)).toBe('just now')
    })

    it('formats minutes ago properly', () => {
      const fiveMinAgo = new Date(Date.now() - 5 * 60 * 1000).toISOString()
      expect(formatRelativeTime(fiveMinAgo)).toBe('5m ago')
    })

    it('formats hours ago properly', () => {
      const threeHoursAgo = new Date(Date.now() - 3 * 3600 * 1000).toISOString()
      expect(formatRelativeTime(threeHoursAgo)).toBe('3h ago')
    })
  })

  describe('initialsFromEmail', () => {
    it('extracts two uppercase letters from an email address', () => {
      expect(initialsFromEmail('vikramaditya@vaultline.dev')).toBe('VI')
      expect(initialsFromEmail('alice@example.com')).toBe('AL')
    })

    it('falls back gracefully on empty string', () => {
      expect(initialsFromEmail('')).toBe('?')
      expect(initialsFromEmail(null)).toBe('?')
    })
  })

  describe('extensionFromFilename', () => {
    it('extracts uppercase file extension', () => {
      expect(extensionFromFilename('report.pdf')).toBe('PDF')
      expect(extensionFromFilename('archive.tar.gz')).toBe('GZ')
      expect(extensionFromFilename('financials.xlsx')).toBe('XLSX')
    })

    it('defaults to FILE when extension is missing', () => {
      expect(extensionFromFilename('LICENSE')).toBe('FILE')
      expect(extensionFromFilename('')).toBe('FILE')
    })
  })
})
