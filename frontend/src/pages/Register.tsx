import { useState } from 'react'
import type { FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import {
  UtensilsCrossed,
  UserPlus,
  LoaderCircle,
  ShieldCheck,
  ArrowRight,
  Eye,
  EyeOff,
} from 'lucide-react'

import { toast } from 'sonner'

import useAuth from '../hooks/useAuth'
import { getErrorMessage } from '../utils/error'

import type { City, Diet } from '../types'

const cities: City[] = [
  'Hyderabad',
  'Bengaluru',
  'Mumbai',
  'Delhi',
  'Chennai',
  'Pune',
]

const diets: { value: Diet; label: string }[] = [
  { value: 'veg', label: 'Vegetarian' },
  { value: 'jain', label: 'Jain' },
  { value: 'eggetarian', label: 'Eggetarian' },
  { value: 'nonveg', label: 'Non-Vegetarian' },
]

const allergenOptions = [
  { value: 'dairy', label: 'Dairy' },
  { value: 'peanut', label: 'Peanuts' },
  { value: 'egg', label: 'Eggs' },
  { value: 'gluten', label: 'Gluten' },
  { value: 'soy', label: 'Soy' },
  { value: 'shellfish', label: 'Shellfish' },
  { value: 'tree_nut', label: 'Tree Nuts' },
  { value: 'sesame', label: 'Sesame' },
]

const inputClass =
  'w-full rounded-xl border border-gray-200 bg-white px-4 py-3 outline-none transition focus:border-orange-500 focus:ring-2 focus:ring-orange-100'

const labelClass =
  'mb-2 block text-sm font-semibold text-gray-700'

export default function Register() {
  const navigate = useNavigate()
  const { register } = useAuth()

  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')

  const [city, setCity] = useState<City>('Hyderabad')
  const [address, setAddress] = useState('')
  const [diet, setDiet] = useState<Diet>('veg')
  const [budget, setBudget] = useState(500)

  const [allergens, setAllergens] = useState<string[]>([])

  const [showPassword, setShowPassword] = useState(false)
  const [submitting, setSubmitting] = useState(false)

  const toggleAllergen = (allergen: string) => {
    setAllergens((previous) =>
      previous.includes(allergen)
        ? previous.filter((item) => item !== allergen)
        : [...previous, allergen]
    )
  }

  const handleSubmit = async (
    event: FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault()

    if (submitting) return

    if (!name.trim() || !address.trim()) {
      toast.error('Please complete all required fields.')
      return
    }

    if (password.length < 8) {
      toast.error('Password must contain at least 8 characters.')
      return
    }

    if (password !== confirmPassword) {
      toast.error('Passwords do not match.')
      return
    }

    if (!Number.isInteger(budget) || budget <= 0) {
      toast.error('Please enter a valid budget.')
      return
    }

    setSubmitting(true)

    try {
      await register({
        name: name.trim(),
        email: email.trim(),
        password,
        city,
        address: address.trim(),
        diet,
        allergens,
        budget,
      })

      toast.success('Your account has been created!')

      navigate('/', { replace: true })
    } catch (error) {
      toast.error(getErrorMessage(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="grid min-h-screen bg-orange-50 lg:grid-cols-[40%_60%]">

      {/* Branding panel */}

      <section className="relative hidden overflow-hidden bg-orange-500 p-14 text-white lg:flex lg:flex-col lg:justify-center">

        <div className="absolute -right-32 -top-32 h-96 w-96 rounded-full bg-white/10" />

        <div className="absolute -bottom-32 -left-32 h-96 w-96 rounded-full bg-white/10" />

        <div className="relative z-10">

          <div className="mb-10 flex items-center gap-4">

            <div className="rounded-2xl bg-white p-4 text-orange-500">
              <UtensilsCrossed size={32} />
            </div>

            <span className="text-3xl font-bold">
              Twiggy Genie
            </span>

          </div>

          <h1 className="text-5xl font-bold leading-tight">
            Food that
            <br />
            understands you.
          </h1>

          <p className="mt-6 text-lg text-orange-50">
            Create your personal food profile and discover
            meals that match your taste, preferences and budget.
          </p>

          <div className="mt-10 rounded-2xl bg-white/15 p-6">

            <ShieldCheck size={32} />

            <h2 className="mt-4 text-xl font-semibold">
              Personalized food discovery
            </h2>

            <p className="mt-2 text-sm leading-relaxed text-orange-50">
              Genie checks dietary preferences, listed allergens
              and your budget before recommending food.
            </p>

          </div>

          <p className="mt-12 text-sm text-orange-100">
            Powered by Gemini AI and MCP
          </p>

        </div>

      </section>

      {/* Registration form */}

      <section className="flex items-center justify-center px-5 py-10 sm:px-10">

        <div className="w-full max-w-2xl rounded-3xl bg-white p-6 shadow-sm sm:p-10">

          <div className="mb-8">

            <div className="mb-5 inline-flex rounded-2xl bg-orange-100 p-4 text-orange-600">
              <UserPlus size={28} />
            </div>

            <h2 className="text-3xl font-bold text-gray-900">
              Create your account
            </h2>

            <p className="mt-2 text-gray-500">
              Let's personalize your food ordering experience.
            </p>

          </div>

          <form onSubmit={handleSubmit} className="space-y-7">

            {/* Account information */}

            <section>

              <h3 className="mb-4 text-lg font-semibold text-gray-900">
                1. Account information
              </h3>

              <div className="grid gap-4 sm:grid-cols-2">

                <div>
                  <label htmlFor="name" className={labelClass}>
                    Full name
                  </label>

                  <input
                    id="name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Your full name"
                    autoComplete="name"
                    required
                    className={inputClass}
                  />
                </div>

                <div>
                  <label htmlFor="email" className={labelClass}>
                    Email address
                  </label>

                  <input
                    id="email"
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="you@example.com"
                    autoComplete="email"
                    required
                    className={inputClass}
                  />
                </div>

                <div>
                  <label htmlFor="password" className={labelClass}>
                    Password
                  </label>

                  <div className="relative">

                    <input
                      id="password"
                      type={showPassword ? 'text' : 'password'}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder="Minimum 8 characters"
                      autoComplete="new-password"
                      minLength={8}
                      required
                      className={`${inputClass} pr-12`}
                    />

                    <button
                      type="button"
                      aria-label={
                        showPassword
                          ? 'Hide password'
                          : 'Show password'
                      }
                      onClick={() => setShowPassword(!showPassword)}
                      className="absolute right-4 top-3.5 text-gray-400"
                    >
                      {showPassword
                        ? <EyeOff size={20} />
                        : <Eye size={20} />}
                    </button>

                  </div>
                </div>

                <div>
                  <label
                    htmlFor="confirmPassword"
                    className={labelClass}
                  >
                    Confirm password
                  </label>

                  <input
                    id="confirmPassword"
                    type={showPassword ? 'text' : 'password'}
                    value={confirmPassword}
                    onChange={(e) =>
                      setConfirmPassword(e.target.value)
                    }
                    placeholder="Repeat your password"
                    autoComplete="new-password"
                    required
                    className={inputClass}
                  />
                </div>

              </div>

            </section>

            <hr className="border-gray-100" />

            {/* Delivery information */}

            <section>

              <h3 className="mb-4 text-lg font-semibold text-gray-900">
                2. Delivery information
              </h3>

              <div className="space-y-4">

                <div>
                  <label htmlFor="city" className={labelClass}>
                    City
                  </label>

                  <select
                    id="city"
                    value={city}
                    onChange={(e) => setCity(e.target.value as City)}
                    className={inputClass}
                  >
                    {cities.map((item) => (
                      <option key={item} value={item}>
                        {item}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor="address" className={labelClass}>
                    Delivery address
                  </label>

                  <textarea
                    id="address"
                    value={address}
                    onChange={(e) => setAddress(e.target.value)}
                    placeholder="House number, street and locality"
                    autoComplete="street-address"
                    rows={3}
                    maxLength={500}
                    required
                    className={inputClass}
                  />
                </div>

              </div>

            </section>

            <hr className="border-gray-100" />

            {/* Food preferences */}

            <section>

              <h3 className="mb-4 text-lg font-semibold text-gray-900">
                3. Food preferences
              </h3>

              <div className="grid gap-4 sm:grid-cols-2">

                <div>
                  <label htmlFor="diet" className={labelClass}>
                    Dietary preference
                  </label>

                  <select
                    id="diet"
                    value={diet}
                    onChange={(e) => setDiet(e.target.value as Diet)}
                    className={inputClass}
                  >
                    {diets.map((item) => (
                      <option key={item.value} value={item.value}>
                        {item.label}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label htmlFor="budget" className={labelClass}>
                    Order budget (₹)
                  </label>

                  <input
                    id="budget"
                    type="number"
                    min={1}
                    step={1}
                    value={budget}
                    onChange={(e) => setBudget(Number(e.target.value))}
                    required
                    className={inputClass}
                  />
                </div>

              </div>

              <div className="mt-5">

                <p className={labelClass}>
                  Food allergens
                </p>

                <p className="mb-3 text-sm text-gray-500">
                  Select any allergens you want Genie to avoid.
                </p>

                <div className="flex flex-wrap gap-2">

                  {allergenOptions.map((item) => {
                    const selected = allergens.includes(item.value)

                    return (
                      <button
                        key={item.value}
                        type="button"
                        aria-pressed={selected}
                        onClick={() => toggleAllergen(item.value)}
                        className={`rounded-full border px-4 py-2 text-sm font-medium transition ${
                          selected
                            ? 'border-orange-500 bg-orange-100 text-orange-700'
                            : 'border-gray-200 bg-white text-gray-600 hover:border-orange-300'
                        }`}
                      >
                        {selected ? '✓ ' : ''}
                        {item.label}
                      </button>
                    )
                  })}

                </div>

                <p className="mt-3 text-xs text-gray-500">
                  {allergens.length === 0
                    ? 'No allergens selected'
                    : `${allergens.length} allergen(s) selected`}
                </p>

                <p className="mt-3 text-xs text-gray-500">
                  Allergen checks rely on available menu data
                  and cannot guarantee the absence of
                  cross-contamination.
                </p>

              </div>

            </section>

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
                  Creating account...
                </>
              ) : (
                <>
                  Create account
                  <ArrowRight size={20} />
                </>
              )}
            </button>

          </form>

          <p className="mt-6 text-center text-sm text-gray-500">
            Already have an account?{' '}

            <Link
              to="/login"
              className="font-semibold text-orange-600 hover:underline"
            >
              Sign in
            </Link>
          </p>

        </div>

      </section>

    </main>
  )
}