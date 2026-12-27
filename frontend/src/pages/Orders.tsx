import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from 'react'

import {
  ShoppingBag,
  RefreshCw,
  LoaderCircle,
  AlertTriangle,
} from 'lucide-react'

import { toast } from 'sonner'

import { orderApi } from '../api/orders'
import { getErrorMessage } from '../utils/error'

import OrderCard from '../components/orders/OrderCard'

import type { Order } from '../types'

type OrderFilter =
  | 'all'
  | 'active'
  | 'delivered'
  | 'cancelled'

const PAGE_SIZE = 20

const REFRESH_INTERVAL = 5000

export default function Orders() {
  const [orders, setOrders] = useState<Order[]>([])

  const [loading, setLoading] = useState(true)

  const [refreshing, setRefreshing] =
    useState(false)

  const [cancellingId, setCancellingId] =
    useState<string | null>(null)

  const [error, setError] = useState('')

  const [filter, setFilter] =
    useState<OrderFilter>('all')

  const [total, setTotal] = useState(0)

  const [hasMore, setHasMore] = useState(false)

  const [visibleLimit, setVisibleLimit] =
    useState(PAGE_SIZE)

  const requestRef = useRef(0)

  const busyRef = useRef(false)

  const fetchOrders = useCallback(
    async (limit: number) => {
      const requestId = ++requestRef.current

      try {
        const response =
          await orderApi.getOrders(limit, 0)

        if (requestId !== requestRef.current) {
          return false
        }

        setOrders(response.orders)
        setTotal(response.total)
        setHasMore(response.has_more)
        setError('')

        return true

      } catch (err) {
        if (requestId === requestRef.current) {
          setError(getErrorMessage(err))
        }

        return false

      } finally {
        if (requestId === requestRef.current) {
          setLoading(false)
          setRefreshing(false)
        }
      }
    },
    []
  )

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void fetchOrders(visibleLimit)
    }, 0)

    return () => {
      window.clearTimeout(timer)

      requestRef.current += 1
    }
  }, [fetchOrders, visibleLimit])

  const hasActiveOrders = orders.some(
    (order) =>
      order.status !== 'DELIVERED' &&
      order.status !== 'CANCELLED'
  )

  useEffect(() => {
    if (!hasActiveOrders) return

    const interval = window.setInterval(() => {
      if (
        !busyRef.current &&
        document.visibilityState === 'visible'
      ) {
        void fetchOrders(visibleLimit)
      }
    }, REFRESH_INTERVAL)

    return () => {
      window.clearInterval(interval)
    }
  }, [
    fetchOrders,
    hasActiveOrders,
    visibleLimit,
  ])

  const handleRefresh = async () => {
    if (busyRef.current) return

    setRefreshing(true)

    await fetchOrders(visibleLimit)
  }

  const handleCancel = async (
    orderId: string
  ): Promise<boolean> => {
    if (busyRef.current) return false

    busyRef.current = true

    requestRef.current += 1

    setCancellingId(orderId)

    try {
      const response =
        await orderApi.cancelOrder(orderId)

      setOrders((previous) =>
        previous.map((order) =>
          order.order_id === orderId
            ? {
                ...order,
                status: response.status,
                can_cancel: false,
                cancelled_at: response.cancelled_at,
              }
            : order
        )
      )

      toast.success(response.message)

      await fetchOrders(visibleLimit)

      return true

    } catch (err) {
      toast.error(getErrorMessage(err))

      await fetchOrders(visibleLimit)

      return false

    } finally {
      busyRef.current = false

      setCancellingId(null)
    }
  }

  const filteredOrders = orders.filter((order) => {
    if (filter === 'all') return true

    if (filter === 'active') {
      return (
        order.status !== 'DELIVERED' &&
        order.status !== 'CANCELLED'
      )
    }

    if (filter === 'delivered') {
      return order.status === 'DELIVERED'
    }

    return order.status === 'CANCELLED'
  })

  const filters: {
    value: OrderFilter
    label: string
  }[] = [
    { value: 'all', label: 'All Orders' },
    { value: 'active', label: 'Active' },
    { value: 'delivered', label: 'Delivered' },
    { value: 'cancelled', label: 'Cancelled' },
  ]

  return (
    <section className="h-full overflow-y-auto bg-gray-50">

      <div className="mx-auto max-w-5xl p-5 md:p-8">

        {/* Page header */}

        <div className="flex flex-wrap items-center justify-between gap-4">

          <div>

            <h1 className="text-3xl font-bold text-gray-900">
              My Orders
            </h1>

            <p className="mt-2 text-sm text-gray-500">
              View your order history and track deliveries.
            </p>

          </div>

          <button
            type="button"
            disabled={
              loading ||
              refreshing ||
              Boolean(cancellingId)
            }
            onClick={() => void handleRefresh()}
            className="flex items-center gap-2 rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm font-medium text-gray-700 hover:bg-gray-100 disabled:opacity-50"
          >

            <RefreshCw
              size={17}
              className={
                refreshing ? 'animate-spin' : ''
              }
            />

            Refresh

          </button>

        </div>

        {/* Summary */}

        <div className="mt-7 rounded-2xl border border-orange-100 bg-orange-50 p-5">

          <div className="flex items-center gap-4">

            <ShoppingBag
              size={32}
              className="text-orange-500"
            />

            <div>

              <p className="text-sm text-orange-700">
                Total Orders
              </p>

              <p className="text-3xl font-bold text-orange-600">
                {total}
              </p>

            </div>

          </div>

          {hasActiveOrders && (
            <div className="mt-4 flex items-center gap-2 text-xs font-medium text-green-700">

              <span className="h-2 w-2 animate-pulse rounded-full bg-green-500" />

              Live tracking enabled · Refreshes every 5 seconds

            </div>
          )}

        </div>

        {/* Filters */}

        <div className="my-6 flex flex-wrap gap-2">

          {filters.map((item) => (
            <button
              key={item.value}
              type="button"
              onClick={() => setFilter(item.value)}
              className={`rounded-xl px-4 py-2.5 text-sm font-semibold ${
                filter === item.value
                  ? 'bg-orange-500 text-white'
                  : 'border border-gray-200 bg-white text-gray-600 hover:bg-gray-100'
              }`}
            >
              {item.label}
            </button>
          ))}

        </div>

        {/* Error state */}

        {error && (
          <div className="mb-5 flex items-start gap-3 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-600">

            <AlertTriangle
              size={20}
              className="shrink-0"
            />

            {error}

          </div>
        )}

        {/* Loading and empty states */}

        {loading ? (

          <div className="flex justify-center py-20">

            <LoaderCircle
              size={36}
              className="animate-spin text-orange-500"
            />

          </div>

        ) : filteredOrders.length === 0 ? (

          <div className="rounded-2xl border border-gray-200 bg-white p-12 text-center">

            <ShoppingBag
              size={55}
              className="mx-auto text-orange-200"
            />

            <h2 className="mt-5 text-lg font-bold text-gray-800">
              No orders to display
            </h2>

            <p className="mt-2 text-sm text-gray-500">
              {filter === 'all'
                ? 'Your placed orders will appear here.'
                : 'No loaded orders match this filter.'}
            </p>

          </div>

        ) : (

          <div className="grid gap-5 lg:grid-cols-2">

            {filteredOrders.map((order) => (
              <OrderCard
                key={order.order_id}
                order={order}
                cancelling={
                  cancellingId === order.order_id
                }
                disabled={
                  Boolean(cancellingId) ||
                  Boolean(error)
                }
                onCancel={handleCancel}
              />
            ))}

          </div>

        )}

        {hasMore && visibleLimit < 100 && (
          <div className="mt-7 text-center">

            <button
              type="button"
              disabled={
                loading ||
                refreshing ||
                Boolean(cancellingId)
              }
              onClick={() =>
                setVisibleLimit((previous) =>
                  Math.min(previous + PAGE_SIZE, 100)
                )
              }
              className="rounded-xl border border-orange-200 bg-white px-6 py-3 text-sm font-semibold text-orange-600 hover:bg-orange-50 disabled:opacity-50"
            >
              Load More Orders
            </button>

          </div>
        )}

        {hasMore && visibleLimit >= 100 && (
          <p className="mt-6 text-center text-xs text-gray-500">
            Showing the latest 100 orders.
          </p>
        )}

      </div>

    </section>
  )
}