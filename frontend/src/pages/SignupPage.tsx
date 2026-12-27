import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  ArrowRight,
  ArrowLeft,
  ShieldCheck,
  Check,
  Sparkles,
} from 'lucide-react'

import Button from '@/components/ui/Button'
import FormField from '@/components/ui/FormField'
import Brand from '@/components/layout/Brand'
import { useAuthStore } from '@/stores/authStore'
import { getErrorMessage } from '@/services/api'
import { cities, diets, allergens } from '@/features/auth/config/preferences'
import type { SignupRequest } from '@/types/auth'

export default function SignupPage() {
  const navigate = useNavigate()
  const register = useAuthStore(s => s.register)
  const completeOnboarding = useAuthStore(s => s.completeOnboarding)
  const user = useAuthStore(s => s.user)
  const loading = useAuthStore(s => s.loading)

  const [step, setStep] = useState(user ? 2 : 1)
  const [error, setError] = useState('')

  const [form, setForm] = useState<SignupRequest>({
    name: user?.name ?? '',
    email: user?.email ?? '',
    password: '',
    city: user?.city ?? 'Pune',
    diet: user?.diet ?? 'veg',
    allergens: user?.allergens ?? [],
    budget: user?.budget ?? 500,
    address: user?.address ?? '',
  })

  function update<K extends keyof SignupRequest>(
    key: K,
    value: SignupRequest[K]
  ) {
    setForm(previous => ({
      ...previous,
      [key]: value,
    }))
  }

  function toggleAllergen(value: string) {
    update(
      'allergens',
      form.allergens.includes(value)
        ? form.allergens.filter(item => item !== value)
        : [...form.allergens, value]
    )
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    try {
      if (step === 1) {
        await register({
          name: form.name,
          email: form.email,
          password: form.password,
        })

        update('password', '')
        navigate('/onboarding', { replace: true })
        return
      }

      if (step === 2) {
        setStep(3)
        return
      }

      await completeOnboarding({
        city: form.city,
        diet: form.diet,
        allergens: form.allergens,
        budget: form.budget,
        address: form.address,
      })

      navigate('/', { replace: true })
    } catch (error) {
      setError(getErrorMessage(error))
    }
  }

  return (
    <div className="grid min-h-screen lg:grid-cols-[0.85fr_1.15fr]">

      <aside className="hidden flex-col justify-between bg-[#252019] p-12 text-white lg:flex">

        <div className="text-3xl font-extrabold">
          twiggy<span className="text-orange-400">genie</span>
        </div>

        <div>
          <Sparkles size={40} className="mb-8 text-orange-400" />

          <h1 className="max-w-lg text-6xl font-extrabold leading-tight tracking-tight">
            Food that understands you.
          </h1>

          <p className="mt-6 max-w-md text-lg leading-relaxed text-stone-300">
            Discover personalized meals, optimize your
            budget and order with confidence.
          </p>

          <div className="mt-10 space-y-5">
            {[
              'Intelligent food discovery',
              'Smart meal combinations',
              'Dietary and allergen checks',
              'Consent-controlled ordering',
            ].map(item => (
              <div key={item} className="flex items-center gap-3">
                <Check size={18} className="text-orange-400" />
                <span className="text-sm">{item}</span>
              </div>
            ))}
          </div>
        </div>

        <p className="text-xs text-stone-400">
          Food meets intelligence.
        </p>
      </aside>

      <main className="flex items-center justify-center px-6 py-12">

        <div className="w-full max-w-xl">

          <Brand />

          <div className="mt-10 flex justify-between text-xs font-semibold text-muted">
            <span>PERSONALIZE YOUR EXPERIENCE</span>
            <span>STEP {step} OF 3</span>
          </div>

          <div className="mt-3 grid grid-cols-3 gap-2">
            {[1, 2, 3].map(number => (
              <div
                key={number}
                className={`h-1.5 rounded-full ${
                  number <= step
                    ? 'bg-brand-500'
                    : 'bg-outline'
                }`}
              />
            ))}
          </div>

          <form onSubmit={submit} className="mt-9 space-y-6">

            {step === 1 && (
              <>
                <div>
                  <h2 className="text-4xl font-extrabold tracking-tight">
                    Let's get started.
                  </h2>
                  <p className="mt-3 text-muted">
                    Create your personal Twiggy account.
                  </p>
                </div>

                <FormField
                  label="Full name"
                  value={form.name}
                  onChange={e => update('name', e.target.value)}
                  required
                  minLength={2}
                  maxLength={100}
                  autoComplete="name"
                />

                <FormField
                  label="Email address"
                  type="email"
                  value={form.email}
                  onChange={e => update('email', e.target.value)}
                  required
                  autoComplete="email"
                />

                <FormField
                  label="Password"
                  type="password"
                  value={form.password}
                  onChange={e => update('password', e.target.value)}
                  required
                  minLength={8}
                  maxLength={128}
                  autoComplete="new-password"
                  placeholder="At least 8 characters"
                />
              </>
            )}

            {step === 2 && (
              <>
                <div>
                  <h2 className="text-4xl font-extrabold tracking-tight">
                    Make it yours.
                  </h2>
                  <p className="mt-3 text-muted">
                    What kind of food works for you?
                  </p>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  {diets.map(diet => (
                    <button
                      type="button"
                      key={diet.value}
                      aria-pressed={form.diet === diet.value}
                      onClick={() => update('diet', diet.value)}
                      className={`rounded-2xl border p-4 text-left transition ${
                        form.diet === diet.value
                          ? 'border-brand-500 bg-brand-50'
                          : 'border-outline bg-white'
                      }`}
                    >
                      <div className="text-3xl">{diet.emoji}</div>
                      <div className="mt-3 font-bold">
                        {diet.label}
                      </div>
                      <p className="mt-1 text-xs text-muted">
                        {diet.description}
                      </p>
                    </button>
                  ))}
                </div>

                <div>
                  <h3 className="font-bold">
                    Ingredients to avoid
                  </h3>

                  <div className="mt-3 flex flex-wrap gap-2">
                    {allergens.map(allergen => (
                      <button
                        type="button"
                        key={allergen.value}
                        aria-pressed={form.allergens.includes(allergen.value)}
                        onClick={() => toggleAllergen(allergen.value)}
                        className={`rounded-full border px-4 py-2 text-sm ${
                          form.allergens.includes(allergen.value)
                            ? 'border-brand-500 bg-brand-50 text-brand-600'
                            : 'border-outline bg-white'
                        }`}
                      >
                        {allergen.label}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="flex items-start gap-3 rounded-2xl bg-green-50 p-4 text-green-800">
                  <ShieldCheck size={23} className="shrink-0" />
                  <p className="text-xs leading-relaxed">
                    Genie Guardian checks your restrictions
                    against catalogue information. It cannot
                    guarantee the absence of cross-contact
                    during food preparation.
                  </p>
                </div>
              </>
            )}

            {step === 3 && (
              <>
                <div>
                  <h2 className="text-4xl font-extrabold tracking-tight">
                    Your food, your way.
                  </h2>
                  <p className="mt-3 text-muted">
                    Set your delivery location and preferred budget.
                  </p>
                </div>

                <label className="block space-y-2">
                  <span className="text-sm font-semibold">
                    Delivery city
                  </span>

                  <select
                    value={form.city}
                    onChange={e => update(
                      'city',
                      e.target.value as SignupRequest['city']
                    )}
                    className="w-full rounded-xl border border-outline bg-white p-3"
                  >
                    {cities.map(city => (
                      <option key={city}>{city}</option>
                    ))}
                  </select>
                </label>

                <FormField
                  label="Delivery address"
                  value={form.address}
                  onChange={e => update('address', e.target.value)}
                  required
                  autoComplete="street-address"
                />

                <div className="rounded-2xl border border-outline bg-white p-5">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-semibold">
                      Preferred meal budget
                    </span>

                    <span className="text-2xl font-extrabold text-brand-600">
                      ₹{form.budget}
                    </span>
                  </div>

                  <input
                    type="range"
                    min={100}
                    max={2000}
                    step={50}
                    value={form.budget}
                    aria-label="Preferred meal budget"
                    onChange={e => update('budget', Number(e.target.value))}
                    className="mt-5 w-full accent-orange-600"
                  />

                  <div className="flex justify-between text-xs text-muted">
                    <span>₹100</span>
                    <span>₹2,000</span>
                  </div>
                </div>
              </>
            )}

            {error && (
              <p role="alert" className="rounded-xl bg-red-50 p-3 text-sm text-red-700">
                {error}
              </p>
            )}

            <div className="flex gap-3">
              {step > 2 && (
                <Button
                  variant="secondary"
                  disabled={loading}
                  onClick={() => {
                    setError('')
                    setStep(step - 1)
                  }}
                >
                  <ArrowLeft size={18} />
                  Back
                </Button>
              )}

              <Button
                type="submit"
                loading={loading}
                className="flex-1"
              >
                {step === 1
                  ? 'Create my account'
                  : step === 3
                    ? 'Complete setup'
                    : 'Continue'}
                <ArrowRight size={18} />
              </Button>
            </div>
          </form>

          <p className="mt-7 text-center text-sm text-muted">
            Already have an account?{' '}
            <Link to="/login" className="font-bold text-brand-600">
              Sign in
            </Link>
          </p>
        </div>
      </main>
    </div>
  )
}
