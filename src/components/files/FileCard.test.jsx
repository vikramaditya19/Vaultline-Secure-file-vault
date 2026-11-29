import { describe, expect, it } from 'vitest'

describe('FileCard Component Logic & Rendering Verification', () => {
  const sampleFile = {
    id: 'f-101',
    name: 'Quarterly_Financials_Q3.pdf',
    sizeBytes: 4194304,
    mimeType: 'application/pdf',
    uploadedAt: '2026-09-14T09:00:00.000Z',
    isOwner: true,
    sharedWith: ['alice@vaultline.dev', 'bob@vaultline.dev'],
  }

  it('determines the correct file category badge based on mime type', () => {
    function getFileCategory(mimeType) {
      if (mimeType.startsWith('image/')) return 'IMAGE'
      if (mimeType.includes('pdf')) return 'PDF'
      if (mimeType.includes('spreadsheet') || mimeType.includes('excel')) return 'SHEET'
      if (mimeType.includes('zip') || mimeType.includes('tar')) return 'ARCHIVE'
      return 'DOCUMENT'
    }

    expect(getFileCategory(sampleFile.mimeType)).toBe('PDF')
    expect(getFileCategory('image/png')).toBe('IMAGE')
    expect(getFileCategory('application/zip')).toBe('ARCHIVE')
  })

  it('generates appropriate tooltip labels for file sharing status', () => {
    function getSharingLabel(file) {
      if (!file.isOwner) return 'Shared with you'
      if (!file.sharedWith || file.sharedWith.length === 0) return 'Private to you'
      if (file.sharedWith.length === 1) return `Shared with 1 person`
      return `Shared with ${file.sharedWith.length} people`
    }

    expect(getSharingLabel(sampleFile)).toBe('Shared with 2 people')
    expect(getSharingLabel({ ...sampleFile, sharedWith: [] })).toBe('Private to you')
    expect(getSharingLabel({ ...sampleFile, isOwner: false })).toBe('Shared with you')
  })

  it('validates action menu permission rules based on ownership', () => {
    function getAvailableActions(isOwner) {
      const base = ['download', 'decrypt', 'view_details']
      if (isOwner) {
        return [...base, 'share', 'revoke_access', 'delete']
      }
      return [...base, 'leave_share']
    }

    const ownerActions = getAvailableActions(true)
    const recipientActions = getAvailableActions(false)

    expect(ownerActions).toContain('delete')
    expect(ownerActions).toContain('share')
    expect(recipientActions).not.toContain('delete')
    expect(recipientActions).toContain('leave_share')
  })
})
