import type { ReactNode } from 'react'

import { Navigate } from 'react-router-dom'
import { LoaderCircle } from 'lucide-react'

import useAuth from '../../hooks/useAuth'

export default function ProtectedRoute({
  children,
}: {
  children: ReactNode
}) {
  const { loading, isAuthenticated } = useAuth()

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-orange-50">

        <LoaderCircle
          size={40}
          className="animate-spin text-orange-500"
        />

      </div>
    )
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}