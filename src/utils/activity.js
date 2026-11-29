/** Turns an activity record into a sentence. Filenames are resolved by the caller. */

const SENTENCES = {
  'account.created': ({ actor }) => `${actor} created this account`,
  'account.signed_in': ({ actor }) => `${actor} signed in`,
  'account.sign_in_failed': () => 'Someone failed to sign in to this account',
  'account.password_changed': ({ actor }) => `${actor} changed the password`,
  'file.uploaded': ({ actor, file }) => `${actor} uploaded ${file}`,
  'file.downloaded': ({ actor, file }) => `${actor} downloaded ${file}`,
  'file.deleted': ({ actor, file }) => `${actor} deleted ${file}`,
  'file.shared': ({ actor, file, target }) => `${actor} shared ${file} with ${target}`,
  'file.revoked': ({ actor, file, target }) => `${actor} revoked ${target}'s access to ${file}`,
  'file.key_rotated': ({ actor, file }) => `${actor} re-encrypted ${file} with a new key`,
}

export function describeEvent(event, currentEmail, filename) {
  const person = (email) => (email === currentEmail ? 'you' : email)
  const sentence = SENTENCES[event.action]
  if (!sentence) return event.action

  const text = sentence({
    actor: person(event.actorEmail),
    target: person(event.targetEmail),
    file: filename ?? (event.fileId ? `a file you can no longer open (${event.fileId.slice(0, 8)})` : 'a file'),
  }).replace("you's", 'your')
  // Only our own wording is capitalised; email addresses stay as written.
  return text.replace(/^you/, 'You')
}
