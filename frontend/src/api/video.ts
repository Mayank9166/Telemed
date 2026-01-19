import { apiClient } from './axios'

export interface VideoToken {
  token: string
  room_name: string
  provider: 'twilio' | 'agora'
  identity?: string
  uid?: number
  app_id?: string
}

export const videoApi = {
  getVideoToken: async (appointmentId: number): Promise<VideoToken> => {
    const response = await apiClient.post('/video/token', { appointment_id: appointmentId })
    return response.data
  },
}
