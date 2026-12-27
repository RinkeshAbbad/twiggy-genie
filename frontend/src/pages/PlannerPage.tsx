import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Sparkles, Wallet, Clock3 } from 'lucide-react'

import { useAuthStore } from '@/stores/authStore'

export default function PlannerPage() {
  const user = useAuthStore(s => s.user)
  const navigate = useNavigate()

  const [budget, setBudget] = useState(user?.budget ?? 500)
  const [eta, setEta] = useState(40)
  const [meal, setMeal] = useState('dinner')
  const [requirements, setRequirements] = useState('')

  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-8">

      <div>
        <h1 className="text-4xl font-extrabold">
          Meal Planner
        </h1>

        <p className="mt-2 text-muted">
          Build a meal around your budget and preferences.
        </p>
      </div>

      <form
        className="space-y-6 rounded-2xl border border-outline bg-white p-6"
        onSubmit={event => {
          event.preventDefault()

          const prompt =
            `Plan a ${meal} meal under ₹${budget} within ${eta} minutes. ` +
            `Respect my saved preferences. ${requirements}. ` +
            'Show the meal plan without placing an order.'

          navigate(`/genie?prompt=${encodeURIComponent(prompt)}`)
        }}
      >

        <label className="block space-y-2 font-semibold">
          Meal

          <select
            value={meal}
            onChange={event => setMeal(event.target.value)}
            className="w-full rounded-xl border border-outline p-3"
          >
            <option>breakfast</option>
            <option>lunch</option>
            <option>dinner</option>
            <option>snacks</option>
          </select>
        </label>

        <label className="block space-y-3">
          <span className="flex items-center justify-between font-bold">
            <span className="flex items-center gap-2">
              <Wallet size={18} />
              Total budget
            </span>

            ₹{budget}
          </span>

          <input
            type="number"
            required
            min={50}
            max={1000000}
            value={budget}
            onChange={event => setBudget(Number(event.target.value))}
            className="w-full rounded-xl border border-outline p-3"
          />
        </label>

        <label className="block space-y-3">
          <span className="flex items-center justify-between font-bold">
            <span className="flex items-center gap-2">
              <Clock3 size={18} />
              Delivery time
            </span>

            {eta} minutes
          </span>

          <input
            type="range"
            min={15}
            max={90}
            step={5}
            value={eta}
            onChange={event => setEta(Number(event.target.value))}
            className="w-full accent-orange-500"
          />
        </label>

        <label className="block space-y-2 font-semibold">
          Additional requirements

          <textarea
            value={requirements}
            onChange={event => setRequirements(event.target.value)}
            placeholder="Less spicy, no cashews, South Indian..."
            className="w-full rounded-xl border border-outline p-3"
          />
        </label>

        <button
          className="flex w-full justify-center gap-2 rounded-xl bg-brand-500 p-4 font-bold text-white"
        >
          <Sparkles size={20} />
          Plan with Genie
        </button>

      </form>
    </div>
  )
}
