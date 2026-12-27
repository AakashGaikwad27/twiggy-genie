import {
  ShoppingBag,
  CheckCircle2,
  ChefHat,
  Bike,
  PackageCheck,
  XCircle,
} from 'lucide-react'

import type { Order } from '../../types'

interface OrderTimelineProps {
  order: Order
}

const stages = [
  {
    status: 'PLACED',
    title: 'Order Placed',
    description: 'Your order has been received.',
    icon: ShoppingBag,
  },

  {
    status: 'ACCEPTED',
    title: 'Order Accepted',
    description: 'The restaurant accepted your order.',
    icon: CheckCircle2,
  },

  {
    status: 'PREPARING',
    title: 'Preparing Food',
    description: 'Your food is being prepared.',
    icon: ChefHat,
  },

  {
    status: 'OUT_FOR_DELIVERY',
    title: 'Out for Delivery',
    description: 'Your food is on its way.',
    icon: Bike,
  },

  {
    status: 'DELIVERED',
    title: 'Delivered',
    description: 'Your order has been delivered.',
    icon: PackageCheck,
  },
] as const

export default function OrderTimeline({
  order,
}: OrderTimelineProps) {
  const cancelled = order.status === 'CANCELLED'

  const currentIndex = stages.findIndex(
    (stage) => stage.status === order.status
  )

  return (
    <div className="rounded-2xl border border-gray-100 bg-gray-50 p-5">

      <h3 className="mb-5 font-bold text-gray-900">
        Order Timeline
      </h3>

      {stages.map((stage, index) => {
        const Icon = stage.icon

        const timelineStage = order.timeline?.find(
          (item) => item.status === stage.status
        )

        const completed =
          order.status === 'DELIVERED' ||
          (
            cancelled
              ? Boolean(timelineStage?.completed)
              : index <= currentIndex
          )

        const active =
          !cancelled &&
          order.status === stage.status

        return (
          <div
            key={stage.status}
            className="relative flex gap-4"
          >

            {index < stages.length - 1 && (
              <div
                className={`absolute left-5 top-10 h-full w-0.5 ${
                  completed &&
                  (
                    order.status === 'DELIVERED' ||
                    index < currentIndex
                  )
                    ? 'bg-green-300'
                    : 'bg-gray-200'
                }`}
              />
            )}

            <div
              className={`relative z-10 flex h-10 w-10 shrink-0 items-center justify-center rounded-full ${
                active
                  ? 'bg-orange-500 text-white ring-4 ring-orange-100'
                  : completed
                    ? 'bg-green-100 text-green-600'
                    : 'bg-gray-200 text-gray-400'
              }`}
            >
              <Icon size={19} />
            </div>

            <div className="min-w-0 pb-7">

              <h4
                className={`text-sm font-semibold ${
                  active
                    ? 'text-orange-600'
                    : completed
                      ? 'text-gray-900'
                      : 'text-gray-400'
                }`}
              >
                {stage.title}
              </h4>

              <p className="mt-1 text-xs text-gray-500">
                {completed
                  ? stage.description
                  : 'Pending'}
              </p>

              {active &&
                order.status !== 'DELIVERED' && (
                  <span className="mt-2 inline-flex items-center gap-1.5 rounded-full bg-orange-100 px-2 py-1 text-xs font-medium text-orange-600">

                    <span className="h-2 w-2 animate-pulse rounded-full bg-orange-500" />

                    In progress

                  </span>
                )}

            </div>

          </div>
        )
      })}

      {cancelled && (
        <div className="flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4">

          <XCircle
            size={23}
            className="shrink-0 text-red-500"
          />

          <div>

            <p className="font-semibold text-red-700">
              Order Cancelled
            </p>

            <p className="mt-1 text-xs text-red-600">
              This order will not be delivered.
            </p>

          </div>

        </div>
      )}

      <p className="mt-2 text-xs text-gray-400">
        Delivery progress is simulated for demonstration.
      </p>

    </div>
  )
}