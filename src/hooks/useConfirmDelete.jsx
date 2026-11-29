import { useModal } from './useModal'
import { ConfirmDialog } from '../components/common/ConfirmDialog'

/** Asks before a file is deleted. Deletion removes it for every recipient. */
export function useConfirmDelete() {
  const { openModal } = useModal()

  return (filename, onConfirm) =>
    openModal({
      title: 'Delete file?',
      content: (
        <ConfirmDialog
          message={`"${filename}" will be deleted for you and everyone it is shared with. This cannot be undone.`}
          confirmLabel="Delete"
          onConfirm={onConfirm}
        />
      ),
    })
}
