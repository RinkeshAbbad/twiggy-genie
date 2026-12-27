import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { ShieldCheck, Save } from 'lucide-react'
import { toast } from 'sonner'

import { api, getErrorMessage } from '@/services/api'
import { useAuthStore } from '@/stores/authStore'

type Diet = 'veg' | 'jain' | 'eggetarian' | 'nonveg'

interface Profile {
  id: string
  name: string
  city: string
  diet: Diet
  allergens: string[]
  budget: number
  address: string
  lat: number | null
  lng: number | null
}

const cities = [
  'Pune', 'Mumbai', 'Delhi',
  'Bengaluru', 'Hyderabad', 'Chennai',
]

const diets: { value: Diet; label: string }[] = [
  { value: 'veg', label: 'Vegetarian' },
  { value: 'jain', label: 'Jain' },
  { value: 'eggetarian', label: 'Eggetarian' },
  { value: 'nonveg', label: 'Non-vegetarian' },
]

function ProfileForm({ profile }: { profile: Profile }) {
  const [form, setForm] = useState(profile)
  const client = useQueryClient()
  const refreshProfile = useAuthStore(s => s.refreshProfile)

  const allergens = Array.from(new Set([
    'peanut', 'tree_nut', 'dairy', 'egg',
    'gluten', 'soy', 'shellfish',
    ...profile.allergens,
  ]))

  const update = useMutation({
    mutationFn: async () => {
      const locationChanged =
        form.city !== profile.city ||
        form.address !== profile.address

      await api.put('/auth/me', {
        city: form.city,
        address: form.address,
        diet: form.diet,
        allergens: form.allergens,
        budget: form.budget,
        lat: locationChanged ? null : profile.lat,
        lng: locationChanged ? null : profile.lng,
      })
    },

    onSuccess: async () => {
      await refreshProfile()
      await client.invalidateQueries()
      toast.success('Preferences saved')
    },

    onError: error => toast.error(getErrorMessage(error)),
  })

  const inputClass =
    'w-full rounded-xl border border-outline bg-white p-3 outline-none focus:border-brand-500'

  return (
    <form
      className="space-y-6 rounded-2xl border border-outline bg-white p-6"
      onSubmit={event => {
        event.preventDefault()
        update.mutate()
      }}
    >

      <div className="grid gap-5 sm:grid-cols-2">
        <label className="space-y-2 text-sm font-semibold">
          City
          <select
            value={form.city}
            className={inputClass}
            onChange={event =>
              setForm({ ...form, city: event.target.value })
            }
          >
            {cities.map(city => (
              <option key={city}>{city}</option>
            ))}
          </select>
        </label>

        <label className="space-y-2 text-sm font-semibold">
          Default budget (₹)
          <input
            required
            type="number"
            min={1}
            max={1000000}
            value={form.budget}
            className={inputClass}
            onChange={event =>
              setForm({ ...form, budget: Number(event.target.value) })
            }
          />
        </label>
      </div>

      <label className="block space-y-2 text-sm font-semibold">
        Delivery address

        <textarea
          required
          value={form.address}
          maxLength={500}
          className={inputClass}
          onChange={event =>
            setForm({ ...form, address: event.target.value })
          }
        />
      </label>

      <fieldset>
        <legend className="mb-3 font-bold">Dietary preference</legend>

        <div className="grid grid-cols-2 gap-3">
          {diets.map(diet => (
            <button
              type="button"
              key={diet.value}
              onClick={() => setForm({ ...form, diet: diet.value })}
              className={`rounded-xl border p-4 text-sm font-bold ${
                form.diet === diet.value
                  ? 'border-green-600 bg-green-50 text-green-800'
                  : 'border-outline'
              }`}
            >
              {diet.label}
            </button>
          ))}
        </div>
      </fieldset>

      <fieldset>
        <legend className="mb-3 font-bold">Allergen restrictions</legend>

        <div className="flex flex-wrap gap-3">
          {allergens.map(allergen => {
            const selected = form.allergens.includes(allergen)

            return (
              <button
                type="button"
                key={allergen}
                aria-pressed={selected}
                onClick={() =>
                  setForm(previous => ({
                    ...previous,
                    allergens: selected
                      ? previous.allergens.filter(a => a !== allergen)
                      : [...previous.allergens, allergen],
                  }))
                }
                className={`rounded-full border px-4 py-2 text-sm font-semibold ${
                  selected
                    ? 'border-red-300 bg-red-50 text-red-700'
                    : 'border-outline text-muted'
                }`}
              >
                {allergen.replaceAll('_', ' ')}
              </button>
            )
          })}
        </div>
      </fieldset>

      <div className="flex gap-3 rounded-xl bg-green-50 p-4 text-sm text-green-800">
        <ShieldCheck size={22} />
        Your recorded dietary and allergen restrictions are enforced by Genie Guardian during ordering.
      </div>

      <button
        disabled={update.isPending}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-brand-500 p-4 font-bold text-white disabled:opacity-50"
      >
        <Save size={18} />
        {update.isPending ? 'Saving...' : 'Save preferences'}
      </button>

    </form>
  )
}

export default function PreferencesPage() {
  const user = useAuthStore(s => s.user)

  const profile = useQuery({
    queryKey: ['profile', user?.id],
    queryFn: async () => {
      const { data } = await api.get<Profile>('/auth/me')
      return data
    },
    enabled: Boolean(user),
  })

  return (
    <div className="mx-auto max-w-3xl space-y-6 px-4 py-8">
      <div>
        <h1 className="text-4xl font-extrabold">
          Your preferences
        </h1>

        <p className="mt-2 text-muted">
          Personalize your food ordering experience.
        </p>
      </div>

      {profile.isLoading && <p>Loading preferences...</p>}

      {profile.isError && (
        <button onClick={() => void profile.refetch()}>
          Retry loading profile
        </button>
      )}

      {profile.data && (
        <ProfileForm
          key={profile.data.id}
          profile={profile.data}
        />
      )}
    </div>
  )
}
