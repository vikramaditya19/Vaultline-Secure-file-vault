// The words that walk a first-time visitor through the demo.

const busy = (title, text) => ({ done: false, title, text, action: { id: 'wait', label: 'Please wait…', busy: true } })
const step = (title, text, action = null) => ({ done: false, title, text, action })
const done = (title, text, action = null) => ({ done: true, title, text, action })

const GUIDES = {
  keys({ deriving, password, keysAreCurrent }) {
    if (deriving) return busy('Making your keys…', 'This is slow on purpose, so passwords are hard to guess.')
    if (!password) return step('Type a password first', 'Any password will do. It stays on this computer.')
    if (!keysAreCurrent) {
      return step('You changed something', 'Make new keys and watch them change.', { id: 'derive', label: 'Make new keys' })
    }
    return done('Your two keys are ready', 'Try typing a different password below, or go to the next step.')
  },

  encrypt({ encrypting, encrypted }) {
    if (encrypting) return busy('Locking your file…', 'Your browser is scrambling it.')
    if (!encrypted) {
      return step('Lock the file', 'A sample file is already picked. You can choose another one below.', {
        id: 'encrypt',
        label: 'Lock this file',
      })
    }
    return done('Locked!', 'Compare “Before” and “After” below. Without your key it is just noise.')
  },

  journey({ encrypted }) {
    if (!encrypted) return busy('Getting a locked file ready…', 'One moment.')
    return done('Follow your file from step 1 to 5', 'The file is only readable at step 1, inside your browser.')
  },

  share({ sharing, shared, recipientName }) {
    if (sharing) return busy('Sharing…', `Locking a copy of the key for ${recipientName}.`)
    if (!shared) {
      return step('Pick a teammate, then share', 'Only a tiny locked key is sent. The file is not sent again.', {
        id: 'share',
        label: `Share with ${recipientName}`,
      })
    }
    return done(`${recipientName} can now open the file`, 'The file never moved. Pick someone else, or go to the next step.')
  },

  decrypt({ opening, decryptState, tamperMode, tamperBlocked }) {
    if (opening) return busy('Opening the file…', 'Checking that nothing was changed.')
    if (decryptState === 'success') {
      if (tamperBlocked) return done('Undamaged, it opens again', 'You have seen both: untouched opens, changed is refused.')
      return step('It opened. Now try to cheat', 'Change one tiny piece of the file, like a hacker would.', {
        id: 'openDamaged',
        label: 'Damage it and try again',
      })
    }
    if (decryptState === 'corrupted') {
      return done('Blocked, exactly as it should be', 'A changed file is never opened.', {
        id: 'openClean',
        label: 'Undo the damage',
        secondary: true,
      })
    }
    if (tamperMode) {
      return step('Damage is switched on', 'One byte will be changed before opening. See what happens.', {
        id: 'openDamaged',
        label: 'Open the damaged file',
      })
    }
    return step('First, open the file normally', 'You have the key, so this should work.', {
      id: 'openClean',
      label: 'Open the file',
    })
  },

  audit() {
    return done('You finished the tour', 'Use the three tabs to see who can read what.')
  },
}

export function guideFor(chapterId, state) {
  if (state.problem) {
    const retry = GUIDES[chapterId]({ ...state, problem: '' })
    return { ...retry, done: false, title: 'That did not work', text: state.problem }
  }
  return GUIDES[chapterId](state)
}

// The start of a file as text, or null when the bytes are not something a person can read.
export function readablePreview(bytes, length = 400) {
  const text = new TextDecoder().decode(bytes.slice(0, length))
  const unreadable = [...text].filter((char) => {
    const code = char.codePointAt(0)
    return code === 0xfffd || (code < 32 && code !== 9 && code !== 10 && code !== 13)
  })
  // A cut-off character at the end of the slice is fine.
  return text && unreadable.length <= 1 ? text : null
}
