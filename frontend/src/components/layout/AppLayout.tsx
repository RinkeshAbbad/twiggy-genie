import { Outlet, Link } from 'react-router-dom'
import { Activity } from 'lucide-react'
import Header from './Header'

export default function AppLayout() {
  return (
    <div className="flex min-h-screen flex-col bg-canvas">
      <Header />

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-outline">
        <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-4 px-5 py-7 lg:px-12">

          <p className="text-xs text-muted">
            © {new Date().getFullYear()} Twiggy Genie.
            Food meets intelligence.
          </p>

          <Link
            to="/intelligence"
            className="flex items-center gap-2 text-xs font-medium text-muted hover:text-brand-600"
          >
            <Activity size={15} />
            Intelligence Console
          </Link>
        </div>
      </footer>
    </div>
  )
}
