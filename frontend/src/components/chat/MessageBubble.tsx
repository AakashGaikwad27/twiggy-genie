import {
  Bot,
  UserRound,
  CheckCircle2,
  XCircle,
  Wrench,
} from 'lucide-react'

import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

import CheckoutPreviewCard from '../orders/CheckoutPreviewCard'
import OrderSuccessCard from '../orders/OrderSuccessCard'

import type { ChatMessage } from '../../types'

interface MessageBubbleProps {
  message: ChatMessage
  loading: boolean
  isLatest: boolean

  onSendMessage: (
    message: string
  ) => Promise<boolean>
}

export default function MessageBubble({
  message,
  loading,
  isLatest,
  onSendMessage,
}: MessageBubbleProps) {
  const isUser = message.role === 'user'

  const orderPlaced =
    message.order?.status === 'PLACED' &&
    message.tool_calls?.some(
      (tool) =>
        tool.tool === 'place_order' &&
        tool.success
    )

  return (
    <div
      className={`flex gap-3 ${
        isUser
          ? 'flex-row-reverse'
          : 'flex-row'
      }`}
    >

      <div
        className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl ${
          isUser
            ? 'bg-gray-200 text-gray-600'
            : 'bg-orange-500 text-white'
        }`}
      >

        {isUser
          ? <UserRound size={20} />
          : <Bot size={22} />}

      </div>

      <div className="min-w-0 max-w-[85%]">

        <p
          className={`mb-2 text-xs font-semibold text-gray-500 ${
            isUser ? 'text-right' : ''
          }`}
        >

          {isUser ? 'You' : 'Genie AI'}

        </p>

        <div
          className={`rounded-2xl px-5 py-4 text-sm leading-relaxed ${
            isUser
              ? 'bg-orange-500 text-white'
              : 'border border-gray-200 bg-white text-gray-800'
          }`}
        >

          {isUser ? (
            <p className="whitespace-pre-wrap break-words">

              {message.content}

            </p>
          ) : (
            <div className="overflow-x-auto break-words [&_p]:mb-3 [&_p:last-child]:mb-0 [&_h1]:mb-3 [&_h1]:text-xl [&_h1]:font-bold [&_h2]:mb-3 [&_h2]:text-lg [&_h2]:font-bold [&_h3]:mb-2 [&_h3]:font-semibold [&_ul]:mb-3 [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:mb-3 [&_ol]:list-decimal [&_ol]:pl-5 [&_li]:mb-1 [&_strong]:font-semibold [&_table]:w-full [&_td]:border [&_td]:p-2 [&_th]:border [&_th]:p-2">

              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                skipHtml
                components={{
                  a: ({ children }) => (
                    <span>{children}</span>
                  ),
                  img: () => null,
                }}
              >

                {message.content}

              </ReactMarkdown>

            </div>
          )}

        </div>

        {!isUser &&
          isLatest &&
          message.checkout && (

          <CheckoutPreviewCard
            checkout={message.checkout}
            disabled={loading}
            onConfirm={() => {
              if (!loading) {
                void onSendMessage('Yes')
              }
            }}
            onReject={() => {
              if (!loading) {
                void onSendMessage('No')
              }
            }}
          />

        )}

        {!isUser &&
          orderPlaced &&
          message.order && (

          <OrderSuccessCard
            order={message.order}
          />

        )}

        {!isUser &&
          message.tool_calls &&
          message.tool_calls.length > 0 && (

          <details className="mt-3 rounded-xl border border-gray-200 bg-white p-3">

            <summary className="flex cursor-pointer items-center gap-2 text-xs font-medium text-gray-600">

              <Wrench size={14} />

              MCP Activity ·{' '}
              {message.tool_calls.length} tool calls

            </summary>

            <div className="mt-3 space-y-2">

              {message.tool_calls.map((tool, index) => (

                <div
                  key={`${tool.tool}-${index}`}
                  className="flex items-center justify-between gap-3 rounded-lg bg-gray-50 p-2"
                >

                  <span className="break-all font-mono text-xs">

                    {tool.tool}

                  </span>

                  {tool.success ? (

                    <CheckCircle2
                      size={16}
                      className="shrink-0 text-green-500"
                    />

                  ) : (

                    <XCircle
                      size={16}
                      className="shrink-0 text-red-500"
                    />

                  )}

                </div>

              ))}

            </div>

          </details>

        )}

        <p className="mt-2 text-xs text-gray-400">

          {new Date(
            message.timestamp
          ).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit',
          })}

        </p>

      </div>

    </div>
  )
}