export interface CartItem {
  dish_id: string
  name: string
  quantity: number
  unit_price: number
  subtotal: number
  diet_compatible: boolean
  allergen_conflicts: string[]
}

export interface CartResponse {
  cart_id: string | null
  restaurant_id: string | null
  restaurant_name: string | null
  items: CartItem[]
  total_quantity: number
  total_amount: number
  budget: number
  remaining_budget: number
  can_checkout: boolean
  warnings: string[]
}

export interface AddCartItemRequest {
  dish_id: string
  quantity: number
}