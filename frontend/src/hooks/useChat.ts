import { useRef, useState } from 'react'

import { toast } from 'sonner'

import { chatApi } from '../api/chat'
import { getErrorMessage } from '../utils/error'

import type { ChatMessage } from '../types'

export default function useChat() {
  const [conversationId, setConversationId] =
    useState(() => crypto.randomUUID())

  const [messages, setMessages] =
    useState<ChatMessage[]>([])

  const [loading, setLoading] = useState(false)

  const busyRef = useRef(false)

  const sendMessage = async (
    text: string
  ): Promise<boolean> => {
    const content = text.trim()

    if (!content || busyRef.current) {
      return false
    }

    if (content.length > 2000) {
      toast.error(
        'Message cannot exceed 2000 characters.'
      )

      return false
    }

    busyRef.current = true
    setLoading(true)

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    }

    setMessages((previous) => [
      ...previous.map((item) => ({
        ...item,
        checkout: null,
      })),
      userMessage,
    ])

    try {
      const response = await chatApi.sendMessage({
        message: content,
        conversation_id: conversationId,
      })

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: response.reply,
        timestamp: new Date().toISOString(),
        tool_calls: response.tool_calls,
        order: response.order,
        checkout: response.checkout,
      }

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ])

      return true
    } catch (error) {
      const errorMessage = getErrorMessage(error)

      toast.error(errorMessage)

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          content:
            'I could not complete your request. ' +
            'Please check your cart or order status before retrying.',
          timestamp: new Date().toISOString(),
        },
      ])

      return false
    } finally {
      busyRef.current = false
      setLoading(false)
    }
  }

  const newConversation = () => {
    if (busyRef.current) {
      toast.info('Please wait for Genie to finish.')

      return false
    }

    setConversationId(crypto.randomUUID())
    setMessages([])

    return true
  }

  return {
    messages,
    loading,
    conversationId,
    sendMessage,
    newConversation,
  }
}