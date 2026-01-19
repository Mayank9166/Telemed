import { apiClient } from './axios'

export interface Appointment {
  id: number
  patient_id: number
  doctor_id: number
  start_time: string
  end_time: string
  status: 'booked' | 'confirmed' | 'completed' | 'cancelled' | 'no_show'
  video_room_id?: string
  recording_url?: string
  reminder_sent: boolean
  confirmed_by_patient: boolean
  notes?: string
  cancellation_reason?: string
  created_at: string
  updated_at: string
}

export const appointmentsApi = {
  createAppointment: async (data: {
    doctor_id: number
    start_time: string
    end_time: string
    notes?: string
  }): Promise<Appointment> => {
    const response = await apiClient.post('/appointments', data)
    return response.data
  },

  getAppointmentById: async (id: number): Promise<Appointment> => {
    const response = await apiClient.get(`/appointments/${id}`)
    return response.data
  },

  getMyAppointments: async (): Promise<Appointment[]> => {
    const response = await apiClient.get('/appointments/my')
    return response.data
  },

  getPatientAppointments: async (patientId: number): Promise<Appointment[]> => {
    const response = await apiClient.get(`/patients/${patientId}/appointments`)
    return response.data
  },

  getDoctorAppointments: async (doctorId: number): Promise<Appointment[]> => {
    const response = await apiClient.get(`/doctors/${doctorId}/appointments`)
    return response.data
  },

  updateAppointmentStatus: async (
    id: number,
    status: Appointment['status'],
    cancellationReason?: string
  ): Promise<Appointment> => {
    const response = await apiClient.patch(`/appointments/${id}/status`, {
      status,
      cancellation_reason: cancellationReason,
    })
    return response.data
  },

  confirmAppointment: async (id: number): Promise<Appointment> => {
    const response = await apiClient.patch(`/appointments/${id}/confirm`)
    return response.data
  },
}
