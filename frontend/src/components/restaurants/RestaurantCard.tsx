import {
  Star,
  Clock,
  ArrowRight,
  UtensilsCrossed,
} from 'lucide-react'

import type { Restaurant } from '../../types/restaurant'

interface Props {
  restaurant: Restaurant
  onSelect: (restaurantId: string) => void
}

export default function RestaurantCard({
  restaurant,
  onSelect,
}: Props) {
  return (
    <button
      type="button"
      onClick={() => onSelect(restaurant.restaurant_id)}
      className="group overflow-hidden rounded-2xl border border-gray-200 bg-white text-left transition hover:-translate-y-1 hover:border-orange-300 hover:shadow-lg"
    >
      <div className="flex h-32 items-center justify-center bg-gradient-to-br from-orange-100 to-orange-50">
        <UtensilsCrossed
          size={48}
          className="text-orange-400"
        />
      </div>

      <div className="p-5">
        <div className="flex items-start justify-between gap-3">
          <h3 className="text-lg font-bold text-gray-900">
            {restaurant.name}
          </h3>

          <span className="flex items-center gap-1 rounded-lg bg-green-100 px-2 py-1 text-sm font-semibold text-green-700">
            <Star size={14} fill="currentColor" />
            {restaurant.rating}
          </span>
        </div>

        <p className="mt-2 text-sm text-gray-500">
          {restaurant.cuisine}
        </p>

        <div className="mt-5 flex flex-wrap items-center gap-4 text-sm text-gray-600">
          {restaurant.estimated_delivery_minutes != null && (
            <span className="flex items-center gap-1">
              <Clock size={16} />
              {restaurant.estimated_delivery_minutes} min
            </span>
          )}

          <span className="font-semibold text-orange-600">
            From ₹{restaurant.minimum_price}
          </span>
        </div>

        <div className="mt-4 border-t border-gray-100 pt-4">
          <span className="flex items-center justify-between text-sm font-semibold text-orange-600">
            Explore menu
            <ArrowRight size={18} />
          </span>
        </div>
      </div>
    </button>
  )
}