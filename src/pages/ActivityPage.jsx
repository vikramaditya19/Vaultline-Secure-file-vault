import { useCallback, useEffect, useState } from 'react'
import { useAuth } from '../hooks/useAuth'
import { useFiles } from '../hooks/useFiles'
import { activityService } from '../services'
import { describeEvent } from '../utils/activity'
import { formatDate, formatRelativeTime } from '../utils/formatters'
import { LoadingState } from '../components/common/LoadingState'
import { EmptyState, ErrorState } from '../components/common/StatePanel'
import './ActivityPage.css'

export function ActivityPage() {
  const { user } = useAuth()
  const { files } = useFiles()
  const [events, setEvents] = useState(null)
  const [error, setError] = useState(null)

  const load = useCallback(async () => {
    setError(null)
    try {
      setEvents(await activityService.list())
    } catch (err) {
      setError(err.message || 'Could not load activity.')
    }
  }, [])

  useEffect(() => {
    load()
  }, [load])

  if (error) return <ErrorState description={error} onRetry={load} />
  if (!events) return <LoadingState label="Loading activity…" />
  if (events.length === 0) {
    return <EmptyState title="No activity yet" description="Sign-ins, uploads and sharing will be listed here." />
  }

  // Filenames are decrypted here; the server's log only holds IDs.
  const names = new Map(files.map((file) => [file.id, file.metadata?.filename]))

  return (
    <div className="activity-page">
      <ol className="activity-list">
        {events.map((event) => (
          <li
            key={event.id}
            className={`activity-row ${event.action === 'account.sign_in_failed' ? 'activity-row--warning' : ''}`}
          >
            <span>{describeEvent(event, user.email, names.get(event.fileId))}</span>
            <time dateTime={event.createdAt} title={formatDate(event.createdAt)}>
              {formatRelativeTime(event.createdAt)}
            </time>
          </li>
        ))}
      </ol>
      <p className="activity-note">The 50 most recent events. The server keeps this log and could alter it.</p>
    </div>
  )
}
