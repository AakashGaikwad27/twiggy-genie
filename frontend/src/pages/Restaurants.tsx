import { useEffect, useRef, useState } from 'react'

import {
  Search,
  SlidersHorizontal,
  LoaderCircle,
  ArrowLeft,
  UtensilsCrossed,
  RefreshCw,
} from 'lucide-react'

import { restaurantApi } from '../api/restaurants'

import RestaurantCard from '../components/restaurants/RestaurantCard'
import DishCard from '../components/restaurants/DishCard'

import useAuth from '../hooks/useAuth'
import { getErrorMessage } from '../utils/error'

import type {
  Restaurant,
  RestaurantMenuResponse,
} from '../types/restaurant'

interface RestaurantsProps {
  onAddToCart: (
    dishId: string,
    quantity?: number
  ) => Promise<boolean>

  cartBusy: boolean
}

export default function Restaurants({
  onAddToCart,
  cartBusy,
}: RestaurantsProps) {
  const { user } = useAuth()

  const [restaurants, setRestaurants] =
    useState<Restaurant[]>([])

  const [menu, setMenu] =
    useState<RestaurantMenuResponse | null>(null)

  const [query, setQuery] = useState('')
  const [cuisine, setCuisine] = useState('')
  const [maxPrice, setMaxPrice] =
    useState(user?.budget ?? 500)

  const [minRating, setMinRating] = useState(0)
  const [maxEta, setMaxEta] = useState(0)
  const [minSpice, setMinSpice] = useState(0)

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [addingDish, setAddingDish] =
    useState<string | null>(null)

  const addingRef = useRef(false)
  const requestRef = useRef(0)

  useEffect(() => {
    let active = true

    const requestId = ++requestRef.current

    restaurantApi
      .search({ limit: 20 })
      .then((response) => {
        if (
          active &&
          requestId === requestRef.current
        ) {
          setRestaurants(response.restaurants)
        }
      })
      .catch((err) => {
        if (
          active &&
          requestId === requestRef.current
        ) {
          setError(getErrorMessage(err))
        }
      })
      .finally(() => {
        if (
          active &&
          requestId === requestRef.current
        ) {
          setLoading(false)
        }
      })

    return () => {
      active = false
    }
  }, [])

  const searchRestaurants = async () => {
    const requestId = ++requestRef.current

    setLoading(true)
    setError('')
    setMenu(null)

    try {
      const response = await restaurantApi.search({
        query: query.trim() || undefined,
        cuisine: cuisine.trim() || undefined,
        max_price: maxPrice,
        min_rating: minRating,
        max_eta: maxEta || undefined,
        min_spice: minSpice,
        limit: 20,
      })

      if (requestId === requestRef.current) {
        setRestaurants(response.restaurants)
      }
    } catch (err) {
      if (requestId === requestRef.current) {
        setError(getErrorMessage(err))
      }
    } finally {
      if (requestId === requestRef.current) {
        setLoading(false)
      }
    }
  }

  const openMenu = async (
    restaurantId: string
  ) => {
    const requestId = ++requestRef.current

    setLoading(true)
    setError('')

    try {
      const response =
        await restaurantApi.getMenu(restaurantId)

      if (requestId === requestRef.current) {
        setMenu(response)
      }
    } catch (err) {
      if (requestId === requestRef.current) {
        setError(getErrorMessage(err))
      }
    } finally {
      if (requestId === requestRef.current) {
        setLoading(false)
      }
    }
  }

  const addDish = async (dishId: string) => {
    if (addingRef.current || cartBusy) return

    addingRef.current = true
    setAddingDish(dishId)

    try {
      await onAddToCart(dishId, 1)
    } finally {
      addingRef.current = false
      setAddingDish(null)
    }
  }

  const inputClass =
    'w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none focus:border-orange-500'

  return (
    <div className="mx-auto max-w-7xl p-5 sm:p-8">

      {menu ? (
        <div>

          <button
            type="button"
            onClick={() => {
              requestRef.current += 1
              setMenu(null)
              setLoading(false)
              setError('')
            }}
            className="mb-6 flex items-center gap-2 font-medium text-orange-600"
          >
            <ArrowLeft size={20} />

            Back to restaurants
          </button>

          <div className="rounded-3xl bg-orange-500 p-8 text-white">

            <UtensilsCrossed size={40} />

            <h1 className="mt-4 text-3xl font-bold">
              {menu.restaurant_name}
            </h1>

            <p className="mt-2 text-orange-100">
              {menu.cuisine}
            </p>

            <p className="mt-3 text-sm">
              {menu.returned_dishes} matching dishes
            </p>

            {!menu.is_open && (
              <p className="mt-4 rounded-lg bg-white/20 p-3 text-sm">
                This restaurant is currently closed.
              </p>
            )}

          </div>

          <h2 className="mb-5 mt-8 text-xl font-bold">
            Menu matching your preferences
          </h2>

          {menu.menu.length === 0 ? (
            <p className="rounded-2xl bg-white p-8 text-center text-gray-500">
              No compatible dishes found.
            </p>
          ) : (
            <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-2 2xl:grid-cols-3">

              {menu.menu.map((dish) => (
                <DishCard
                  key={dish.dish_id}
                  dish={dish}
                  adding={
                    addingDish === dish.dish_id
                  }
                  disabled={
                    addingDish !== null ||
                    cartBusy ||
                    !menu.is_open
                  }
                  onAdd={(id) => void addDish(id)}
                />
              ))}

            </div>
          )}

        </div>
      ) : (
        <>

          <h1 className="text-3xl font-bold text-gray-900">
            Explore Restaurants
          </h1>

          <p className="mt-2 text-gray-500">
            Discover food in {user?.city} that matches
            your dietary preferences and budget.
          </p>

          <form
            onSubmit={(event) => {
              event.preventDefault()
              void searchRestaurants()
            }}
            className="mt-7 rounded-2xl border border-gray-200 bg-white p-5"
          >

            <div className="flex flex-col gap-3 sm:flex-row">

              <div className="relative flex-1">

                <Search
                  size={20}
                  className="absolute left-4 top-3.5 text-gray-400"
                />

                <input
                  value={query}
                  onChange={(e) =>
                    setQuery(e.target.value)
                  }
                  placeholder="Search restaurants or dishes..."
                  className={`${inputClass} pl-12`}
                />

              </div>

              <button
                type="submit"
                disabled={loading}
                className="rounded-xl bg-orange-500 px-7 py-3 font-semibold text-white hover:bg-orange-600 disabled:opacity-50"
              >
                Search
              </button>

            </div>

            <div className="mt-5 flex items-center gap-2 text-sm font-semibold text-gray-700">

              <SlidersHorizontal size={18} />

              Filters

            </div>

            <div className="mt-4 grid gap-4 sm:grid-cols-2 2xl:grid-cols-5">

              <label className="text-sm text-gray-600">

                Cuisine

                <input
                  value={cuisine}
                  onChange={(e) =>
                    setCuisine(e.target.value)
                  }
                  placeholder="Any cuisine"
                  className={`${inputClass} mt-2`}
                />

              </label>

              <label className="text-sm text-gray-600">

                Maximum price

                <input
                  type="number"
                  min={1}
                  max={user?.budget ?? 500}
                  value={maxPrice}
                  onChange={(e) =>
                    setMaxPrice(Number(e.target.value))
                  }
                  required
                  className={`${inputClass} mt-2`}
                />

              </label>

              <label className="text-sm text-gray-600">

                Minimum rating

                <select
                  value={minRating}
                  onChange={(e) =>
                    setMinRating(Number(e.target.value))
                  }
                  className={`${inputClass} mt-2`}
                >
                  <option value={0}>Any rating</option>
                  <option value={3}>3.0+</option>
                  <option value={4}>4.0+</option>
                  <option value={4.5}>4.5+</option>
                </select>

              </label>

              <label className="text-sm text-gray-600">

                Delivery time

                <select
                  value={maxEta}
                  onChange={(e) =>
                    setMaxEta(Number(e.target.value))
                  }
                  className={`${inputClass} mt-2`}
                >
                  <option value={0}>Any time</option>
                  <option value={30}>Under 30 min</option>
                  <option value={45}>Under 45 min</option>
                  <option value={60}>Under 60 min</option>
                </select>

              </label>

              <label className="text-sm text-gray-600">

                Minimum spice

                <select
                  value={minSpice}
                  onChange={(e) =>
                    setMinSpice(Number(e.target.value))
                  }
                  className={`${inputClass} mt-2`}
                >
                  <option value={0}>Any spice level</option>
                  <option value={2}>2+</option>
                  <option value={3}>3+</option>
                  <option value={4}>4+</option>
                  <option value={5}>5</option>
                </select>

              </label>

            </div>

          </form>

          {!loading && !error && (
            <>

              <p className="my-6 text-sm text-gray-500">
                {restaurants.length} restaurants found
              </p>

              {restaurants.length === 0 ? (
                <div className="rounded-2xl bg-white p-12 text-center">

                  <UtensilsCrossed
                    size={40}
                    className="mx-auto text-orange-300"
                  />

                  <h3 className="mt-4 font-semibold">
                    No matching restaurants
                  </h3>

                  <p className="mt-2 text-sm text-gray-500">
                    Try changing your search or filters.
                  </p>

                </div>
              ) : (
                <div className="grid gap-5 sm:grid-cols-2 2xl:grid-cols-3">

                  {restaurants.map((restaurant) => (
                    <RestaurantCard
                      key={restaurant.restaurant_id}
                      restaurant={restaurant}
                      onSelect={(id) =>
                        void openMenu(id)
                      }
                    />
                  ))}

                </div>
              )}

            </>
          )}

        </>
      )}

      {loading && (
        <div className="flex justify-center py-20">

          <LoaderCircle
            size={36}
            className="animate-spin text-orange-500"
          />

        </div>
      )}

      {error && (
        <div className="mt-6 rounded-2xl border border-red-200 bg-red-50 p-6 text-center">

          <p className="text-red-700">
            {error}
          </p>

          <button
            type="button"
            onClick={() =>
              void searchRestaurants()
            }
            className="mx-auto mt-4 flex items-center gap-2 text-sm font-semibold text-red-700"
          >

            <RefreshCw size={16} />

            Return to search

          </button>

        </div>
      )}

    </div>
  )
}