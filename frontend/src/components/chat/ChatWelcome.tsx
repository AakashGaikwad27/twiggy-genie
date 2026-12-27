import {
  Sparkles,
  Salad,
  Wallet,
  Clock,
  Flame,
  ArrowUpRight,
} from 'lucide-react'

import useAuth from '../../hooks/useAuth'

const suggestions = [
  {
    icon: Salad,
    title: 'Personalized meals',
    description: 'Find food matching my dietary preferences',
    prompt: 'Find food matching my dietary preferences',
    color: 'bg-green-100 text-green-600',
  },
  {
    icon: Wallet,
    title: 'Budget-friendly food',
    description: 'Discover meals under my budget',
    prompt: 'Find the best meals within my budget',
    color: 'bg-orange-100 text-orange-600',
  },
  {
    icon: Clock,
    title: 'Quick delivery',
    description: 'Find food with a short delivery time',
    prompt: 'Find food that can be delivered quickly',
    color: 'bg-blue-100 text-blue-600',
  },
  {
    icon: Flame,
    title: 'Something spicy',
    description: 'Explore spicy dishes near me',
    prompt: 'Recommend spicy dishes within my budget',
    color: 'bg-red-100 text-red-600',
  },
]

interface ChatWelcomeProps {
  onSelectPrompt: (prompt: string) => void
}

export default function ChatWelcome({
  onSelectPrompt,
}: ChatWelcomeProps) {
  const { user } = useAuth()

  return (
    <section className="mx-auto w-full max-w-3xl px-5 py-10">

      <div className="text-center">

        <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-3xl bg-orange-500 text-white shadow-lg shadow-orange-200">
          <Sparkles size={38} />
        </div>

        <h1 className="text-3xl font-bold text-gray-900 sm:text-4xl">
          Hey, {user?.name.split(' ')[0]}!
        </h1>

        <h2 className="mt-2 text-2xl font-semibold text-orange-500">
          What are you craving today?
        </h2>

        <p className="mx-auto mt-4 max-w-lg leading-relaxed text-gray-500">
          Tell me what you want to eat. I'll help you
          discover food based on your preferences,
          budget and delivery location.
        </p>

      </div>

      <div className="mt-10 grid gap-4 sm:grid-cols-2">

        {suggestions.map((item) => {
          const Icon = item.icon

          return (
            <button
              key={item.title}
              onClick={() => onSelectPrompt(item.prompt)}
              className="group rounded-2xl border border-gray-200 bg-white p-5 text-left transition hover:-translate-y-1 hover:border-orange-300 hover:shadow-md"
            >

              <div className="flex items-center justify-between">

                <div className={`rounded-xl p-3 ${item.color}`}>
                  <Icon size={24} />
                </div>

                <ArrowUpRight
                  size={18}
                  className="text-gray-300 group-hover:text-orange-500"
                />

              </div>

              <h3 className="mt-4 font-semibold text-gray-900">
                {item.title}
              </h3>

              <p className="mt-2 text-sm text-gray-500">
                {item.description}
              </p>

            </button>
          )
        })}

      </div>

      <p className="mt-8 text-center text-xs text-gray-400">
        Powered by Gemini AI and Model Context Protocol
      </p>

    </section>
  )
}