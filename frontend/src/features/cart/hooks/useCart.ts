import {
  useQuery,
  useMutation,
  useQueryClient,
} from '@tanstack/react-query'

import { useAuthStore } from '@/stores/authStore'
import { commerceService } from '../services/commerceService'
import type { CartMutation } from '@/types/commerce'

export function useCart() {
  const user = useAuthStore(state => state.user)

  return useQuery({
    queryKey: ['cart', user?.id],
    queryFn: commerceService.getCart,
    enabled: Boolean(user?.onboarding_completed),
    refetchInterval: 5000,
    staleTime: 0,
  })
}

export function useCartMutation() {
  const user = useAuthStore(state => state.user)
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (payload: CartMutation) =>
      commerceService.updateCart(payload),

    onSuccess: cart => {
      queryClient.setQueryData(
        ['cart', user?.id],
        cart
      )
    },

    onSettled: () => {
      queryClient.invalidateQueries({
        queryKey: ['cart', user?.id],
      })
    },
  })
}
