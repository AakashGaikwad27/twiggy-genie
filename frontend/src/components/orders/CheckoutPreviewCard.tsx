import {
  ShoppingBag,
  MapPin,
  Clock,
  ShieldCheck,
  AlertTriangle,
  Check,
  X,
} from 'lucide-react'

import type { CheckoutState } from '../../types'

interface CheckoutPreviewCardProps {
  checkout: CheckoutState
  disabled: boolean
  onConfirm: () => void
  onReject: () => void
}

export default function CheckoutPreviewCard({
  checkout,
  disabled,
  onConfirm,
  onReject,
}: CheckoutPreviewCardProps) {
  const { preview, stage } = checkout

  const extraConfirmation =
    stage === 'AWAITING_EXTRA_CONFIRMATION'

  return (
    <div className="mt-4 overflow-hidden rounded-2xl border border-orange-200 bg-white">

      <div className="border-b border-orange-100 bg-orange-50 p-5">

        <div className="flex items-center gap-3">

          <ShoppingBag
            size={28}
            className="text-orange-500"
          />

          <div>

            <h3 className="text-lg font-bold text-gray-900">
              Review Your Order
            </h3>

            <p className="text-sm text-orange-600">
              Confirmation required
            </p>

          </div>

        </div>

      </div>

      <div className="space-y-5 p-5">

        <div>

          <p className="text-xs text-gray-500">
            Restaurant
          </p>

          <p className="mt-1 font-semibold text-gray-900">
            {preview.restaurant_name}
          </p>

        </div>

        <div className="space-y-3 rounded-xl bg-gray-50 p-4">

          {preview.items.map((item) => (
            <div
              key={item.dish_id}
              className="flex justify-between gap-4 text-sm"
            >

              <span className="text-gray-700">
                {item.quantity} × {item.name}
              </span>

              <span className="shrink-0 font-semibold">
                ₹{item.subtotal}
              </span>

            </div>
          ))}

        </div>

        <div className="flex items-start gap-3">

          <MapPin
            size={20}
            className="shrink-0 text-orange-500"
          />

          <div>

            <p className="text-xs text-gray-500">
              Delivery address
            </p>

            <p className="text-sm font-medium">
              {preview.delivery_address}
            </p>

          </div>

        </div>

        <div className="flex items-center gap-3">

          <Clock
            size={20}
            className="text-orange-500"
          />

          <span className="text-sm font-medium">
            Estimated delivery:{' '}
            {preview.estimated_delivery_minutes} minutes
          </span>

        </div>

        <div className="space-y-3 border-t border-gray-100 pt-4 text-sm">

          <div className="flex justify-between text-gray-600">

            <span>Subtotal</span>

            <span>₹{preview.subtotal}</span>

          </div>

          <div className="flex justify-between text-gray-600">

            <span>Delivery fee</span>

            <span>₹{preview.delivery_fee}</span>

          </div>

          <div className="flex justify-between text-gray-600">

            <span>Taxes</span>

            <span>₹{preview.taxes}</span>

          </div>

          <div className="flex justify-between border-t border-gray-100 pt-3 text-lg font-bold">

            <span>Total</span>

            <span>₹{preview.total_amount}</span>

          </div>

          <div className="flex justify-between text-green-600">

            <span>Remaining budget</span>

            <span>₹{preview.remaining_budget}</span>

          </div>

        </div>

        <div className="flex items-start gap-2 rounded-xl bg-green-50 p-3 text-xs text-green-700">

          <ShieldCheck
            size={18}
            className="shrink-0"
          />

          Order eligibility will be checked again
          before placement.

        </div>

        {preview.requires_extra_confirmation && (
          <div className="flex items-start gap-2 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-700">

            <AlertTriangle
              size={20}
              className="shrink-0"
            />

            <div>

              <p className="font-semibold">
                High-value order
              </p>

              <p className="mt-1 text-xs">
                {extraConfirmation
                  ? 'Please confirm again to place this order.'
                  : 'This order requires two separate confirmations.'}
              </p>

            </div>

          </div>
        )}

        <p className="text-xs text-gray-500">
          Preview expires at{' '}
          {new Date(
            preview.expires_at
          ).toLocaleTimeString()}
        </p>

        <div className="grid grid-cols-2 gap-3">

          <button
            type="button"
            disabled={disabled}
            onClick={onReject}
            className="flex items-center justify-center gap-2 rounded-xl border border-gray-200 px-3 py-3 text-sm font-semibold text-gray-600 hover:bg-gray-50 disabled:opacity-50"
          >

            <X size={17} />

            Reject

          </button>

          <button
            type="button"
            disabled={disabled}
            onClick={onConfirm}
            className="flex items-center justify-center gap-2 rounded-xl bg-orange-500 px-3 py-3 text-sm font-semibold text-white hover:bg-orange-600 disabled:opacity-50"
          >

            <Check size={17} />

            {extraConfirmation
              ? 'Confirm Again'
              : 'Confirm Order'}

          </button>

        </div>

      </div>

    </div>
  )
}