import {
  useEffect,
  useRef,
  useState,
} from 'react'

import {
  Send,
  Sparkles,
  LoaderCircle,
} from 'lucide-react'

import ChatWelcome from './ChatWelcome'
import MessageBubble from './MessageBubble'
import TypingIndicator from './TypingIndicator'

import type { ChatMessage } from '../../types'

interface ChatWorkspaceProps {
  messages: ChatMessage[]
  loading: boolean

  onSendMessage: (
    message: string
  ) => Promise<boolean>
}

export default function ChatWorkspace({
  messages,
  loading,
  onSendMessage,
}: ChatWorkspaceProps) {
  const [message, setMessage] = useState('')

  const bottomRef =
    useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: 'smooth',
    })
  }, [messages, loading])

  const handleSend = async () => {
    const text = message.trim()

    if (!text || loading) return

    setMessage('')

    await onSendMessage(text)
  }

  return (
    <section className="flex h-full min-h-0 min-w-0 flex-1 flex-col">

      <div className="min-h-0 flex-1 overflow-y-auto">

        {messages.length === 0 ? (

          <ChatWelcome
            onSelectPrompt={setMessage}
          />

        ) : (

          <div className="mx-auto max-w-3xl space-y-7 px-5 py-8">

            {messages.map((item, index) => (

              <MessageBubble
                key={item.id}
                message={item}
                loading={loading}
                isLatest={
                  index === messages.length - 1
                }
                onSendMessage={onSendMessage}
              />

            ))}

            {loading && <TypingIndicator />}

            <div ref={bottomRef} />

          </div>

        )}

      </div>

      <div className="shrink-0 border-t border-gray-100 bg-white p-4">

        <div className="mx-auto max-w-3xl">

          <div className="flex items-end gap-3 rounded-2xl border border-gray-200 bg-gray-50 p-3 focus-within:border-orange-400">

            <Sparkles
              size={22}
              className="mb-3 shrink-0 text-orange-500"
            />

            <textarea
              rows={2}
              value={message}
              maxLength={2000}
              disabled={loading}
              onChange={(event) =>
                setMessage(event.target.value)
              }
              onKeyDown={(event) => {
                if (
                  event.key === 'Enter' &&
                  !event.shiftKey &&
                  !event.nativeEvent.isComposing
                ) {
                  event.preventDefault()

                  void handleSend()
                }
              }}
              placeholder="Ask Genie anything about food..."
              className="min-w-0 flex-1 resize-none bg-transparent p-2 outline-none disabled:opacity-60"
            />

            <button
              type="button"
              onClick={() => void handleSend()}
              disabled={
                !message.trim() || loading
              }
              aria-label="Send message"
              className="rounded-xl bg-orange-500 p-3 text-white hover:bg-orange-600 disabled:opacity-50"
            >

              {loading ? (

                <LoaderCircle
                  size={20}
                  className="animate-spin"
                />

              ) : (

                <Send size={20} />

              )}

            </button>

          </div>

          <div className="mt-2 text-right text-xs text-gray-400">

            {message.length}/2000

          </div>

          <p className="mt-2 text-center text-xs text-gray-400">

            Genie checks available menu data.
            Always verify allergy information
            when necessary.

          </p>

        </div>

      </div>

    </section>
  )
}