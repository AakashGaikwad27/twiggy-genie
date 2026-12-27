import type { Order, OrderStatus } from './index'

export interface OrderHistoryResponse {
  total: number
  count: number
  limit: number
  offset: number
  has_more: boolean
  orders: Order[]
}

export interface CancelOrderResponse {
  order_id: string
  status: OrderStatus
  total_amount: number
  cancelled_at: string
  message: string
}