import { useRef, useState } from 'react'

import {
  ShoppingCart,
  Settings,
  X,
} from 'lucide-react'

import MainLayout from '../layouts/MainLayout'
import type { DashboardTab } from '../layouts/MainLayout'

import ChatWorkspace from '../components/chat/ChatWorkspace'
import CartPanel from '../components/cart/CartPanel'

import Restaurants from './Restaurants'
import Orders from './Orders'

import useChat from '../hooks/useChat'
import useCart from '../hooks/useCart'

export default function Dashboard() {
  const {
    messages,
    loading,
    conversationId,
    sendMessage,
    newConversation,
  } = useChat()

  const {
    cart,
    loading: cartLoading,
    updating: cartUpdating,
    error: cartError,
    refreshCart,
    addItem,
    setQuantity,
    removeItem,
    clearCart,
  } = useCart()

  const [activeTab, setActiveTab] =
    useState<DashboardTab>('chat')

  const [mobileCartOpen, setMobileCartOpen] =
    useState(false)

  const [operationBusy, setOperationBusy] =
    useState(false)

  const [checkoutInvalidated, setCheckoutInvalidated] =
    useState(false)

  const operationRef = useRef(false)

  const isBusy =
    loading ||
    cartUpdating ||
    cartLoading ||
    operationBusy

  const visibleMessages = checkoutInvalidated
    ? messages.map((message) => ({
        ...message,
        checkout: null,
      }))
    : messages

  const runExclusive = async (
    operation: () => Promise<boolean>
  ): Promise<boolean> => {
    if (operationRef.current) return false

    operationRef.current = true
    setOperationBusy(true)

    try {
      return await operation()
    } finally {
      operationRef.current = false
      setOperationBusy(false)
    }
  }

  const runCartMutation = async (
    operation: () => Promise<boolean>
  ): Promise<boolean> => {
    return runExclusive(async () => {
      setCheckoutInvalidated(true)
      return await operation()
    })
  }

  const handleNewChat = () => {
    if (operationRef.current || isBusy) return

    if (newConversation()) {
      setActiveTab('chat')
      setMobileCartOpen(false)
      setCheckoutInvalidated(false)
    }
  }

  const handleTabChange = (tab: DashboardTab) => {
    setActiveTab(tab)

    if (
      tab === 'chat' &&
      !operationRef.current &&
      !cartUpdating
    ) {
      void refreshCart()
    }
  }

  const handleSendMessage = async (
    message: string
  ): Promise<boolean> => {
    if (isBusy || operationRef.current) {
      return false
    }

    return runExclusive(async () => {
      try {
        const success = await sendMessage(message)

        setCheckoutInvalidated(!success)

        return success
      } finally {
        await refreshCart()
      }
    })
  }

  const handleRestaurantAdd = async (
    dishId: string,
    quantity = 1
  ): Promise<boolean> => {
    if (isBusy || operationRef.current) {
      return false
    }

    return runCartMutation(
      () => addItem(dishId, quantity)
    )
  }

  const handleIncrease = (dishId: string) => {
    if (isBusy || operationRef.current) return

    void runCartMutation(
      () => addItem(dishId, 1)
    )
  }

  const handleDecrease = (dishId: string) => {
    if (isBusy || operationRef.current) return

    const item = cart?.items.find(
      (cartItem) => cartItem.dish_id === dishId
    )

    if (!item) return

    const newQuantity = Math.max(
      0,
      item.quantity - 1
    )

    void runCartMutation(
      () => setQuantity(dishId, newQuantity)
    )
  }

  const handleRemove = (dishId: string) => {
    if (isBusy || operationRef.current) return

    void runCartMutation(
      () => removeItem(dishId)
    )
  }

  const handleClear = () => {
    if (isBusy || operationRef.current) return

    void runCartMutation(
      () => clearCart()
    )
  }

  const handleRefresh = () => {
    if (isBusy || operationRef.current) return

    setCheckoutInvalidated(true)

    void refreshCart()
  }

  const handleCheckout = () => {
    if (
      !cart?.can_checkout ||
      !cart.items.length ||
      cartError ||
      isBusy ||
      operationRef.current
    ) {
      return
    }

    setActiveTab('chat')
    setMobileCartOpen(false)

    void handleSendMessage('Checkout')
  }

  const handleOpenMobileCart = () => {
    setMobileCartOpen(true)

    if (!isBusy && !operationRef.current) {
      void refreshCart()
    }
  }

  const renderCartPanel = () => (
    <CartPanel
      cart={cart}
      loading={cartLoading}
      updating={
        cartUpdating ||
        loading ||
        operationBusy
      }
      error={cartError}
      onRefresh={handleRefresh}
      onIncrease={handleIncrease}
      onDecrease={handleDecrease}
      onRemove={handleRemove}
      onClear={handleClear}
      onCheckout={handleCheckout}
    />
  )

  return (
    <MainLayout
      activeTab={activeTab}
      onTabChange={handleTabChange}
      onNewChat={handleNewChat}
    >

      <div className="relative flex h-full min-h-0 flex-col">

        {/* Mobile cart toolbar */}

        <div className="flex items-center justify-end border-b border-gray-100 bg-white px-4 py-3 xl:hidden">

          <button
            type="button"
            onClick={handleOpenMobileCart}
            className="flex items-center gap-2 rounded-xl bg-orange-50 px-4 py-2 text-sm font-semibold text-orange-600 hover:bg-orange-100"
          >

            <ShoppingCart size={19} />

            Your Cart

            <span className="rounded-full bg-orange-500 px-2 py-0.5 text-xs text-white">
              {cart?.total_quantity ?? 0}
            </span>

          </button>

        </div>

        {/* Main dashboard */}

        <div className="flex min-h-0 flex-1">

          <div className="min-h-0 min-w-0 flex-1">

            {activeTab === 'chat' ? (

              <ChatWorkspace
                key={conversationId}
                messages={visibleMessages}
                loading={isBusy}
                onSendMessage={handleSendMessage}
              />

            ) : activeTab === 'restaurants' ? (

              <div className="h-full overflow-y-auto">

                <Restaurants
                  onAddToCart={handleRestaurantAdd}
                  cartBusy={isBusy}
                />

              </div>

            ) : activeTab === 'orders' ? (

              <Orders />

            ) : (

              <div className="flex h-full items-center justify-center p-6">

                <div className="text-center">

                  <Settings
                    size={56}
                    className="mx-auto text-orange-400"
                  />

                  <h2 className="mt-6 text-2xl font-bold">
                    Your Preferences
                  </h2>

                  <p className="mt-3 text-gray-500">
                    Profile editing will be available soon.
                  </p>

                </div>

              </div>

            )}

          </div>

          {/* Desktop cart */}

          {(activeTab === 'chat' ||
            activeTab === 'restaurants') && (

            <div className="hidden min-h-0 shrink-0 xl:flex">

              {renderCartPanel()}

            </div>

          )}

        </div>

        {/* Mobile cart drawer */}

        {mobileCartOpen && (

          <div className="fixed inset-0 z-50 xl:hidden">

            <button
              type="button"
              aria-label="Close shopping cart"
              onClick={() => setMobileCartOpen(false)}
              className="absolute inset-0 bg-black/40"
            />

            <section
              role="dialog"
              aria-modal="true"
              aria-label="Shopping cart"
              className="absolute right-0 top-0 flex h-full w-full max-w-sm flex-col bg-white shadow-2xl"
            >

              <div className="flex items-center justify-between border-b border-gray-100 p-4">

                <span className="font-semibold text-gray-700">
                  Shopping Cart
                </span>

                <button
                  type="button"
                  aria-label="Close cart"
                  onClick={() => setMobileCartOpen(false)}
                  className="rounded-lg p-2 text-gray-500 hover:bg-gray-100"
                >

                  <X size={22} />

                </button>

              </div>

              <div className="min-h-0 flex-1">

                {renderCartPanel()}

              </div>

            </section>

          </div>

        )}

      </div>

    </MainLayout>
  )
}