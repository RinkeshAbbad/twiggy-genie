import type {
  RestaurantMenu,
  DisplayDish,
  DiscoveryFilters,
} from '@/types/catalog'

export function adaptRestaurantMenu(
  response: RestaurantMenu
): DisplayDish[] {
  return response.menu.map(item => ({
    restaurant_id: response.restaurant_id,
    restaurant_name: response.restaurant_name,
    cuisine: response.cuisine,
    restaurant_rating: response.rating,

    dish_id: item.dish_id,
    dish_name: item.name,
    price: item.price,

    diet: item.veg_type,
    jain_friendly: item.jain_friendly,
    allergens: item.allergens,
    spice_level: item.spice_level,
    dish_rating: item.rating,

    eta_minutes: item.eta_minutes,
    delivery_category: item.delivery_category,
    approximate_location: item.approximate_location,
  }))
}

export function filterRestaurantMenu(
  dishes: DisplayDish[],
  filters: DiscoveryFilters
): DisplayDish[] {
  const query = filters.query?.trim().toLowerCase()

  return dishes.filter(dish => {
    if (
      query &&
      ![
        dish.dish_name,
        dish.restaurant_name,
        dish.cuisine,
      ].some(value =>
        value.toLowerCase().includes(query)
      )
    ) return false

    if (
      filters.cuisine &&
      dish.cuisine !== filters.cuisine
    ) return false

    if (
      filters.max_price !== undefined &&
      dish.price > filters.max_price
    ) return false

    if (
      filters.max_eta !== undefined &&
      dish.eta_minutes > filters.max_eta
    ) return false

    if (
      filters.min_spice !== undefined &&
      dish.spice_level < filters.min_spice
    ) return false

    if (
      filters.min_rating !== undefined &&
      dish.restaurant_rating < filters.min_rating
    ) return false

    return true
  })
}
