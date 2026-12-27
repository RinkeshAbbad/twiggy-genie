import PlannerPage from '@/pages/PlannerPage'
import PreferencesPage from '@/pages/PreferencesPage'
import GeniePage from '@/pages/GeniePage'
import OrdersPage from '@/pages/OrdersPage'
import CartPage from '@/pages/CartPage'
import RequireOnboarding from '@/features/auth/components/RequireOnboarding'
import OnboardingOnly from '@/features/auth/components/OnboardingOnly'
import GuestOnly from '@/features/auth/components/GuestOnly'

import LoginPage from '@/pages/LoginPage'
import SignupPage from '@/pages/SignupPage'
import RequireAuth from '@/features/auth/components/RequireAuth'
import {
  BrowserRouter,
  Routes,
  Route,
  Link,
} from 'react-router-dom'
import AppLayout from '@/components/layout/AppLayout'
import DiscoverPage from '@/pages/DiscoverPage'

function PendingPage({ title }: { title: string }) {
  return (
    <section className="mx-auto max-w-5xl px-6 py-24 text-center">
      <h1 className="text-4xl font-extrabold tracking-tight">
        {title}
      </h1>

      <p className="mt-4 text-muted">
        This feature is being connected to the backend.
      </p>

      <Link
        to="/"
        className="mt-8 inline-block rounded-full bg-brand-500 px-6 py-3 text-sm font-semibold text-white"
      >
        Back to Discover
      </Link>
    </section>
  )
}

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Routes>
        
        <Route element={<GuestOnly />}>
          <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
        </Route>

        <Route element={<RequireAuth />}>

          <Route element={<OnboardingOnly />}>
            <Route path="/onboarding" element={<SignupPage />} />
          </Route>

          <Route element={<RequireOnboarding />}>
          <Route element={<AppLayout />}>
        
          <Route index element={<DiscoverPage />} />

          <Route path="genie" element={<GeniePage />} />
          <Route path="planner" element={<PlannerPage />} />
          <Route path="cart" element={<CartPage />} />
          <Route path="orders" element={<OrdersPage />} />
          <Route path="preferences" element={<PreferencesPage />} />
          <Route path="intelligence" element={<GeniePage />} />

          <Route path="*" element={<PendingPage title="Page not found" />} />
        </Route>
      </Route>
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
