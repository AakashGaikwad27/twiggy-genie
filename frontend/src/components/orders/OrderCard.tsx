import { useState } from 'react'

import {
  ShoppingBag,
  MapPin,
  Clock,
  ChevronDown,
  ChevronUp,
  LoaderCircle,
  XCircle,
} from 'lucide-react'

import OrderStatusBadge from './OrderStatusBadge'
import OrderTimeline from './OrderTimeline'

import type { Order } from '../../types'

interface OrderCardProps {
  order: Order
  cancelling: boolean
  disabled: boolean

  onCancel: (orderId: string) => Promise<boolean>
}

export default function OrderCard({
  order,
  cancelling,
  disabled,
  onCancel,
}: OrderCardProps) {
  const [expanded, setExpanded] = useState(false)

  const [confirmCancel, setConfirmCancel] =
    useState(false)

  const handleCancel = async () => {
    const success = await onCancel(order.order_id)

    if (success) {
      setConfirmCancel(false)
    }
  }

  const terminal =
    order.status === 'DELIVERED' ||
    order.status === 'CANCELLED'

  return (
    <article className="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-sm">

      {/* Order header */}

      <div className="border-b border-gray-100 p-5">

        <div className="flex flex-wrap items-start justify-between gap-3">

          <div className="flex items-center gap-3">

            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-orange-50">

              <ShoppingBag
                size={24}
                className="text-orange-500"
              />

            </div>

            <div>

              <h3 className="font-bold text-gray-900">
                {order.restaurant_name || 'Restaurant'}
              </h3>

              {order.created_at && (
                <p className="mt-1 text-xs text-gray-500">

                  {new Date(
                    order.created_at
                  ).toLocaleString()}

                </p>
              )}

            </div>

          </div>

          <OrderStatusBadge status={order.status} />

        </div>

      </div>

      {/* Order items */}

      <div className="space-y-4 p-5">

        <div className="space-y-3">

          {order.items?.map((item) => (
            <div
              key={item.dish_id}
              className="flex justify-between gap-3 text-sm"
            >

              <span className="text-gray-700">

                {item.quantity} ×{' '}
                {item.dish_name ||
                  (item as { name?: string }).name ||
                  'Dish'}

              </span>

              <span className="shrink-0 font-semibold">
                ₹{item.subtotal}
              </span>

            </div>
          ))}

        </div>

        <div className="flex justify-between border-t border-gray-100 pt-4">

          <span className="font-medium text-gray-600">
            Order Total
          </span>

          <span className="text-lg font-bold text-gray-900">
            ₹{order.total_amount}
          </span>

        </div>

        {!terminal &&
          order.estimated_delivery_minutes != null && (

          <div className="flex items-center gap-2 text-sm text-orange-600">

            <Clock size={17} />

            Estimated delivery:{' '}
            {order.estimated_delivery_minutes} minutes

          </div>

        )}

        <button
          type="button"
          onClick={() => setExpanded(!expanded)}
          aria-expanded={expanded}
          className="flex w-full items-center justify-center gap-2 rounded-xl border border-gray-200 py-3 text-sm font-semibold text-gray-700 hover:bg-gray-50"
        >

          {expanded
            ? 'Hide Order Details'
            : 'View Order Details'}

          {expanded
            ? <ChevronUp size={18} />
            : <ChevronDown size={18} />}

        </button>

        {expanded && (
          <div className="space-y-4">

            {order.delivery_address && (
              <div className="flex items-start gap-3 rounded-xl bg-gray-50 p-4">

                <MapPin
                  size={20}
                  className="shrink-0 text-orange-500"
                />

                <div>

                  <p className="text-xs text-gray-500">
                    Delivery Address
                  </p>

                  <p className="mt-1 text-sm font-medium">
                    {order.delivery_address}
                  </p>

                </div>

              </div>
            )}

            <div className="rounded-xl bg-gray-50 p-4">

              <p className="text-xs text-gray-500">
                Order ID
              </p>

              <p className="mt-1 break-all font-mono text-xs text-gray-700">
                {order.order_id}
              </p>

            </div>

            <OrderTimeline order={order} />

          </div>
        )}

        {order.can_cancel && !terminal && (
          <div>

            {!confirmCancel ? (

              <button
                type="button"
                disabled={disabled}
                onClick={() => setConfirmCancel(true)}
                className="flex w-full items-center justify-center gap-2 rounded-xl border border-red-200 py-3 text-sm font-semibold text-red-600 hover:bg-red-50 disabled:opacity-50"
              >

                <XCircle size={18} />

                Cancel Order

              </button>

            ) : (

              <div className="rounded-xl border border-red-200 bg-red-50 p-4">

                <p className="text-sm font-semibold text-red-700">
                  Are you sure you want to cancel this order?
                </p>

                <p className="mt-2 text-xs text-red-600">
                  This action cannot be undone.
                </p>

                <div className="mt-4 grid grid-cols-2 gap-3">

                  <button
                    type="button"
                    disabled={cancelling}
                    onClick={() => setConfirmCancel(false)}
                    className="rounded-lg border border-gray-200 bg-white py-2 text-sm font-medium text-gray-700"
                  >
                    Keep Order
                  </button>

                  <button
                    type="button"
                    disabled={disabled}
                    onClick={() => void handleCancel()}
                    className="flex items-center justify-center gap-2 rounded-lg bg-red-500 py-2 text-sm font-semibold text-white disabled:opacity-50"
                  >

                    {cancelling ? (
                      <LoaderCircle
                        size={17}
                        className="animate-spin"
                      />
                    ) : (
                      'Yes, Cancel'
                    )}

                  </button>

                </div>

              </div>

            )}

          </div>
        )}

      </div>

    </article>
  )
}