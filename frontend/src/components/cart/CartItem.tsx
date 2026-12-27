import {
  Plus,
  Minus,
  Trash2,
  AlertTriangle,
} from 'lucide-react'

import type {
  CartItem as CartItemType,
} from '../../types'

interface CartItemProps {
  item: CartItemType
  disabled: boolean

  onIncrease: (dishId: string) => void
  onDecrease: (dishId: string) => void
  onRemove: (dishId: string) => void
}

export default function CartItem({
  item,
  disabled,
  onIncrease,
  onDecrease,
  onRemove,
}: CartItemProps) {
  return (
    <div className="rounded-2xl border border-gray-200 bg-white p-4">

      <div className="flex items-start justify-between gap-3">

        <div className="min-w-0">

          <h3 className="font-semibold text-gray-900">
            {item.name}
          </h3>

          <p className="mt-1 text-sm text-gray-500">
            ₹{item.unit_price} per item
          </p>

        </div>

        <button
          type="button"
          aria-label={`Remove ${item.name}`}
          disabled={disabled}
          onClick={() => onRemove(item.dish_id)}
          className="rounded-lg p-2 text-gray-400 hover:bg-red-50 hover:text-red-500 disabled:opacity-40"
        >
          <Trash2 size={17} />
        </button>

      </div>

      <div className="mt-4 flex items-center justify-between">

        <div className="flex items-center overflow-hidden rounded-xl border border-orange-200">

          <button
            type="button"
            aria-label={`Decrease quantity of ${item.name}`}
            disabled={disabled}
            onClick={() => onDecrease(item.dish_id)}
            className="flex h-9 w-9 items-center justify-center text-orange-600 hover:bg-orange-50 disabled:opacity-40"
          >
            <Minus size={16} />
          </button>

          <span className="min-w-9 text-center text-sm font-bold text-orange-600">
            {item.quantity}
          </span>

          <button
            type="button"
            aria-label={`Increase quantity of ${item.name}`}
            disabled={
              disabled || item.quantity >= 20
            }
            onClick={() => onIncrease(item.dish_id)}
            className="flex h-9 w-9 items-center justify-center text-orange-600 hover:bg-orange-50 disabled:opacity-40"
          >
            <Plus size={16} />
          </button>

        </div>

        <span className="font-bold text-gray-900">
          ₹{item.subtotal}
        </span>

      </div>

      {!item.diet_compatible && (
        <div className="mt-3 flex items-start gap-2 rounded-lg bg-red-50 p-2 text-xs text-red-600">

          <AlertTriangle
            size={15}
            className="shrink-0"
          />

          This dish does not match your dietary
          preferences.

        </div>
      )}

      {item.allergen_conflicts.length > 0 && (
        <div className="mt-2 flex items-start gap-2 rounded-lg bg-red-50 p-2 text-xs text-red-600">

          <AlertTriangle
            size={15}
            className="shrink-0"
          />

          Contains restricted allergens:{' '}
          {item.allergen_conflicts.join(', ')}

        </div>
      )}

    </div>
  )
}