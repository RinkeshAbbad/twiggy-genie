import { api } from '@/services/api'
import type {
  Restaurant,
  Dish,
  DiscoveryFilters,
  RestaurantMenu,
} from '@/types/catalog'

export const catalogService = {
  async getRestaurants(cuisine?: string) {
    const { data } = await api.get<{
      city: string
      count: number
      restaurants: Restaurant[]
    }>('/catalog/restaurants', {
      params: { cuisine },
    })

    return data.restaurants
  },

  async getDishes(filters: DiscoveryFilters = {}) {
    const { data } = await api.get<{
      count: number
      dishes: Dish[]
    }>('/catalog/dishes', {
      params: filters,
    })

    return data.dishes
  },

  async getCuisines() {
    const { data } = await api.get<{
      cuisines: string[]
    }>('/catalog/cuisines')

    return data.cuisines
  },

  async getMenu(restaurantId: string) {
    const { data } = await api.get<RestaurantMenu>(
      `/catalog/restaurants/${restaurantId}/menu`
    )

    return data
  },
}
