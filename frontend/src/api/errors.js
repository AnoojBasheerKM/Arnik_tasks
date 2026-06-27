export function formatApiError(err) {
  const data = err.response?.data
  if (!data) return 'Something went wrong'

  if (typeof data === 'string') return data
  if (data.detail) return data.detail

  return Object.entries(data)
    .map(([field, messages]) => {
      const text = Array.isArray(messages) ? messages[0] : messages
      return `${field}: ${text}`
    })
    .join(' | ')
}
