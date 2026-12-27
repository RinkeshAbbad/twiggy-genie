import { useState } from 'react'
import { NavLink, Link } from 'react-router-dom'
import {
  ShoppingBag,
  UserRound,
  Menu,
  X,
  Sparkles,
} from 'lucide-react'
import Brand from './Brand'
import { cn } from '@/utils/cn'

const links = [
  { label: 'Explore', path: '/' },
  { label: 'Ask Genie', path: '/genie' },
  { label: 'Meal Planner', path: '/planner' },
  { label: 'My Orders', path: '/orders' },
]

export default function Header() {
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <header className="sticky top-0 z-50 border-b border-outline bg-canvas/95 backdrop-blur-xl">
      <div className="mx-auto flex h-20 max-w-[1440px] items-center justify-between gap-5 px-5 lg:px-12">

        <Brand />

        <nav className="hidden items-center gap-7 lg:flex">
          {links.map(link => (
            <NavLink
              key={link.path}
              to={link.path}
              end={link.path === '/'}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-1.5 text-sm font-semibold transition-colors',
                  isActive
                    ? 'text-brand-600'
                    : 'text-muted hover:text-ink'
                )
              }
            >
              {link.path === '/genie' && (
                <Sparkles size={16} />
              )}
              {link.label}
            </NavLink>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <Link
            to="/cart"
            aria-label="Shopping cart"
            className="flex h-11 w-11 items-center justify-center rounded-full border border-outline bg-white hover:bg-elevated"
          >
            <ShoppingBag size={20} />
          </Link>

          <Link
            to="/preferences"
            aria-label="Your profile"
            className="hidden h-11 w-11 items-center justify-center rounded-full border border-outline bg-white hover:bg-elevated sm:flex"
          >
            <UserRound size={20} />
          </Link>

          <button
            aria-label="Toggle navigation"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen(!menuOpen)}
            className="flex h-11 w-11 items-center justify-center rounded-full border border-outline lg:hidden"
          >
            {menuOpen ? <X size={21} /> : <Menu size={21} />}
          </button>
        </div>
      </div>

      {menuOpen && (
        <nav className="space-y-2 border-t border-outline bg-canvas p-5 lg:hidden">
          {[...links, {
            label: 'Preferences',
            path: '/preferences',
          }].map(link => (
            <NavLink
              key={link.path}
              to={link.path}
              onClick={() => setMenuOpen(false)}
              className="block rounded-xl px-4 py-3 text-sm font-semibold hover:bg-elevated"
            >
              {link.label}
            </NavLink>
          ))}
        </nav>
      )}
    </header>
  )
}
