import {
  Star,
  Clock3,
  Plus,
  Flame,
} from 'lucide-react'
import type { Dish } from '@/types/catalog'
import FoodImage from '@/components/ui/FoodImage'
import { getDishImage } from '@/config/foodImages'

interface Props {
  dish: Dish
  onAdd: (dishId: string) => void
  adding?: boolean
}

export default function DishCard({
  dish,
  onAdd,
  adding = false,
}: Props) {
  const images = getDishImage(
    dish.dish_name,
    dish.cuisine
  )

  return (
    <article className="group overflow-hidden rounded-3xl border border-outline bg-white transition duration-300 hover:shadow-lg">

      <div className="relative">
        <FoodImage
          src={images.primary}
          fallback={images.fallback}
          alt={`${dish.dish_name} illustration`}
          className="aspect-[4/3]"
        />

        <div className="absolute left-3 top-3 rounded-lg bg-white px-2 py-1 text-xs font-semibold">
          {dish.delivery_category}
        </div>
      </div>

      <div className="space-y-3 p-4">

        <div className="flex items-center gap-2">
          <span className={`h-3 w-3 rounded-sm border ${
            dish.diet === 'veg'
              ? 'border-green-700 bg-green-600'
              : dish.diet === 'egg'
                ? 'border-yellow-700 bg-yellow-500'
                : 'border-red-700 bg-red-600'
          }`} />

          <span className="text-xs text-muted">
            {dish.diet === 'veg'
              ? 'Vegetarian'
              : dish.diet === 'egg'
                ? 'Contains egg'
                : 'Non-vegetarian'}
          </span>
        </div>

        <h3 className="min-h-12 font-extrabold leading-snug">
          {dish.dish_name}
        </h3>

        <p className="truncate text-xs text-muted">
          {dish.restaurant_name}
        </p>

        <div className="flex flex-wrap gap-3 text-xs text-muted">
          <span className="flex items-center gap-1">
            <Star size={14} className="text-amber-500" />
            {dish.dish_rating.toFixed(1)}
          </span>

          <span className="flex items-center gap-1">
            <Clock3 size={14} />
            {dish.eta_minutes} min
          </span>

          {dish.spice_level >= 3 && (
            <span className="flex items-center gap-1 text-orange-600">
              <Flame size={14} />
              Spicy
            </span>
          )}
        </div>

        <div className="flex items-center justify-between border-t border-outline pt-3">
          <span className="text-xl font-extrabold">
            ₹{dish.price}
          </span>

          <button
            disabled={adding}
            onClick={() => onAdd(dish.dish_id)}
            className="flex items-center gap-1 rounded-xl bg-brand-50 px-4 py-2 text-sm font-bold text-brand-600 hover:bg-brand-500 hover:text-white"
          >
            <Plus size={17} />
            {adding ? 'Adding...' : 'Add'}
          </button>
        </div>

      </div>
    </article>
  )
}
