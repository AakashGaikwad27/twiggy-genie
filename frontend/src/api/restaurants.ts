import api from './client'

import type {
  RestaurantFilters,
  RestaurantSearchResponse,
  RestaurantMenuResponse,
} from '../types/restaurant'

export const restaurantApi = {
  async search(filters: RestaurantFilters = {}) {
    const response =
      await api.get<RestaurantSearchResponse>(
        '/api/restaurants/search',
        {
          params: filters,
        }
      )

    if (!Array.isArray(response.data?.restaurants)) {
      throw new Error('Invalid restaurant search response.')
    }

    return response.data
  },

  async getMenu(restaurantId: string) {
    const response =
      await api.get<RestaurantMenuResponse>(
        `/api/restaurants/${encodeURIComponent(restaurantId)}/menu`,
        {
          params: {
            compatible_only: true,
          },
        }
      )

    const data = response.data

    if (
      !data ||
      typeof data.restaurant_name !== 'string' ||
      typeof data.restaurant_id !== 'string' ||
      typeof data.is_open !== 'boolean' ||
      !Array.isArray(data.menu)
    ) {
      throw new Error('Invalid restaurant menu response.')
    }

    return data
  },
}