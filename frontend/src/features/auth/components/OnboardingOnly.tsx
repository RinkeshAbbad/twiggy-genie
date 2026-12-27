import { Navigate, Outlet } from 'react-router-dom'
import { useAuthStore } from '@/stores/authStore'

export default function OnboardingOnly() {
  const user = useAuthStore(s => s.user)

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (user.onboarding_completed) {
    return <Navigate to="/" replace />
  }

  return <Outlet />
}
