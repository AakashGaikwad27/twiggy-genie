import api from './client'
import type { Cart } from '../types'

export const cartApi = {
  async getCart() {
    const response = await api.get<Cart>(
      '/api/cart'
    )

    return response.data
  },

  async addItem(
    dishId: string,
    quantity = 1
  ) {
    const response = await api.post<Cart>(
      '/api/cart/add',
      {
        dish_id: dishId,
        quantity,
      }
    )

    return response.data
  },

  async setQuantity(
    dishId: string,
    quantity: number
  ) {
    const response = await api.patch<Cart>(
      `/api/cart/items/${encodeURIComponent(dishId)}`,
      {
        quantity,
      }
    )

    return response.data
  },

  async removeItem(dishId: string) {
    const response = await api.delete<Cart>(
      `/api/cart/items/${encodeURIComponent(dishId)}`
    )

    return response.data
  },

  async clearCart() {
    const response = await api.delete<Cart>(
      '/api/cart/clear'
    )

    return response.data
  },
}