export interface Restaurant {
  id: string
  name: string
  city: string
  cuisine: string
  rating: number
  price_band: number
  starting_price: number
  minimum_eta: number
  eligible_dishes: number
  is_open: boolean
}

export interface Dish {
  restaurant_id: string
  restaurant_name: string
  cuisine: string
  restaurant_rating: number
  dish_id: string
  dish_name: string
  price: number
  diet: 'veg' | 'egg' | 'nonveg'
  allergens: string[]
  spice_level: number
  dish_rating: number
  eta_minutes: number
  distance_km: number
  delivery_category: string
  approximate_location: boolean
}

export interface DiscoveryFilters {
  query?: string
  cuisine?: string
  max_price?: number
  max_eta?: number
  min_rating?: number
  min_spice?: number
  limit?: number
}

export interface RestaurantMenuItem {
  dish_id: string
  name: string
  price: number
  veg_type: Dish['diet']
  jain_friendly: boolean
  allergens: string[]
  spice_level: number
  rating: number
  eta_minutes: number
  delivery_category: string
  approximate_location: boolean
}

export interface RestaurantMenu {
  restaurant_id: string
  restaurant_name: string
  cuisine: string
  rating: number
  total_dishes: number
  matching_dishes: number
  guardian_blocked: number
  menu: RestaurantMenuItem[]
}

export type DisplayDish = Omit<Dish, 'distance_km'> & {
  distance_km?: number
  jain_friendly?: boolean
}
