import { useState } from 'react'
import type { ReactNode } from 'react'

import {
  UtensilsCrossed,
  MessageSquarePlus,
  MessageCircle,
  Compass,
  ShoppingBag,
  Settings,
  LogOut,
  Menu,
  X,
  MapPin,
  Wallet,
  ShieldCheck,
} from 'lucide-react'

import useAuth from '../hooks/useAuth'

export type DashboardTab =
  | 'chat'
  | 'restaurants'
  | 'orders'
  | 'profile'

interface MainLayoutProps {
  children: ReactNode
  activeTab: DashboardTab
  onTabChange: (tab: DashboardTab) => void
  onNewChat: () => void
}

const navigation = [
  { id: 'chat', label: 'Genie AI', icon: MessageCircle },
  { id: 'restaurants', label: 'Explore Restaurants', icon: Compass },
  { id: 'orders', label: 'My Orders', icon: ShoppingBag },
  { id: 'profile', label: 'Preferences', icon: Settings },
] as const

export default function MainLayout({
  children,
  activeTab,
  onTabChange,
  onNewChat,
}: MainLayoutProps) {
  const { user, logout } = useAuth()

  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="flex h-dvh overflow-hidden bg-gray-50">

      {sidebarOpen && (
        <button
          aria-label="Close sidebar"
          onClick={() => setSidebarOpen(false)}
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-gray-200 bg-white transition-transform lg:static lg:translate-x-0 ${
          sidebarOpen
            ? 'translate-x-0'
            : '-translate-x-full'
        }`}
      >

        <div className="flex items-center justify-between p-6">

          <div className="flex items-center gap-3">

            <div className="rounded-xl bg-orange-500 p-3 text-white">
              <UtensilsCrossed size={24} />
            </div>

            <div>
              <h1 className="text-xl font-bold text-gray-900">
                Twiggy Genie
              </h1>

              <p className="text-xs text-gray-500">
                Your AI food assistant
              </p>
            </div>

          </div>

          <button
            aria-label="Close menu"
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden"
          >
            <X size={22} />
          </button>

        </div>

        <div className="px-4">

          <button
            onClick={() => {
              onNewChat()
              setSidebarOpen(false)
            }}
            className="flex w-full items-center justify-center gap-3 rounded-xl bg-orange-500 px-4 py-3.5 font-semibold text-white hover:bg-orange-600"
          >
            <MessageSquarePlus size={20} />
            New conversation
          </button>

        </div>

        <nav className="mt-8 space-y-2 px-4">

          <p className="mb-4 px-3 text-xs font-semibold uppercase tracking-wider text-gray-400">
            Workspace
          </p>

          {navigation.map((item) => {
            const Icon = item.icon

            return (
              <button
                key={item.id}
                onClick={() => {
                  onTabChange(item.id)
                  setSidebarOpen(false)
                }}
                className={`flex w-full items-center gap-3 rounded-xl px-4 py-3 text-left text-sm font-medium transition ${
                  activeTab === item.id
                    ? 'bg-orange-100 text-orange-700'
                    : 'text-gray-600 hover:bg-gray-100'
                }`}
              >
                <Icon size={20} />
                {item.label}
              </button>
            )
          })}

        </nav>

        <div className="mt-auto p-4">

          <div className="mb-4 space-y-4 rounded-2xl bg-orange-50 p-4">

            <p className="text-xs font-semibold uppercase text-orange-700">
              Your food profile
            </p>

            <div className="flex items-center gap-3 text-sm">
              <MapPin size={18} className="text-orange-500" />
              {user?.city}
            </div>

            <div className="flex items-center gap-3 text-sm">
              <Wallet size={18} className="text-green-600" />
              Budget: ₹{user?.budget}
            </div>

            <div className="flex items-center gap-3 text-sm capitalize">
              <ShieldCheck size={18} className="text-blue-600" />
              {user?.diet}
            </div>

          </div>

          <div className="flex items-center gap-3 border-t border-gray-100 pt-4">

            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-orange-100 font-bold text-orange-600">
              {user?.name?.charAt(0).toUpperCase() || 'U'}
            </div>

            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-semibold">
                {user?.name}
              </p>

              <p className="truncate text-xs text-gray-500">
                {user?.email}
              </p>
            </div>

            <button
              onClick={logout}
              aria-label="Logout"
              title="Logout"
              className="rounded-lg p-2 text-gray-500 hover:bg-red-50 hover:text-red-600"
            >
              <LogOut size={20} />
            </button>

          </div>

        </div>

      </aside>

      <main className="flex min-w-0 flex-1 flex-col overflow-hidden">

        <header className="flex items-center justify-between border-b border-gray-200 bg-white px-5 py-4">

          <div className="flex items-center gap-3">

            <button
              aria-label="Open menu"
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden"
            >
              <Menu size={24} />
            </button>

            <h2 className="font-semibold text-gray-900">
              {navigation.find(
                (item) => item.id === activeTab
              )?.label}
            </h2>

          </div>

          <div className="flex items-center gap-2 text-sm text-gray-500">
            <MapPin size={16} className="text-orange-500" />
            {user?.city}
          </div>

        </header>

        <div className="min-h-0 flex-1 overflow-auto">
          {children}
        </div>

      </main>

    </div>
  )
}