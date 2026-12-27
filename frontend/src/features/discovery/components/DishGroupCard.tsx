import { useId, useState } from 'react'
import {
  ChevronDown,
  ChevronUp,
  Clock3,
  Plus,
  Star,
  Store,
} from 'lucide-react'

import FoodImage from '@/components/ui/FoodImage'
import { getDishImage } from '@/config/foodImages'

import type {
  DishGroup,
} from '../utils/catalogPresentation'

interface Props {
  group: DishGroup
  onAdd: (dishId: string) => void
  adding?: boolean
}

export default function DishGroupCard({
  group,
  onAdd,
  adding = false,
}: Props) {
  const [expanded, setExpanded] = useState(false)
  const optionsId = useId()

  const images = getDishImage(
    group.representative.dish_name,
    group.representative.cuisine
  )

  const dietLabels = {
    veg: 'Vegetarian',
    egg: 'Contains egg',
    nonveg: 'Non-vegetarian',
  }

  const dietColors = {
    veg: 'bg-green-600',
    egg: 'bg-yellow-500',
    nonveg: 'bg-red-600',
  }

  return (
    <article className="self-start overflow-hidden rounded-2xl border border-outline bg-white transition-shadow hover:shadow-lg">

      <FoodImage
        src={images.primary}
        fallback={images.fallback}
        alt={`${group.name} illustration`}
        className="aspect-[16/10]"
      />

      <div className="space-y-3 p-4">

        <div className="flex items-center gap-2 text-xs text-muted">
          <span
            className={`h-3 w-3 rounded-sm ${dietColors[group.diet]}`}
          />
          {dietLabels[group.diet]}
        </div>

        <h3 className="text-lg font-extrabold">
          {group.name}
        </h3>

        <div className="flex items-center gap-2 text-sm text-muted">
          <Store size={15} />
          {group.restaurantCount}{' '}
          {group.restaurantCount === 1
            ? 'restaurant'
            : 'restaurants'}
          {' · '}
          {group.options.length}{' '}
          {group.options.length === 1
            ? 'option'
            : 'options'}
        </div>

        <div className="flex items-center justify-between border-t border-outline pt-3">
          <div>
            <p className="text-xs text-muted">
              From
            </p>

            <p className="text-xl font-extrabold">
              ₹{group.startingPrice}
            </p>
          </div>

          <button
            type="button"
            aria-expanded={expanded}
            aria-controls={optionsId}
            onClick={() => setExpanded(value => !value)}
            className="flex items-center gap-1 rounded-xl bg-brand-50 px-3 py-2 text-sm font-bold text-brand-600 hover:bg-brand-100"
          >
            {expanded ? 'Hide' : 'View options'}

            {expanded
              ? <ChevronUp size={16} />
              : <ChevronDown size={16} />}
          </button>
        </div>
      </div>

      {expanded && (
        <div
          id={optionsId}
          className="divide-y divide-outline border-t border-outline bg-gray-50/60"
        >
          {group.options.map(dish => (
            <div
              key={dish.dish_id}
              className="space-y-2 p-4"
            >
              <p className="font-bold">
                {dish.restaurant_name}
              </p>

              <p className="text-sm text-muted">
                {dish.dish_name}
              </p>

              <div className="flex flex-wrap gap-3 text-xs text-muted">
                <span className="flex items-center gap-1">
                  <Star
                    size={13}
                    className="text-amber-500"
                  />
                  {dish.dish_rating.toFixed(1)}
                </span>

                <span className="flex items-center gap-1">
                  <Clock3 size={13} />
                  {dish.eta_minutes} min
                </span>

                <span>
                  Spice: {dish.spice_level}/5
                </span>
              </div>

              <p className="text-xs text-muted">
                Listed allergens:{' '}
                {dish.allergens.length
                  ? dish.allergens.join(', ')
                  : 'None listed'}
              </p>

              <div className="flex items-center justify-between">
                <span className="font-extrabold">
                  ₹{dish.price}
                </span>

                <button
                  type="button"
                  disabled={adding}
                  onClick={() => onAdd(dish.dish_id)}
                  className="flex items-center gap-1 rounded-lg bg-brand-500 px-3 py-2 text-xs font-bold text-white hover:bg-brand-600 disabled:opacity-50"
                >
                  <Plus size={14} />

                  {adding ? 'Adding...' : 'Add'}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </article>
  )
}
