import { api } from '@/services/api'

export interface GenieEvent {
  event: string
  data: Record<string, unknown>
}

export async function streamGenie(
  message: string,
  conversationId: string | undefined,
  onEvent: (event: GenieEvent) => void,
  signal: AbortSignal
) {
  const token = sessionStorage.getItem('twiggy_token')

  if (!token) {
    throw new Error('Please sign in again.')
  }

  const base = (api.defaults.baseURL || '/api').replace(/\/$/, '')

  const response = await fetch(`${base}/genie/stream`, {
    method: 'POST',

    headers: {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
      Authorization: `Bearer ${token}`,
    },

    body: JSON.stringify({
      message,
      conversation_id: conversationId,
    }),

    signal,
  })

  if (response.status === 401) {
    sessionStorage.removeItem('twiggy_token')
    window.dispatchEvent(new Event('twiggy:unauthorized'))
    throw new Error('Your session expired.')
  }

  if (!response.ok || !response.body) {
    throw new Error(`Genie request failed (${response.status}).`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()

  let buffer = ''
  let finished = false

  function processEvent(raw: string) {
    let event = 'message'
    const data: string[] = []

    for (const line of raw.split(/\r?\n/)) {
      if (line.startsWith('event:')) {
        event = line.slice(6).trim()
      }

      if (line.startsWith('data:')) {
        data.push(line.slice(5).trimStart())
      }
    }

    if (!data.length) return

    const payload = JSON.parse(data.join('\n'))

    if (event === 'final') finished = true

    onEvent({ event, data: payload })
  }

  try {
    while (true) {
      const chunk = await reader.read()

      if (chunk.done) break

      buffer += decoder.decode(chunk.value, { stream: true })

      const events = buffer.split(/\r?\n\r?\n/)
      buffer = events.pop() || ''

      for (const event of events) {
        processEvent(event)
      }
    }

    buffer += decoder.decode()

    if (buffer.trim()) processEvent(buffer)

    if (!finished) {
      throw new Error('Genie stream ended before a final response.')
    }
  } finally {
    reader.releaseLock()
  }
}
