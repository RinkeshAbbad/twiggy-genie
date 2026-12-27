import { Utensils } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Brand() {
  return (
    <Link to="/" className="inline-flex items-center gap-2.5">
      <div className="flex h-10 w-10 items-center justify-center rounded-2xl bg-brand-500 text-white">
        <Utensils size={21} strokeWidth={2.4} />
      </div>

      <span className="font-display text-2xl font-extrabold tracking-[-0.06em]">
        twiggy<span className="text-brand-500">genie</span>
      </span>
    </Link>
  )
}
