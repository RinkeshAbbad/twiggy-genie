export interface CartItem {
  dish_id: string
  dish_name: string
  restaurant_id: string
  restaurant_name: string
  quantity: number
  unit_price: number
  subtotal: number
  eta_minutes: number
  guardian_allowed: boolean
}

export interface Cart {
  items: CartItem[]
  item_count: number
  total: number
  budget: number
  within_budget: boolean
  cart_budget_limit: number | null
  within_order_budget: boolean
  eta_minutes: number
  guardian_passed: boolean
  violations: {
    dish_id: string
    reasons: string[]
  }[]
  high_value_order: boolean
}

export interface CartMutation {
  dish_id: string
  quantity?: number
  operation?: 'add' | 'set' | 'remove'
  max_budget?: number
}

export interface OrderPreview {
  status: 'AWAITING_CONFIRMATION'
  confirmation_id: string
  expires_at: string
  cart: Cart
  double_confirmation_required: boolean
  message: string
}

export interface CheckoutResult {
  status: 'PLACED' | 'SECOND_CONFIRMATION_REQUIRED'
  order_id: string | null
  confirmation_id: string | null
  total: number
  eta_minutes: number | null
  message: string
}

export interface Order {
  order_id: string
  status:
    | 'PLACED'
    | 'ACCEPTED'
    | 'PREPARING'
    | 'OUT_FOR_DELIVERY'
    | 'DELIVERED'
    | 'CANCELLED'
  items: CartItem[]
  total: number
  eta_minutes: number
  delivery_address: string
  created_at: string
  cancelled_at: string | null
  can_cancel: boolean
  simulation: boolean
}
