import {
  ShoppingBag,
  CheckCircle2,
  ChefHat,
  Bike,
  PackageCheck,
  XCircle,
} from 'lucide-react'

import type { OrderStatus } from '../../types'

interface OrderStatusBadgeProps {
  status: OrderStatus
}

const statusConfig = {
  PLACED: {
    label: 'Order Placed',
    icon: ShoppingBag,
    style: 'bg-blue-50 text-blue-700',
  },

  ACCEPTED: {
    label: 'Accepted',
    icon: CheckCircle2,
    style: 'bg-indigo-50 text-indigo-700',
  },

  PREPARING: {
    label: 'Preparing',
    icon: ChefHat,
    style: 'bg-amber-50 text-amber-700',
  },

  OUT_FOR_DELIVERY: {
    label: 'Out for Delivery',
    icon: Bike,
    style: 'bg-orange-50 text-orange-700',
  },

  DELIVERED: {
    label: 'Delivered',
    icon: PackageCheck,
    style: 'bg-green-50 text-green-700',
  },

  CANCELLED: {
    label: 'Cancelled',
    icon: XCircle,
    style: 'bg-red-50 text-red-700',
  },
}

export default function OrderStatusBadge({
  status,
}: OrderStatusBadgeProps) {
  const config = statusConfig[status]

  if (!config) {
    return (
      <span className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-600">
        Unknown status
      </span>
    )
  }

  const Icon = config.icon

  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-xs font-semibold ${config.style}`}
    >
      <Icon size={15} />

      {config.label}
    </span>
  )
}