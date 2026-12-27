import { useEffect, useRef, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Link, useLocation } from 'react-router-dom'
import { Sparkles, Send, Wrench, CheckCircle2, LoaderCircle } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

import CartSummary from '@/features/cart/components/CartSummary'
import { useCart } from '@/features/cart/hooks/useCart'
import { streamGenie } from '@/features/genie/services/genieService'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

interface Trace {
  tool: string
  status: 'running' | 'success' | 'failed'
  latency?: number
}

export default function GeniePage() {
  const location = useLocation()
  const client = useQueryClient()
  const cart = useCart()

  const [draft, setDraft] = useState(
    () => new URLSearchParams(location.search).get('prompt') || ''
  )

  const [messages, setMessages] = useState<Message[]>([])
  const [trace, setTrace] = useState<Trace[]>([])
  const [status, setStatus] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [awaitingConfirmation, setAwaitingConfirmation] = useState(false)

  const conversation = useRef<string | undefined>(undefined)
  const controller = useRef<AbortController | null>(null)
  const bottom = useRef<HTMLDivElement>(null)

  useEffect(() => {
    return () => controller.current?.abort()
  }, [])

  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, trace, busy])

  async function send(text: string) {
    const message = text.trim()

    if (!message || controller.current) return

    const abort = new AbortController()
    controller.current = abort

    setBusy(true)
    setError('')
    setDraft('')
    setTrace([])
    setStatus('Understanding your request...')
    setAwaitingConfirmation(false)

    setMessages(previous => [
      ...previous,
      { role: 'user', content: message },
    ])

    try {
      await streamGenie(
        message,
        conversation.current,
        ({ event, data }) => {
          if (event === 'conversation') {
            conversation.current = String(data.conversation_id)
          }

          if (event === 'status') {
            setStatus(String(data.message ?? 'Working...'))
          }

          if (event === 'tool_start') {
            setTrace(previous => [
              ...previous,
              {
                tool: String(data.tool),
                status: 'running',
              },
            ])
          }

          if (event === 'tool_end') {
            setTrace(previous => {
              const next = [...previous]

              for (let i = next.length - 1; i >= 0; i--) {
                if (
                  next[i].tool === String(data.tool) &&
                  next[i].status === 'running'
                ) {
                  next[i] = {
                    tool: next[i].tool,
                    status: data.success ? 'success' : 'failed',
                    latency: Number(data.latency_ms ?? 0),
                  }
                  break
                }
              }

              return next
            })

            void client.invalidateQueries({ queryKey: ['cart'] })
          }

          if (event === 'final') {
            if (data.conversation_id) {
              conversation.current = String(data.conversation_id)
            }

            setMessages(previous => [
              ...previous,
              {
                role: 'assistant',
                content: String(data.reply ?? ''),
              },
            ])

            setAwaitingConfirmation(
              Boolean(data.awaiting_confirmation)
            )

            void client.invalidateQueries({ queryKey: ['cart'] })
            void client.invalidateQueries({ queryKey: ['orders'] })
          }

          if (event === 'error') {
            throw new Error(String(data.message ?? 'Genie encountered an error.'))
          }
        },
        abort.signal
      )
    } catch (failure) {
      if (!abort.signal.aborted) {
        setError(
          failure instanceof Error
            ? failure.message
            : 'Something went wrong.'
        )
      }
    } finally {
      controller.current = null
      setBusy(false)
      setStatus('')

      void client.invalidateQueries({ queryKey: ['cart'] })
    }
  }

  const suggestions = [
    'Find spicy vegetarian food under ₹300 within 30 minutes.',
    'Plan a dinner under ₹500.',
    'Show my cart.',
  ]

  return (
    <div className="mx-auto max-w-7xl px-4 py-8">

      <div className="mb-6">
        <h1 className="flex items-center gap-3 text-4xl font-extrabold">
          <Sparkles className="text-brand-500" />
          Ask Genie
        </h1>

        <p className="mt-2 text-muted">
          Your personal food ordering assistant.
        </p>
      </div>

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">

        <section className="flex min-h-[65vh] flex-col rounded-2xl border border-outline bg-white">

          <div className="min-h-[350px] flex-1 space-y-5 overflow-y-auto p-5">

            {messages.length === 0 && (
              <div className="space-y-5 py-10 text-center">

                <Sparkles size={42} className="mx-auto text-brand-500" />

                <h2 className="text-2xl font-extrabold">
                  What are you craving?
                </h2>

                <div className="flex flex-wrap justify-center gap-2">
                  {suggestions.map(suggestion => (
                    <button
                      key={suggestion}
                      onClick={() => void send(suggestion)}
                      disabled={busy}
                      className="rounded-xl border border-outline px-4 py-3 text-sm hover:bg-brand-50"
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>

              </div>
            )}

            {messages.map((message, index) => (
              <div
                key={index}
                className={`rounded-2xl p-4 text-sm leading-relaxed ${
                  message.role === 'user'
                    ? 'ml-auto max-w-[85%] bg-brand-500 text-white'
                    : 'mr-auto max-w-[95%] bg-gray-50'
                }`}
              >
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {message.content}
                </ReactMarkdown>
              </div>
            ))}

            {!!trace.length && (
              <div className="space-y-2 rounded-xl border border-outline p-4">

                <h3 className="flex items-center gap-2 text-xs font-bold uppercase">
                  <Wrench size={14} />
                  MCP tool activity
                </h3>

                {trace.map((entry, index) => (
                  <div key={index} className="flex items-center justify-between gap-3 text-xs">

                    <code>{entry.tool}</code>

                    <span className="flex items-center gap-2 text-muted">
                      {entry.status === 'running'
                        ? <LoaderCircle size={14} className="animate-spin" />
                        : entry.status === 'success'
                          ? <CheckCircle2 size={14} className="text-green-600" />
                          : 'Failed'}

                      {entry.latency !== undefined
                        ? `${entry.latency.toFixed(0)} ms`
                        : 'Running'}
                    </span>
                  </div>
                ))}

              </div>
            )}

            {busy && (
              <p className="flex items-center gap-2 text-sm text-muted">
                <LoaderCircle className="animate-spin" size={17} />
                {status || 'Genie is working...'}
              </p>
            )}

            {error && (
              <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">
                {error}
              </p>
            )}

            {awaitingConfirmation && !busy && (
              <div className="flex gap-3">

                <button
                  onClick={() => void send('yes')}
                  className="rounded-lg bg-brand-500 px-4 py-2 text-sm font-bold text-white"
                >
                  Yes, confirm
                </button>

                <button
                  onClick={() => void send('no')}
                  className="rounded-lg border border-outline px-4 py-2 text-sm"
                >
                  No
                </button>

              </div>
            )}

            <div ref={bottom} />

          </div>

          <form
            className="flex items-end gap-3 border-t border-outline p-4"
            onSubmit={event => {
              event.preventDefault()
              void send(draft)
            }}
          >

            <textarea
              value={draft}
              onChange={event => setDraft(event.target.value)}
              placeholder="Describe your meal, budget or preferences..."
              rows={2}
              className="min-w-0 flex-1 resize-none rounded-xl border border-outline p-3 text-sm outline-none focus:border-brand-500"
            />

            <button
              type="submit"
              disabled={busy || !draft.trim()}
              aria-label="Send message"
              className="rounded-xl bg-brand-500 p-3 text-white disabled:opacity-50"
            >
              <Send size={20} />
            </button>

          </form>
        </section>

        <aside className="space-y-4 lg:sticky lg:top-28">
          <CartSummary cart={cart.data} />

          <Link
            to="/cart"
            className="block rounded-xl bg-brand-500 px-4 py-3 text-center font-bold text-white"
          >
            Review checkout
          </Link>
        </aside>

      </div>
    </div>
  )
}
