import {
  Star,
  Clock3,
  ArrowUpRight,
  UtensilsCrossed,
} from 'lucide-react'

import type { Restaurant, DisplayDish } from '@/types/catalog'
import FoodImage from '@/components/ui/FoodImage'
import { getDishImage } from '@/config/foodImages'

interface Props {
  restaurant: Restaurant
  coverDish?: DisplayDish
  onSelect: (id: string) => void
}

export default function RestaurantCard({
  restaurant,
  coverDish,
  onSelect,
}: Props) {

  const images = coverDish
    ? getDishImage(
        coverDish.dish_name,
        coverDish.cuisine
      )
    : null

  return (
    <button
      type="button"
      onClick={() => onSelect(restaurant.id)}
      className="group w-full overflow-hidden rounded-2xl border border-outline bg-white text-left transition duration-300 hover:-translate-y-1 hover:shadow-lg"
    >

      <div className="relative overflow-hidden">

        {images && coverDish ? (
          <FoodImage
            src={images.primary}
            fallback={images.fallback}
            alt={`${coverDish.dish_name} illustration`}
            className="aspect-[16/10]"
          />
        ) : (
          <div className="flex aspect-[16/10] items-center justify-center bg-brand-50">
            <UtensilsCrossed
              size={48}
              strokeWidth={1.3}
              className="text-brand-500"
            />
          </div>
        )}

        {coverDish && (
          <span className="absolute right-2 top-2 rounded-md bg-black/60 px-2 py-1 text-[10px] font-medium text-white">
            Food illustration
          </span>
        )}

        <span className="absolute bottom-3 left-3 rounded-lg bg-white px-3 py-1.5 text-xs font-bold shadow-sm">
          From ₹{restaurant.starting_price}
        </span>

      </div>

      <div className="space-y-2 p-4">

        <div className="flex items-start justify-between gap-2">

          <h3 className="text-lg font-extrabold leading-tight">
            {restaurant.name}
          </h3>

          <span className="flex shrink-0 items-center gap-1 rounded-lg bg-green-50 px-2 py-1 text-xs font-bold text-green-800">
            <Star size={12} fill="currentColor" />
            {restaurant.rating.toFixed(1)}
          </span>

        </div>

        <p className="text-sm text-muted">
          {restaurant.cuisine}
        </p>

        <div className="flex items-center gap-2 text-sm text-muted">
          <Clock3 size={15} />
          From {restaurant.minimum_eta} min
        </div>

        <div className="flex items-center justify-between border-t border-outline pt-3">

          <span className="text-xs font-semibold text-guardian">
            {restaurant.eligible_dishes} matching dishes
          </span>

          <ArrowUpRight
            size={18}
            className="text-brand-500 transition-transform group-hover:translate-x-1"
          />

        </div>

      </div>

    </button>
  )
}
