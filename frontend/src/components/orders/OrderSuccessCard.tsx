import {
  CheckCircle2,
  ShoppingBag,
  MapPin,
  Clock,
  Receipt,
  Copy,
} from 'lucide-react'

import { toast } from 'sonner'

import type { Order, OrderItem } from '../../types'

interface OrderSuccessCardProps {
  order: Order
}

type DisplayOrderItem = OrderItem & {
  name?: string
}

export default function OrderSuccessCard({
  order,
}: OrderSuccessCardProps) {
  const copyOrderId = async () => {
    try {
      await navigator.clipboard.writeText(
        order.order_id
      )

      toast.success('Order ID copied')
    } catch {
      toast.error('Could not copy order ID')
    }
  }

  const getDishName = (item: DisplayOrderItem) => {
    return (
      item.dish_name ||
      item.name ||
      'Dish'
    )
  }

  return (
    <div className="mt-4 overflow-hidden rounded-2xl border border-green-200 bg-white">

      <div className="bg-green-50 p-5 text-center">

        <CheckCircle2
          size={46}
          className="mx-auto text-green-600"
        />

        <h3 className="mt-3 text-xl font-bold text-green-700">
          Order Placed Successfully!
        </h3>

        <p className="mt-2 text-sm text-green-600">
          Your order has been confirmed.
        </p>

      </div>

      <div className="space-y-4 p-5">

        {order.restaurant_name && (
          <div className="flex items-center gap-3">

            <ShoppingBag
              size={20}
              className="shrink-0 text-orange-500"
            />

            <div>
              <p className="text-xs text-gray-500">
                Restaurant
              </p>

              <p className="font-semibold text-gray-900">
                {order.restaurant_name}
              </p>
            </div>

          </div>
        )}

        {order.delivery_address && (
          <div className="flex items-start gap-3">

            <MapPin
              size={20}
              className="shrink-0 text-orange-500"
            />

            <div>
              <p className="text-xs text-gray-500">
                Delivery address
              </p>

              <p className="font-medium text-gray-800">
                {order.delivery_address}
              </p>
            </div>

          </div>
        )}

        {order.estimated_delivery_minutes != null && (
          <div className="flex items-center gap-3">

            <Clock
              size={20}
              className="shrink-0 text-orange-500"
            />

            <div>
              <p className="text-xs text-gray-500">
                Estimated delivery
              </p>

              <p className="font-semibold text-gray-900">
                {order.estimated_delivery_minutes} minutes
              </p>
            </div>

          </div>
        )}

        {order.items && order.items.length > 0 && (
          <div className="rounded-xl bg-gray-50 p-3">

            <h4 className="mb-3 text-sm font-semibold">
              Ordered items
            </h4>

            {order.items.map((item) => (
              <div
                key={item.dish_id}
                className="mb-2 flex justify-between gap-3 text-sm"
              >

                <span className="text-gray-700">
                  {item.quantity} × {getDishName(item)}
                </span>

                <span className="shrink-0 font-medium">
                  ₹{item.subtotal}
                </span>

              </div>
            ))}

          </div>
        )}

        <div className="flex items-center justify-between border-t border-gray-100 pt-4">

          <div className="flex items-center gap-2 text-gray-600">

            <Receipt size={19} />

            Total amount

          </div>

          <span className="text-xl font-bold text-gray-900">
            ₹{order.total_amount}
          </span>

        </div>

        <div className="rounded-xl bg-gray-50 p-3">

          <p className="text-xs font-medium text-gray-500">
            Order ID
          </p>

          <div className="mt-2 flex items-center justify-between gap-3">

            <span className="break-all font-mono text-xs text-gray-700">
              {order.order_id}
            </span>

            <button
              type="button"
              onClick={() => void copyOrderId()}
              aria-label="Copy order ID"
              className="shrink-0 rounded-lg p-2 text-gray-500 hover:bg-gray-200"
            >
              <Copy size={16} />
            </button>

          </div>

        </div>

        <div className="rounded-xl bg-orange-50 p-3 text-center">

          <p className="text-xs text-orange-700">
            To track your latest order, ask Genie:
          </p>

          <p className="mt-1 text-sm font-semibold text-orange-600">
            "Track my order"
          </p>

        </div>

      </div>

    </div>
  )
}