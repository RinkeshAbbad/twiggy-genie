import type { ButtonHTMLAttributes } from 'react'
import { LoaderCircle } from 'lucide-react'
import { cn } from '@/utils/cn'

interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost'
  loading?: boolean
}

export default function Button({
  children,
  variant = 'primary',
  loading = false,
  className,
  disabled,
  type = 'button',
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      aria-busy={loading}
      className={cn(
        'inline-flex items-center justify-center gap-2',
        'rounded-full px-5 py-3 text-sm font-semibold',
        'transition-colors duration-200',
        {
          'bg-brand-500 text-white hover:bg-brand-600':
            variant === 'primary',
          'border border-outline bg-white text-ink hover:bg-elevated':
            variant === 'secondary',
          'text-muted hover:bg-elevated hover:text-ink':
            variant === 'ghost',
        },
        className
      )}
      {...props}
    >
      {loading && (
        <LoaderCircle size={17} className="animate-spin" />
      )}
      {children}
    </button>
  )
}
