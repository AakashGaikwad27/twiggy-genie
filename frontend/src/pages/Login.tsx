import { useState } from 'react'
import type { FormEvent } from 'react'

import { Link, useNavigate } from 'react-router-dom'

import {
  UtensilsCrossed,
  Mail,
  Lock,
  Eye,
  EyeOff,
  LoaderCircle,
  ArrowRight,
  Sparkles,
  ShieldCheck,
  ShoppingBag,
} from 'lucide-react'

import { toast } from 'sonner'

import useAuth from '../hooks/useAuth'
import { getErrorMessage } from '../utils/error'

export default function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] =
    useState(false)

  const [submitting, setSubmitting] =
    useState(false)

  const handleSubmit = async (
    event: FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault()

    if (submitting) return

    setSubmitting(true)

    try {
      await login({
        email: email.trim(),
        password,
      })

      toast.success('Welcome to Twiggy Genie!')

      navigate('/', { replace: true })
    } catch (error) {
      toast.error(getErrorMessage(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="grid min-h-screen bg-white lg:grid-cols-2">

      {/* Branding section */}

      <section className="relative hidden overflow-hidden bg-orange-500 p-16 text-white lg:flex lg:flex-col lg:justify-center">

        <div className="absolute -right-32 -top-32 h-96 w-96 rounded-full bg-white/10" />

        <div className="absolute -bottom-32 -left-32 h-96 w-96 rounded-full bg-white/10" />

        <div className="relative z-10">

          <div className="mb-10 flex items-center gap-4">

            <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-white text-orange-500">
              <UtensilsCrossed size={34} />
            </div>

            <span className="text-3xl font-bold">
              Twiggy Genie
            </span>

          </div>

          <h1 className="text-5xl font-bold leading-tight xl:text-6xl">
            Your cravings.
            <br />
            Our intelligence.
          </h1>

          <p className="mt-6 max-w-lg text-lg text-orange-50">
            Discover delicious food, explore restaurants
            and place orders with your personal AI food
            assistant.
          </p>

          <div className="mt-12 space-y-6">

            <div className="flex items-center gap-4">
              <Sparkles size={26} />
              AI-powered food recommendations
            </div>

            <div className="flex items-center gap-4">
              <ShieldCheck size={26} />
              Dietary and allergy preference checks
            </div>

            <div className="flex items-center gap-4">
              <ShoppingBag size={26} />
              Conversational food ordering
            </div>

          </div>

          <p className="mt-16 text-sm text-orange-100">
            Powered by Gemini AI and MCP
          </p>

        </div>

      </section>

      {/* Login section */}

      <section className="flex items-center justify-center px-6 py-12">

        <div className="w-full max-w-md">

          <div className="mb-10">

            <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-2xl bg-orange-500 text-white">
              <UtensilsCrossed size={28} />
            </div>

            <h2 className="text-4xl font-bold text-gray-900">
              Welcome back
            </h2>

            <p className="mt-3 text-gray-500">
              Sign in to your Twiggy Genie account.
            </p>

          </div>

          <form
            onSubmit={handleSubmit}
            className="space-y-6"
          >

            <div>

              <label
                htmlFor="email"
                className="mb-2 block text-sm font-semibold text-gray-700"
              >
                Email address
              </label>

              <div className="relative">

                <Mail
                  size={20}
                  className="absolute left-4 top-4 text-gray-400"
                />

                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(event) =>
                    setEmail(event.target.value)
                  }
                  placeholder="you@example.com"
                  autoComplete="email"
                  required
                  className="w-full rounded-xl border border-gray-200 py-4 pl-12 pr-4 outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-100"
                />

              </div>

            </div>

            <div>

              <label
                htmlFor="password"
                className="mb-2 block text-sm font-semibold text-gray-700"
              >
                Password
              </label>

              <div className="relative">

                <Lock
                  size={20}
                  className="absolute left-4 top-4 text-gray-400"
                />

                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(event) =>
                    setPassword(event.target.value)
                  }
                  placeholder="Enter your password"
                  autoComplete="current-password"
                  required
                  className="w-full rounded-xl border border-gray-200 py-4 pl-12 pr-12 outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-100"
                />

                <button
                  type="button"
                  aria-label={
                    showPassword
                      ? 'Hide password'
                      : 'Show password'
                  }
                  onClick={() =>
                    setShowPassword(!showPassword)
                  }
                  className="absolute right-4 top-4 text-gray-400"
                >
                  {showPassword
                    ? <EyeOff size={20} />
                    : <Eye size={20} />}
                </button>

              </div>

            </div>

            <button
              type="submit"
              disabled={submitting}
              className="flex w-full items-center justify-center gap-3 rounded-xl bg-orange-500 py-4 font-semibold text-white transition hover:bg-orange-600 disabled:opacity-60"
            >

              {submitting ? (
                <>
                  <LoaderCircle
                    size={20}
                    className="animate-spin"
                  />
                  Signing in...
                </>
              ) : (
                <>
                  Sign in
                  <ArrowRight size={20} />
                </>
              )}

            </button>

          </form>

          <p className="mt-8 text-center text-sm text-gray-500">

            Don't have an account?{' '}

            <Link
              to="/register"
              className="font-semibold text-orange-600 hover:underline"
            >
              Create account
            </Link>

          </p>

        </div>

      </section>

    </main>
  )
}