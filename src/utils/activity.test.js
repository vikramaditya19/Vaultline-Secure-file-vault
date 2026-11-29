import { describe, expect, it } from 'vitest'
import { describeEvent } from './activity'

const me = 'me@example.com'
const friend = 'friend@example.com'

describe('activity sentences', () => {
  it('speaks to the signed-in user directly', () => {
    const shared = { action: 'file.shared', actorEmail: me, targetEmail: friend, fileId: 'abc' }
    expect(describeEvent(shared, me, 'notes.txt')).toBe(`You shared notes.txt with ${friend}`)

    const revoked = { action: 'file.revoked', actorEmail: friend, targetEmail: me, fileId: 'abc' }
    expect(describeEvent(revoked, me, 'plan.pdf')).toBe(`${friend.replace('f', 'F')} revoked your access to plan.pdf`)
  })

  it('falls back to a short ID when the name cannot be decrypted', () => {
    const deleted = { action: 'file.deleted', actorEmail: me, fileId: '1234567890abcdef' }
    expect(describeEvent(deleted, me, undefined)).toBe('You deleted a file you can no longer open (12345678)')
  })

  it('shows unknown actions as they are', () => {
    expect(describeEvent({ action: 'file.moved', actorEmail: me }, me)).toBe('file.moved')
  })
})
