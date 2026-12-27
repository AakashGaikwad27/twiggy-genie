import {
  Plus,
  Star,
  Clock,
  ShieldCheck,
  LoaderCircle,
  Bike,
} from 'lucide-react'

import type { Dish } from '../../types/restaurant'

interface Props {
  dish: Dish
  adding: boolean
  disabled: boolean
  onAdd: (dishId: string) => void
}

export default function DishCard({
  dish,
  adding,
  disabled,
  onAdd,
}: Props) {
  const canOrder =
    dish.can_order === true &&
    dish.compatible === true

  return (
    <article className="rounded-2xl border border-gray-200 bg-white p-5">

      <div className="flex items-start justify-between gap-4">

        <div>
          <div className="flex flex-wrap items-center gap-2">

            <span
              className={`rounded-md border px-2 py-1 text-xs font-semibold ${
                dish.veg_type === 'veg'
                  ? 'border-green-200 bg-green-50 text-green-700'
                  : dish.veg_type === 'egg'
                    ? 'border-yellow-200 bg-yellow-50 text-yellow-700'
                    : 'border-red-200 bg-red-50 text-red-700'
              }`}
            >
              {dish.veg_type === 'veg'
                ? 'VEG'
                : dish.veg_type === 'egg'
                  ? 'EGG'
                  : 'NON-VEG'}
            </span>

            {dish.jain_friendly && (
              <span className="rounded-md bg-green-100 px-2 py-1 text-xs font-medium text-green-700">
                Jain friendly
              </span>
            )}

          </div>

          <h3 className="mt-3 font-bold text-gray-900">
            {dish.name}
          </h3>
        </div>

        <p className="text-lg font-bold text-orange-600">
          ₹{dish.price}
        </p>

      </div>

      <div className="mt-4 flex flex-wrap gap-4 text-sm text-gray-500">

        <span className="flex items-center gap-1">
          <Star size={15} className="text-yellow-500" />
          {dish.rating}
        </span>

        <span className="flex items-center gap-1">
          <Clock size={15} />
          {dish.prep_minutes} min prep
        </span>

        <span>
          Spice: {dish.spice_level}/5
        </span>

      </div>

      {dish.eta_minutes != null && (
        <div className="mt-4 flex items-center gap-2 rounded-lg bg-orange-50 p-3 text-sm font-medium text-orange-700">

          <Bike size={18} />

          Estimated delivery: {dish.eta_minutes} min

        </div>
      )}

      <div className="mt-4 flex items-center gap-2 text-xs text-gray-500">

        <ShieldCheck size={16} />

        Listed allergens:{' '}
        {dish.allergens?.length
          ? dish.allergens.join(', ')
          : 'None listed'}

      </div>

      {dish.compatible === true && (
        <div className="mt-3 rounded-lg bg-green-50 p-2 text-xs font-medium text-green-700">
          Matches your saved food preferences
        </div>
      )}

      <button
        type="button"
        disabled={!canOrder || disabled || adding}
        onClick={() => onAdd(dish.dish_id)}
        className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl border border-orange-500 py-3 font-semibold text-orange-600 transition hover:bg-orange-50 disabled:opacity-50"
      >

        {adding ? (
          <LoaderCircle
            size={18}
            className="animate-spin"
          />
        ) : (
          <Plus size={18} />
        )}

        {!canOrder
          ? 'Unavailable'
          : adding
            ? 'Adding...'
            : 'Add to cart'}

      </button>

    </article>
  )
}