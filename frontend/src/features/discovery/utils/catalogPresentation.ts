import type { Dish, Restaurant, DisplayDish } from '@/types/catalog'
import { getDishImage } from '@/config/foodImages'

export interface DishGroup {
  id: string
  name: string
  diet: Dish['diet']
  representative: DisplayDish
  options: DisplayDish[]
  startingPrice: number
  restaurantCount: number
}

export function getBaseDishName(name: string): string {
  return name
    .replace(
      /\s*\((small|medium|regular|large|special|combo)\)\s*/gi,
      ' '
    )
    .replace(
      /\s+(small|medium|regular|large|special|combo)$/i,
      ''
    )
    .replace(/\s+/g, ' ')
    .trim()
}

export function groupDishes(dishes: DisplayDish[]): DishGroup[] {
  const groups = new Map<string, DisplayDish[]>()

  for (const dish of dishes) {
    const key =
      `${getBaseDishName(dish.dish_name).toLowerCase()}:${dish.diet}`

    const current = groups.get(key) ?? []

    current.push(dish)

    groups.set(key, current)
  }

  return Array.from(groups.entries()).map(
    ([id, options]) => {
      const sorted = [...options].sort(
        (a, b) =>
          a.price - b.price ||
          a.eta_minutes - b.eta_minutes ||
          b.dish_rating - a.dish_rating
      )

      const representative = sorted[0]

      return {
        id,
        name: getBaseDishName(representative.dish_name),
        diet: representative.diet,
        representative,
        options: sorted,
        startingPrice: representative.price,
        restaurantCount: new Set(
          sorted.map(dish => dish.restaurant_id)
        ).size,
      }
    }
  )
}

export function getRestaurantCovers(
  restaurants: Restaurant[],
  dishes: DisplayDish[]
): Record<string, DisplayDish> {
  const covers: Record<string, DisplayDish> = {}
  const usedImages = new Set<string>()

  for (const restaurant of restaurants) {
    const candidates = dishes
      .filter(
        dish => dish.restaurant_id === restaurant.id
      )
      .sort(
        (a, b) => b.dish_rating - a.dish_rating
      )

    const selected = candidates.find(dish => {
      const image = getDishImage(
        dish.dish_name,
        dish.cuisine
      ).primary

      return !usedImages.has(image)
    }) ?? candidates[0]

    if (!selected) continue

    covers[restaurant.id] = selected

    usedImages.add(
      getDishImage(
        selected.dish_name,
        selected.cuisine
      ).primary
    )
  }

  return covers
}
