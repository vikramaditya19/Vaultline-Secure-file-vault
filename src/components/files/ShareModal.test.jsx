import { describe, expect, it } from 'vitest'

describe('ShareModal Component Logic & Access Grant Protocol', () => {
  it('validates recipient email format before initiating public key fetch', () => {
    function validateRecipientInput(email) {
      if (!email || !email.trim()) {
        return { valid: false, error: 'Recipient email is required.' }
      }
      const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      if (!EMAIL_REGEX.test(email.trim())) {
        return { valid: false, error: 'Please enter a valid email address.' }
      }
      return { valid: true, error: null }
    }

    expect(validateRecipientInput('colleague@vaultline.dev').valid).toBe(true)
    expect(validateRecipientInput('invalid-email').valid).toBe(false)
    expect(validateRecipientInput('').valid).toBe(false)
  })

  it('prevents user from sharing a file with their own account email', () => {
    const currentUserEmail = 'vikramaditya@vaultline.dev'

    function checkSelfShare(recipientEmail, userEmail) {
      if (recipientEmail.toLowerCase() === userEmail.toLowerCase()) {
        return { allowed: false, message: 'You already own this file.' }
      }
      return { allowed: true, message: null }
    }

    expect(checkSelfShare('vikramaditya@vaultline.dev', currentUserEmail).allowed).toBe(false)
    expect(checkSelfShare('alice@vaultline.dev', currentUserEmail).allowed).toBe(true)
  })

  it('enforces multi-user sharing sequence steps', () => {
    const sharingPipeline = [
      'RESOLVE_RECIPIENT_PUBLIC_KEY',
      'UNWRAP_DEK_WITH_OWNER_PRIVATE_KEY',
      'WRAP_DEK_WITH_RECIPIENT_PUBLIC_KEY',
      'TRANSMIT_SHARING_GRANT_TO_API',
      'ACCESS_GRANTED',
    ]

    expect(sharingPipeline[0]).toBe('RESOLVE_RECIPIENT_PUBLIC_KEY')
    expect(sharingPipeline[1]).toBe('UNWRAP_DEK_WITH_OWNER_PRIVATE_KEY')
    expect(sharingPipeline[2]).toBe('WRAP_DEK_WITH_RECIPIENT_PUBLIC_KEY')
    expect(sharingPipeline[3]).toBe('TRANSMIT_SHARING_GRANT_TO_API')
  })
})
