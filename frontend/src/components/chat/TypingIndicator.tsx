import { Bot } from 'lucide-react'

export default function TypingIndicator() {
  return (
    <div className="flex items-start gap-3">

      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-orange-500 text-white">
        <Bot size={22} />
      </div>

      <div>

        <p className="mb-2 text-xs font-semibold text-gray-500">
          Genie AI
        </p>

        <div
          role="status"
          className="rounded-2xl border border-gray-200 bg-white px-5 py-4"
        >

          <div className="flex items-center gap-2">

            <span className="h-2 w-2 animate-bounce rounded-full bg-orange-500" />

            <span className="h-2 w-2 animate-bounce rounded-full bg-orange-500 [animation-delay:150ms]" />

            <span className="h-2 w-2 animate-bounce rounded-full bg-orange-500 [animation-delay:300ms]" />

          </div>

          <p className="mt-3 text-xs text-gray-500">
            Genie is processing your request...
          </p>

        </div>

      </div>

    </div>
  )
}