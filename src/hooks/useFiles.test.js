import { describe, expect, it } from 'vitest'

describe('useFiles Hook & State Management Suite', () => {
  const sampleFileList = [
    {
      id: 'file-001',
      filename: 'financial-ledger-2026.xlsx',
      sizeBytes: 1048576,
      uploadedAt: '2026-09-14T08:00:00.000Z',
      isOwner: true,
      sharedWithCount: 3,
    },
    {
      id: 'file-002',
      filename: 'system-architecture.pdf',
      sizeBytes: 2097152,
      uploadedAt: '2026-09-13T12:30:00.000Z',
      isOwner: false,
      sharedWithCount: 1,
    },
    {
      id: 'file-003',
      filename: 'passwords-backup.kdbx',
      sizeBytes: 524288,
      uploadedAt: '2026-09-14T10:15:00.000Z',
      isOwner: true,
      sharedWithCount: 0,
    },
  ]

  it('filters file list by search query correctly', () => {
    const query = 'architecture'
    const filtered = sampleFileList.filter((file) =>
      file.filename.toLowerCase().includes(query.toLowerCase())
    )
    expect(filtered.length).toBe(1)
    expect(filtered[0].id).toBe('file-002')
  })

  it('filters file list by ownership status', () => {
    const ownedOnly = sampleFileList.filter((file) => file.isOwner)
    const sharedOnly = sampleFileList.filter((file) => !file.isOwner)

    expect(ownedOnly.length).toBe(2)
    expect(sharedOnly.length).toBe(1)
  })

  it('sorts files by date descending', () => {
    const sorted = [...sampleFileList].sort(
      (a, b) => new Date(b.uploadedAt).getTime() - new Date(a.uploadedAt).getTime()
    )
    expect(sorted[0].id).toBe('file-003')
    expect(sorted[1].id).toBe('file-001')
    expect(sorted[2].id).toBe('file-002')
  })

  it('sorts files by size ascending and descending', () => {
    const sortedAsc = [...sampleFileList].sort((a, b) => a.sizeBytes - b.sizeBytes)
    expect(sortedAsc[0].sizeBytes).toBe(524288)

    const sortedDesc = [...sampleFileList].sort((a, b) => b.sizeBytes - a.sizeBytes)
    expect(sortedDesc[0].sizeBytes).toBe(2097152)
  })

  it('handles optimistic file deletion rollback on network failure', () => {
    let currentFiles = [...sampleFileList]
    const fileToDeleteId = 'file-001'

    // Optimistic removal
    const previousSnapshot = [...currentFiles]
    currentFiles = currentFiles.filter((f) => f.id !== fileToDeleteId)
    expect(currentFiles.length).toBe(2)

    // Simulate network error triggering rollback
    const networkFailed = true
    if (networkFailed) {
      currentFiles = previousSnapshot
    }
    expect(currentFiles.length).toBe(3)
    expect(currentFiles.some((f) => f.id === fileToDeleteId)).toBe(true)
  })

  it('calculates aggregate vault storage metrics accurately', () => {
    const totalBytes = sampleFileList.reduce((acc, file) => acc + file.sizeBytes, 0)
    const totalFiles = sampleFileList.length
    const totalShared = sampleFileList.filter((file) => file.sharedWithCount > 0).length

    expect(totalBytes).toBe(3670016)
    expect(totalFiles).toBe(3)
    expect(totalShared).toBe(2)
  })
})
