import { useState } from 'react'
import type { FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  ArrowUp,
  Sparkles,
  Clock3,
  ShieldCheck,
  Wallet,
} from 'lucide-react'

const suggestions = [
  'Something spicy under ₹300',
  'Plan a vegetarian dinner',
  'Food within 30 minutes',
  'Find a Jain-friendly meal',
]

export default function GenieHero() {
  const [prompt, setPrompt] = useState('')
  const navigate = useNavigate()

  function openGenie(message: string) {
    if (!message.trim()) return

    navigate('/genie', {
      state: { initialPrompt: message.trim() },
    })
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    openGenie(prompt)
  }

  return (
    <section className="relative overflow-hidden rounded-[36px] border border-outline bg-[#F9EBDD] px-6 py-12 sm:px-12 lg:px-16 lg:py-20">

      <div className="pointer-events-none absolute -right-24 -top-24 h-96 w-96 rounded-full bg-orange-300/30 blur-3xl" />

      <div className="relative mx-auto max-w-4xl text-center">

        <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-orange-200 bg-white/70 px-4 py-2 text-xs font-bold text-brand-600">
          <Sparkles size={15} />
          YOUR PERSONAL FOOD GENIE
        </div>

        <h1 className="text-4xl font-extrabold leading-[1.08] tracking-[-0.055em] sm:text-6xl lg:text-7xl">
          Good food.
          <br />
          <span className="text-brand-500">
            Smarter choices.
          </span>
        </h1>

        <p className="mx-auto mt-6 max-w-xl text-base leading-relaxed text-muted sm:text-lg">
          From spontaneous cravings to thoughtful meal plans.
          Tell Genie what you want, and discover food that
          fits your preferences, budget and schedule.
        </p>

        <form
          onSubmit={handleSubmit}
          className="mx-auto mt-9 flex max-w-2xl items-center gap-3 rounded-[24px] border border-outline bg-white p-3 shadow-xl shadow-orange-950/5"
        >
          <Sparkles
            size={23}
            className="ml-2 shrink-0 text-brand-500"
          />

          <input
            value={prompt}
            onChange={e => setPrompt(e.target.value)}
            placeholder="What are you craving today?"
            aria-label="Ask Genie about food"
            className="min-w-0 flex-1 bg-transparent px-1 py-3 text-sm outline-none placeholder:text-stone-400 sm:text-base"
          />

          <button
            type="submit"
            disabled={!prompt.trim()}
            aria-label="Ask Genie"
            className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-brand-500 text-white transition-colors hover:bg-brand-600"
          >
            <ArrowUp size={22} />
          </button>
        </form>

        <div className="mt-5 flex flex-wrap justify-center gap-2">
          {suggestions.map(suggestion => (
            <button
              key={suggestion}
              onClick={() => openGenie(suggestion)}
              className="rounded-full border border-orange-200 bg-white/60 px-4 py-2.5 text-xs font-medium transition-colors hover:border-brand-500 hover:text-brand-600"
            >
              {suggestion}
            </button>
          ))}
        </div>

        <div className="mt-10 flex flex-wrap justify-center gap-6 text-xs font-medium text-muted">
          <span className="flex items-center gap-2">
            <ShieldCheck size={17} className="text-guardian" />
            Preference-aware
          </span>

          <span className="flex items-center gap-2">
            <Wallet size={17} className="text-brand-500" />
            Budget-conscious
          </span>

          <span className="flex items-center gap-2">
            <Clock3 size={17} className="text-brand-500" />
            Delivery-aware
          </span>
        </div>
      </div>
    </section>
  )
}
