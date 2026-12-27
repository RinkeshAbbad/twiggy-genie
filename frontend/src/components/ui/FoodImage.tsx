import { useState } from 'react'
import { UtensilsCrossed } from 'lucide-react'

interface FoodImageProps {
  src: string | null
  fallback?: string | null
  alt: string
  className?: string
}

export default function FoodImage({
  src,
  fallback,
  alt,
  className = '',
}: FoodImageProps) {
  const [failed, setFailed] = useState<string[]>([])

  const current = [src, fallback].find(
    image => image && !failed.includes(image)
  )

  return (
    <div className={`relative overflow-hidden bg-[#EFE4D6] ${className}`}>
      {current ? (
        <img
          key={current}
          src={current}
          alt={alt}
          loading="lazy"
          onError={() => setFailed(previous => [
            ...previous,
            current,
          ])}
          className="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105"
        />
      ) : (
        <div className="flex h-full min-h-24 items-center justify-center">
          <UtensilsCrossed
            size={38}
            className="text-stone-400"
          />
        </div>
      )}
    </div>
  )
}
