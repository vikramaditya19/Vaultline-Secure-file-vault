import { useState } from 'react'
import { Input } from '../common/Input'
import { Button } from '../common/Button'
import { useAuth } from '../../hooks/useAuth'
import { useToast } from '../../hooks/useToast'
import { validatePassword, passwordsMatch } from '../../utils/validators'
import './ChangePasswordForm.css'

const EMPTY = { current: '', next: '', confirm: '' }

export function ChangePasswordForm() {
  const { changePassword } = useAuth()
  const toast = useToast()
  const [values, setValues] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState(null)
  const [isSaving, setIsSaving] = useState(false)

  const field = (name) => ({
    value: values[name],
    error: errors[name],
    onChange: (e) => setValues((current) => ({ ...current, [name]: e.target.value })),
  })

  async function handleSubmit(e) {
    e.preventDefault()
    setFormError(null)

    const nextErrors = {}
    if (!values.current) nextErrors.current = 'Enter your current password.'
    const issue = validatePassword(values.next)
    if (issue) nextErrors.next = issue
    else if (values.next === values.current) nextErrors.next = 'Choose a password you are not already using.'
    if (!passwordsMatch(values.next, values.confirm)) nextErrors.confirm = 'Passwords do not match.'
    setErrors(nextErrors)
    if (Object.keys(nextErrors).length > 0) return

    setIsSaving(true)
    try {
      await changePassword(values.current, values.next)
      setValues(EMPTY)
      toast.success('Password changed. Other sessions have been signed out.')
    } catch (err) {
      setFormError(err.message || 'Could not change the password.')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <form className="change-password" onSubmit={handleSubmit}>
      <Input label="Current password" type="password" autoComplete="current-password" {...field('current')} />
      <Input label="New password" type="password" autoComplete="new-password" {...field('next')} />
      <Input label="Confirm new password" type="password" autoComplete="new-password" {...field('confirm')} />
      {formError && <p className="change-password__error">{formError}</p>}
      <Button type="submit" isLoading={isSaving} size="sm">
        Change password
      </Button>
    </form>
  )
}
