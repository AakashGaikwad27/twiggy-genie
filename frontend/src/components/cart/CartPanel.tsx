import {
  ShoppingCart,
  Trash2,
  RefreshCw,
  LoaderCircle,
  AlertTriangle,
  ArrowRight,
} from 'lucide-react'

import CartItem from './CartItem'

import type { Cart } from '../../types'

interface CartPanelProps {
  cart: Cart | null
  loading: boolean
  updating: boolean
  error: string

  onRefresh: () => void
  onIncrease: (dishId: string) => void
  onDecrease: (dishId: string) => void
  onRemove: (dishId: string) => void
  onClear: () => void
  onCheckout: () => void
}

export default function CartPanel({
  cart,
  loading,
  updating,
  error,
  onRefresh,
  onIncrease,
  onDecrease,
  onRemove,
  onClear,
  onCheckout,
}: CartPanelProps) {
  const disabled = loading || updating

  const budgetPercentage =
    cart && cart.budget > 0
      ? Math.min(
          100,
          (cart.total_amount / cart.budget) * 100
        )
      : 0

  return (
    <aside className="flex h-full min-h-0 w-full shrink-0 flex-col border-l border-gray-200 bg-white xl:w-80">

      {/* Cart header */}

      <div className="flex items-center justify-between border-b border-gray-100 p-5">

        <div className="flex items-center gap-2">

          <ShoppingCart
            size={22}
            className="text-orange-500"
          />

          <h2 className="text-lg font-bold">
            Your Cart
          </h2>

          <span className="rounded-full bg-orange-100 px-2 py-1 text-xs font-bold text-orange-600">
            {cart?.total_quantity ?? 0}
          </span>

        </div>

        <button
          type="button"
          aria-label="Refresh cart"
          disabled={disabled}
          onClick={onRefresh}
          className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 disabled:opacity-40"
        >

          <RefreshCw
            size={18}
            className={loading ? 'animate-spin' : ''}
          />

        </button>

      </div>

      {/* Cart contents */}

      <div className="min-h-0 flex-1 overflow-y-auto p-4">

        {error && (
          <div className="mb-4 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-600">

            {error}

          </div>
        )}

        {loading && !cart ? (
          <div className="flex justify-center py-16">

            <LoaderCircle
              size={30}
              className="animate-spin text-orange-500"
            />

          </div>
        ) : !cart || cart.items.length === 0 ? (
          <div className="py-16 text-center">

            <div className="mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-orange-50">

              <ShoppingCart
                size={35}
                className="text-orange-300"
              />

            </div>

            <h3 className="mt-5 font-semibold text-gray-800">
              Your cart is empty
            </h3>

            <p className="mt-2 text-sm text-gray-500">
              Discover delicious food or ask Genie
              to help you order.
            </p>

          </div>
        ) : (
          <>

            <div className="mb-4 flex items-center justify-between gap-2">

              <p className="text-sm font-semibold text-gray-700">
                {cart.restaurant_name}
              </p>

              <button
                type="button"
                disabled={disabled}
                onClick={onClear}
                className="flex shrink-0 items-center gap-1 text-xs font-medium text-red-500 disabled:opacity-40"
              >

                <Trash2 size={14} />

                Clear

              </button>

            </div>

            <div className="space-y-3">

              {cart.items.map((item) => (
                <CartItem
                  key={item.dish_id}
                  item={item}
                  disabled={disabled}
                  onIncrease={onIncrease}
                  onDecrease={onDecrease}
                  onRemove={onRemove}
                />
              ))}

            </div>

            {cart.warnings.length > 0 && (
              <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-3">

                <div className="flex items-center gap-2 font-semibold text-amber-700">

                  <AlertTriangle size={17} />

                  Cart warnings

                </div>

                {cart.warnings.map((warning, index) => (
                  <p
                    key={index}
                    className="mt-2 text-xs text-amber-700"
                  >
                    {warning}
                  </p>
                ))}

              </div>
            )}

          </>
        )}

      </div>

      {/* Budget and checkout */}

      {cart && (
        <div className="border-t border-gray-200 bg-white p-5">

          <div className="space-y-3 text-sm">

            <div className="flex justify-between text-gray-500">

              <span>Your budget</span>

              <span>₹{cart.budget}</span>

            </div>

            <div className="h-2 overflow-hidden rounded-full bg-gray-100">

              <div
                className={`h-full rounded-full transition-all ${
                  cart.remaining_budget < 0
                    ? 'bg-red-500'
                    : 'bg-orange-500'
                }`}
                style={{
                  width: `${budgetPercentage}%`,
                }}
              />

            </div>

            <div className="flex justify-between text-gray-500">

              <span>Remaining budget</span>

              <span
                className={
                  cart.remaining_budget < 0
                    ? 'font-semibold text-red-600'
                    : 'font-semibold text-green-600'
                }
              >
                ₹{cart.remaining_budget}
              </span>

            </div>

            <div className="flex justify-between border-t border-gray-100 pt-4 text-lg font-bold text-gray-900">

              <span>Total</span>

              <span>₹{cart.total_amount}</span>

            </div>

          </div>

          <button
            type="button"
            disabled={
              disabled ||
              !cart.can_checkout ||
              cart.items.length === 0 ||
              Boolean(error)
            }
            onClick={onCheckout}
            className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-orange-500 px-4 py-3 font-semibold text-white hover:bg-orange-600 disabled:cursor-not-allowed disabled:opacity-50"
          >

            {updating ? (
              <LoaderCircle
                size={18}
                className="animate-spin"
              />
            ) : (
              <>
                Proceed to Checkout

                <ArrowRight size={18} />
              </>
            )}

          </button>

          <p className="mt-3 text-center text-xs text-gray-400">
            Genie will ask for confirmation before
            placing your order.
          </p>

        </div>
      )}

    </aside>
  )
}