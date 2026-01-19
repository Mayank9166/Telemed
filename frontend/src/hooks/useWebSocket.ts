import { useEffect, useRef, useState } from 'react'
import { useAuthStore } from '../store/authStore'

const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000'

export interface WebSocketMessage {
  type: 'appointment_created' | 'appointment_updated' | 'availability_updated' | 'notification'
  data: any
}

export const useWebSocket = (userId: number, userRole: 'doctor' | 'patient', disabled = false) => {
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<WebSocketMessage | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const { accessToken } = useAuthStore()

  useEffect(() => {
    if (!userId || !accessToken || disabled) return

    const endpoint = userRole === 'doctor' ? 'doctor' : 'patient'
    const ws = new WebSocket(`${WS_URL}/ws/${endpoint}/${userId}?token=${accessToken}`)

    ws.onopen = () => {
      console.log('WebSocket connected')
      setIsConnected(true)
    }

    ws.onmessage = (event) => {
      try {
        const message: WebSocketMessage = JSON.parse(event.data)
        setLastMessage(message)
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error)
      }
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      setIsConnected(false)
    }

    ws.onclose = () => {
      console.log('WebSocket disconnected')
      setIsConnected(false)
    }

    wsRef.current = ws

    return () => {
      ws.close()
    }
  }, [userId, userRole, accessToken, disabled])

  const sendMessage = (message: WebSocketMessage) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message))
    }
  }

  return { isConnected, lastMessage, sendMessage }
}
