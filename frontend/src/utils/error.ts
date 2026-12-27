import axios from 'axios'

export function getErrorMessage(
  error: unknown
): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (typeof detail === 'string') {
      return detail
    }

    if (Array.isArray(detail)) {
      return detail
        .map((item) => item.msg || 'Invalid input')
        .join(', ')
    }

    if (
      detail &&
      typeof detail.message === 'string'
    ) {
      return detail.message
    }

    if (!error.response) {
      return 'Unable to connect to the server.'
    }
  }

  if (error instanceof Error) {
    return error.message
  }

  return 'Something went wrong. Please try again.'
}