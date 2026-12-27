import { useQuery, useQueries } from '@tanstack/react-query'
import { catalogService } from '../services/catalogService'
import { useAuthStore } from '@/stores/authStore'
import type { DiscoveryFilters } from '@/types/catalog'

export function useRestaurants(cuisine?: string) {
  const user = useAuthStore(s => s.user)

  return useQuery({
    queryKey: ['restaurants', user, cuisine],
    queryFn: () => catalogService.getRestaurants(cuisine),
    enabled: !!user,
  })
}

export function useDishes(filters: DiscoveryFilters = {}) {
  const user = useAuthStore(s => s.user)

  return useQuery({
    queryKey: ['dishes', user, filters],
    queryFn: () => catalogService.getDishes(filters),
    enabled: !!user,
  })
}

export function useCuisines() {
  const user = useAuthStore(s => s.user)

  return useQuery({
    queryKey: ['cuisines', user?.id, user?.city],
    queryFn: catalogService.getCuisines,
    enabled: !!user,
  })
}

export function useRestaurantMenu(
  restaurantId?: string
) {
  const user = useAuthStore(s => s.user)

  return useQuery({
    queryKey: ['restaurant-menu', user, restaurantId],

    queryFn: () => {
      if (!restaurantId) {
        throw new Error('Restaurant ID required')
      }

      return catalogService.getMenu(restaurantId)
    },

    enabled: Boolean(user && restaurantId),
    staleTime: 30000,
  })
}


export function useRestaurantMenus(restaurantIds: string[]) {
  const user = useAuthStore(s => s.user)

  return useQueries({
    queries: restaurantIds.map(id => ({
      queryKey: ['restaurant-menu', user, id],
      queryFn: () => catalogService.getMenu(id),
      enabled: Boolean(user),
      staleTime: 30000,
    })),
  })
}
