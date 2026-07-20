import { useCallback, useRef, useState } from 'react'
import type { ChatMessage } from '../types'
import { chatApi } from '../services/api'

interface UseChatOptions {
  onError?: (message: string) => void
}

export function useChat(sessionId: string | null, options?: UseChatOptions) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const optionsRef = useRef(options)
  optionsRef.current = options

  const sendMessage = useCallback(
    async (content: string) => {
      if (!sessionId || loading) return

      const userMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'user',
        content,
        timestamp: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, userMsg])
      setLoading(true)
      setError(null)

      try {
        const { data: res } = await chatApi.sendMessage(sessionId, content)
        if (res.success) {
          setMessages((prev) => [...prev, res.data])
        }
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'Failed to send message'
        setError(msg)
        optionsRef.current?.onError?.(msg)
      } finally {
        setLoading(false)
      }
    },
    [sessionId, loading],
  )

  const loadSession = useCallback(async (id: string) => {
    setLoading(true)
    try {
      const { data: res } = await chatApi.getSession(id)
      if (res.success) {
        setMessages(res.data.messages)
      }
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Failed to load session'
      setError(msg)
      optionsRef.current?.onError?.(msg)
    } finally {
      setLoading(false)
    }
  }, [])

  return { messages, loading, error, sendMessage, loadSession, setMessages }
}
