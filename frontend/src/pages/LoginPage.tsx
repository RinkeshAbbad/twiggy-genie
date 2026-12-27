import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Brand from '@/components/layout/Brand'
import Button from '@/components/ui/Button'
import FormField from '@/components/ui/FormField'
import { useAuthStore } from '@/stores/authStore'
import { getErrorMessage } from '@/services/api'

export default function LoginPage() {
  const navigate = useNavigate()
  const login = useAuthStore(s => s.login)
  const loading = useAuthStore(s => s.loading)

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')

    try {
      await login({ email, password })
      navigate('/', { replace: true })
    } catch (error) {
      setError(getErrorMessage(error))
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center px-5 py-12">

      <div className="w-full max-w-md rounded-[32px] border border-outline bg-white p-8 shadow-xl shadow-stone-900/5 sm:p-10">

        <Brand />

        <h1 className="mt-10 text-4xl font-extrabold tracking-tight">
          Welcome back.
        </h1>

        <p className="mt-3 text-sm text-muted">
          Your next great meal is waiting.
        </p>

        <form onSubmit={submit} className="mt-8 space-y-5">

          <FormField
            label="Email address"
            type="email"
            value={email}
            onChange={e => setEmail(e.target.value)}
            autoComplete="email"
            required
          />

          <FormField
            label="Password"
            type="password"
            value={password}
            onChange={e => setPassword(e.target.value)}
            autoComplete="current-password"
            required
          />

          {error && (
            <p role="alert" className="rounded-xl bg-red-50 p-3 text-sm text-red-700">
              {error}
            </p>
          )}

          <Button
            type="submit"
            loading={loading}
            className="w-full"
          >
            Sign in
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-muted">
          New to Twiggy?{' '}
          <Link to="/signup" className="font-bold text-brand-600">
            Create an account
          </Link>
        </p>
      </div>
    </main>
  )
}
