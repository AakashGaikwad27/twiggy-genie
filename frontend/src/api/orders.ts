import api from './client'

import type { Order } from '../types'

import type {
  OrderHistoryResponse,
  CancelOrderResponse,
} from '../types/order'

export const orderApi = {
  async getOrders(
    limit = 20,
    offset = 0
  ) {
    const response =
      await api.get<OrderHistoryResponse>(
        '/api/orders',
        {
          params: {
            limit,
            offset,
          },
        }
      )

    if (!Array.isArray(response.data.orders)) {
      throw new Error('Invalid order history response')
    }

    return response.data
  },

  async trackOrder(orderId: string) {
    const response = await api.get<Order>(
      `/api/orders/${encodeURIComponent(orderId)}/track`
    )

    return response.data
  },

  async cancelOrder(orderId: string) {
    const response =
      await api.post<CancelOrderResponse>(
        `/api/orders/${encodeURIComponent(orderId)}/cancel`
      )

    return response.data
  },
}