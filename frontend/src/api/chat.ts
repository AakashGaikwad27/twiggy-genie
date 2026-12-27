import api from './client'

import type {
  ChatRequest,
  ChatResponse,
} from '../types'

export const chatApi = {
  async sendMessage(data: ChatRequest) {
    const response = await api.post<ChatResponse>(
      '/api/chat',
      data
    )

    return response.data
  },

  async resetConversation(conversationId: string) {
    const response = await api.post(
      '/api/chat/reset',
      {
        conversation_id: conversationId,
      }
    )

    return response.data
  },
}