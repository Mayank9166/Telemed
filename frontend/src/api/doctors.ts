import { apiClient } from './axios'

export interface Doctor {
  id: number
  user_id: number
  specialty: string
  clinic_name?: string
  city: string
  license_no: string
  telemedicine_enabled: boolean
  video_provider: string
  bio?: string
  consultation_fee: number
  years_of_experience?: number
  rating?: number
  total_reviews?: number
  latitude?: number
  longitude?: number
  address?: string
  email?: string
  phone?: string
}

export interface Availability {
  id: number
  doctor_id: number
  start_time: string
  end_time: string
  is_blocked: boolean
  recurrence_rule?: string
}

export const doctorsApi = {
  searchDoctors: async (
    specialty?: string,
    city?: string,
    minRating?: number,
    maxFee?: number,
    minExperience?: number
  ): Promise<Doctor[]> => {
    const params = new URLSearchParams()
    if (specialty) params.append('specialty', specialty)
    if (city) params.append('city', city)
    if (minRating !== undefined) params.append('min_rating', minRating.toString())
    if (maxFee !== undefined) params.append('max_fee', maxFee.toString())
    if (minExperience !== undefined) params.append('min_experience', minExperience.toString())
    
    const response = await apiClient.get(`/doctors?${params.toString()}`)
    return response.data
  },

  getDoctorById: async (id: number): Promise<Doctor> => {
    const response = await apiClient.get(`/doctors/${id}`)
    return response.data
  },

  getDoctorAvailability: async (
    doctorId: number,
    startDate?: string,
    endDate?: string,
    includeBlocked: boolean = false
  ): Promise<Availability[]> => {
    const params = new URLSearchParams()
    if (startDate) params.append('start_time', startDate)
    if (endDate) params.append('end_time', endDate)
    params.append('include_blocked', includeBlocked.toString())
    
    const response = await apiClient.get(
      `/doctors/${doctorId}/availability?${params.toString()}`
    )
    return response.data
  },

  createAvailability: async (
    doctorId: number,
    data: {
      start_time: string
      end_time: string
      recurrence_rule?: string
    }
  ): Promise<Availability> => {
    const response = await apiClient.post(
      `/doctors/${doctorId}/availability`,
      data
    )
    return response.data
  },

  updateAvailability: async (
    availabilityId: number,
    data: { is_blocked?: boolean }
  ): Promise<Availability> => {
    const response = await apiClient.patch(
      `/availability/${availabilityId}`,
      data
    )
    return response.data
  },
}
