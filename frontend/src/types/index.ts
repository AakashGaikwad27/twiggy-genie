export type City =
  | 'Hyderabad'
  | 'Bengaluru'
  | 'Mumbai'
  | 'Delhi'
  | 'Chennai'
  | 'Pune'

export type Diet =
  | 'veg'
  | 'jain'
  | 'eggetarian'
  | 'nonveg'

export interface User {
  id: string
  name: string
  email: string
  city: City
  address: string | null
  latitude: number | null
  longitude: number | null
  diet: Diet
  allergens: string[]
  budget: number
}

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  name: string
  email: string
  password: string
  city: City
  address: string
  diet: Diet
  allergens: string[]
  budget: number
  latitude?: number
  longitude?: number
}

export interface TokenResponse {
  token: string
  token_type: string
}

export interface ToolTrace {
  tool: string
  arguments: Record<string, unknown>
  success: boolean
}

export type OrderStatus =
  | 'PLACED'
  | 'ACCEPTED'
  | 'PREPARING'
  | 'OUT_FOR_DELIVERY'
  | 'DELIVERED'
  | 'CANCELLED'

export interface OrderItem {
  dish_id: string
  dish_name: string
  quantity: number
  unit_price: number
  subtotal: number
}

export interface OrderTimelineItem {
  status: OrderStatus
  after_seconds: number
  completed: boolean
}

export interface Order {
  order_id: string
  status: OrderStatus
  restaurant_id?: string
  restaurant_name?: string
  items?: OrderItem[]
  total_amount: number
  delivery_address?: string
  city?: City
  estimated_delivery_minutes?: number
  elapsed_seconds?: number
  can_cancel?: boolean
  timeline?: OrderTimelineItem[]
  created_at?: string
  updated_at?: string
  cancelled_at?: string | null
  message?: string
}

export type ConfirmationStage =
  | 'AWAITING_CONFIRMATION'
  | 'AWAITING_EXTRA_CONFIRMATION'

export interface CheckoutPreviewItem {
  dish_id: string
  name: string
  quantity: number
  unit_price: number
  subtotal: number
}

export interface CheckoutPreview {
  restaurant_id: string
  restaurant_name: string
  items: CheckoutPreviewItem[]
  total_quantity: number
  subtotal: number
  delivery_fee: number
  taxes: number
  total_amount: number
  budget: number
  remaining_budget: number
  delivery_address: string
  city: City
  distance_km: number
  estimated_delivery_minutes: number
  requires_extra_confirmation: boolean
  expires_at: string
}

export interface CheckoutState {
  stage: ConfirmationStage
  preview: CheckoutPreview
}

export interface ChatRequest {
  message: string
  conversation_id: string
}

export interface ChatResponse {
  conversation_id: string
  reply: string
  tool_calls: ToolTrace[]
  tool_call_count: number
  order?: Order | null
  checkout?: CheckoutState | null
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  tool_calls?: ToolTrace[]
  order?: Order | null
  checkout?: CheckoutState | null
}

export interface CartItem {
  dish_id: string
  name: string
  quantity: number
  unit_price: number
  subtotal: number
  diet_compatible: boolean
  allergen_conflicts: string[]
}

export interface Cart {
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

export interface HealthResponse {
  status: string
  service: string
  version: string
}