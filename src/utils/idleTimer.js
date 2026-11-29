const ACTIVITY_EVENTS = ['pointerdown', 'pointermove', 'keydown', 'wheel', 'touchstart']

/**
 * Calls onIdle once after timeoutMs without user input. Elapsed time is read
 * from the clock, so a laptop that slept past the limit locks when it wakes.
 * Returns a function that stops the timer.
 */
export function startIdleTimer({ onIdle, timeoutMs, target = window, checkEveryMs = 15_000 }) {
  let lastActivity = Date.now()
  let stopped = false

  function stop() {
    stopped = true
    clearInterval(interval)
    ACTIVITY_EVENTS.forEach((name) => target.removeEventListener(name, onActivity, true))
  }

  function check() {
    if (stopped || Date.now() - lastActivity < timeoutMs) return
    stop()
    onIdle()
  }

  function onActivity() {
    // Check first: input arriving after a long sleep must not rescue the session.
    check()
    lastActivity = Date.now()
  }

  const interval = setInterval(check, checkEveryMs)
  ACTIVITY_EVENTS.forEach((name) => target.addEventListener(name, onActivity, true))
  return stop
}
