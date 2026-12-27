import type { InputHTMLAttributes } from 'react'

interface FormFieldProps
  extends InputHTMLAttributes<HTMLInputElement> {
  label: string
}

export default function FormField({
  label,
  ...props
}: FormFieldProps) {
  return (
    <label className="block space-y-2">
      <span className="text-sm font-semibold text-ink">
        {label}
      </span>

      <input
        {...props}
        className="w-full rounded-xl border border-outline bg-white px-4 py-3 text-sm outline-none transition focus:border-brand-500 focus:ring-2 focus:ring-orange-100"
      />
    </label>
  )
}
