import { api } from '@/services/api'

import type {
  Cart,
  CartMutation,
  OrderPreview,
  CheckoutResult,
  Order,
} from '@/types/commerce'

export const commerceService = {

  async getCart(): Promise<Cart> {
    const { data } = await api.get('/commerce/cart')
    return data
  },

  async updateCart(payload: CartMutation): Promise<Cart> {
    const { data } = await api.post('/commerce/cart', payload)
    return data
  },

  async preview(maxBudget?: number): Promise<OrderPreview> {
    const { data } = await api.post('/commerce/preview', {
      max_budget: maxBudget,
    })
    return data
  },

  async checkout(
    confirmationId: string
  ): Promise<CheckoutResult> {
    const { data } = await api.post('/commerce/checkout', {
      confirmation_id: confirmationId,
    })
    return data
  },

  async getOrders(): Promise<Order[]> {
    const { data } = await api.get('/commerce/orders')
    return data
  },

  async trackOrder(orderId: string): Promise<Order> {
    const { data } = await api.get(
      `/commerce/orders/${orderId}`
    )
    return data
  },

  async cancelOrder(orderId: string): Promise<Order> {
    const { data } = await api.post(
      `/commerce/orders/${orderId}/cancel`
    )
    return data
  },
}
