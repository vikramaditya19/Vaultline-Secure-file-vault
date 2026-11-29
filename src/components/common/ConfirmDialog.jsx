import { useModal } from '../../hooks/useModal'
import { Button } from './Button'
import './ConfirmDialog.css'

export function ConfirmDialog({ message, confirmLabel, onConfirm }) {
  const { closeModal } = useModal()

  function handleConfirm() {
    closeModal()
    onConfirm()
  }

  return (
    <div className="confirm-dialog">
      <p className="confirm-dialog__message">{message}</p>
      <div className="confirm-dialog__actions">
        <Button variant="secondary" size="sm" onClick={closeModal}>
          Cancel
        </Button>
        <Button variant="danger" size="sm" onClick={handleConfirm}>
          {confirmLabel}
        </Button>
      </div>
    </div>
  )
}
