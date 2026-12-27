import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from 'react'

import { toast } from 'sonner'

import { cartApi } from '../api/cart'
import { getErrorMessage } from '../utils/error'

import type { Cart } from '../types'

export default function useCart() {
  const [cart, setCart] =
    useState<Cart | null>(null)

  const [loading, setLoading] = useState(true)
  const [updating, setUpdating] = useState(false)
  const [error, setError] = useState('')

  const busyRef = useRef(false)
  const requestRef = useRef(0)

  const refreshCart = useCallback(async () => {
    if (busyRef.current) return

    const requestId = ++requestRef.current

    setLoading(true)
    setError('')

    try {
      const response = await cartApi.getCart()

      if (requestId === requestRef.current) {
        setCart(response)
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
  }, [])

  useEffect(() => {
    let active = true

    const requestId = ++requestRef.current

    cartApi
      .getCart()
      .then((response) => {
        if (
          active &&
          requestId === requestRef.current
        ) {
          setCart(response)
          setError('')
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

  const updateCart = async (
    operation: () => Promise<Cart>,
    successMessage: string
  ): Promise<boolean> => {
    if (busyRef.current) return false

    busyRef.current = true
    requestRef.current += 1

    setUpdating(true)
    setError('')

    try {
      const response = await operation()

      setCart(response)

      toast.success(successMessage)

      return true
    } catch (err) {
      const message = getErrorMessage(err)

      setError(message)
      toast.error(message)

      return false
    } finally {
      busyRef.current = false

      setUpdating(false)
      setLoading(false)
    }
  }

  const addItem = (
    dishId: string,
    quantity = 1
  ) => {
    return updateCart(
      () => cartApi.addItem(dishId, quantity),
      'Cart updated successfully'
    )
  }

  const setQuantity = (
    dishId: string,
    quantity: number
  ) => {
    if (
      !Number.isInteger(quantity) ||
      quantity < 0 ||
      quantity > 20
    ) {
      toast.error('Invalid item quantity')

      return Promise.resolve(false)
    }

    return updateCart(
      () => cartApi.setQuantity(dishId, quantity),
      quantity === 0
        ? 'Item removed from cart'
        : 'Quantity updated successfully'
    )
  }

  const removeItem = (dishId: string) => {
    return updateCart(
      () => cartApi.removeItem(dishId),
      'Item removed from cart'
    )
  }

  const clearCart = () => {
    return updateCart(
      () => cartApi.clearCart(),
      'Cart cleared successfully'
    )
  }

  return {
    cart,
    loading,
    updating,
    error,
    refreshCart,
    addItem,
    setQuantity,
    removeItem,
    clearCart,
  }
}