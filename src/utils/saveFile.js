/** Hands a decrypted file to the browser's download manager. */
export function saveFile({ file, objectUrl }) {
  const link = document.createElement('a')
  link.href = objectUrl
  link.download = file.name
  link.click()
  URL.revokeObjectURL(objectUrl)
}
