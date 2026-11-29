import { describe, expect, it } from 'vitest'
import { guideFor, readablePreview } from './demoGuide'

describe('guideFor', () => {
  it('asks for one clear action, then reports it done', () => {
    const before = guideFor('encrypt', { encrypting: false, encrypted: false })
    expect(before.done).toBe(false)
    expect(before.action.id).toBe('encrypt')

    const after = guideFor('encrypt', { encrypting: false, encrypted: true })
    expect(after.done).toBe(true)
    expect(after.action).toBeNull()
  })

  it('leads from opening the file to tampering with it', () => {
    const state = { opening: false, tamperMode: false }
    expect(guideFor('decrypt', { ...state, decryptState: 'idle' }).action.id).toBe('openClean')
    expect(guideFor('decrypt', { ...state, decryptState: 'success' }).action.id).toBe('openDamaged')
    expect(guideFor('decrypt', { ...state, decryptState: 'corrupted' }).done).toBe(true)
    expect(guideFor('decrypt', { ...state, decryptState: 'success', tamperBlocked: true }).done).toBe(true)
  })

  it('asks for new keys when the password no longer matches them', () => {
    const state = { deriving: false, password: 'changed', keysAreCurrent: false }
    expect(guideFor('keys', state).action.id).toBe('derive')
  })

  it('explains a failure and keeps the button for another try', () => {
    const guide = guideFor('encrypt', { encrypting: false, encrypted: false, problem: 'File is too large.' })
    expect(guide.text).toBe('File is too large.')
    expect(guide.action.id).toBe('encrypt')
  })
})

describe('readablePreview', () => {
  it('returns text for text files', () => {
    expect(readablePreview(new TextEncoder().encode('lap 1\nlap 2'))).toBe('lap 1\nlap 2')
  })

  it('returns null for binary files', () => {
    expect(readablePreview(new Uint8Array([0x89, 0x50, 0x4e, 0x47, 0, 0, 0, 13]))).toBeNull()
  })
})
