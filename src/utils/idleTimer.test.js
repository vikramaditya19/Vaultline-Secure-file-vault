import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { startIdleTimer } from './idleTimer'

const MINUTE = 60_000

describe('idle lock', () => {
  beforeEach(() => vi.useFakeTimers())
  afterEach(() => vi.useRealTimers())

  const start = () => {
    const onIdle = vi.fn()
    const target = new EventTarget()
    const stop = startIdleTimer({ onIdle, target, timeoutMs: 15 * MINUTE })
    return { onIdle, target, stop }
  }

  it('locks once after the limit passes without input', () => {
    const { onIdle } = start()
    vi.advanceTimersByTime(14 * MINUTE)
    expect(onIdle).not.toHaveBeenCalled()
    vi.advanceTimersByTime(10 * MINUTE)
    expect(onIdle).toHaveBeenCalledOnce()
  })

  it('starts the count again on input', () => {
    const { onIdle, target } = start()
    vi.advanceTimersByTime(10 * MINUTE)
    target.dispatchEvent(new Event('keydown'))
    vi.advanceTimersByTime(10 * MINUTE)
    expect(onIdle).not.toHaveBeenCalled()
  })

  it('locks on the first input after the machine slept past the limit', () => {
    const { onIdle, target } = start()
    vi.setSystemTime(Date.now() + 60 * MINUTE)
    target.dispatchEvent(new Event('pointerdown'))
    expect(onIdle).toHaveBeenCalledOnce()
  })

  it('does nothing after being stopped', () => {
    const { onIdle, stop } = start()
    stop()
    vi.advanceTimersByTime(60 * MINUTE)
    expect(onIdle).not.toHaveBeenCalled()
  })
})
