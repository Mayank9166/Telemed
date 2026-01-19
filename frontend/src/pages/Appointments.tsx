import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { appointmentsApi, Appointment } from '../api/appointments'
import { useAuthStore } from '../store/authStore'
import { useWebSocket } from '../hooks/useWebSocket'

export const Appointments = () => {
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const [appointments, setAppointments] = useState<Appointment[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<'all' | 'upcoming' | 'past'>('upcoming')

  // WebSocket for real-time updates
  const { lastMessage, isConnected } = useWebSocket(
    user?.id || 0,
    user?.role as 'doctor' | 'patient'
  )

  useEffect(() => {
    loadAppointments()
  }, [user])

  // Handle WebSocket updates
  useEffect(() => {
    if (lastMessage) {
      if (
        lastMessage.type === 'appointment_created' ||
        lastMessage.type === 'appointment_updated'
      ) {
        loadAppointments() // Reload appointments on updates
      }
    }
  }, [lastMessage])

  const loadAppointments = async () => {
    if (!user) return

    try {
      setLoading(true)
      // Use the new endpoint that handles both patient and doctor automatically
      const data = await appointmentsApi.getMyAppointments()
      setAppointments(data)
    } catch (error) {
      console.error('Failed to load appointments:', error)
      alert('Failed to load appointments')
    } finally {
      setLoading(false)
    }
  }

  const handleCancelAppointment = async (id: number) => {
    if (!confirm('Are you sure you want to cancel this appointment?')) return

    try {
      const reason = prompt('Please provide a cancellation reason:')
      if (!reason) return

      await appointmentsApi.updateAppointmentStatus(id, 'cancelled', reason)
      loadAppointments()
    } catch (error: any) {
      console.error('Failed to cancel appointment:', error)
      alert(error.response?.data?.detail || 'Failed to cancel appointment')
    }
  }

  const handleConfirmAppointment = async (id: number) => {
    try {
      await appointmentsApi.confirmAppointment(id)
      loadAppointments()
    } catch (error) {
      console.error('Failed to confirm appointment:', error)
    }
  }

  const handleJoinVideo = (appointmentId: number, startTime: string) => {
    const appointmentDate = new Date(startTime)
    const now = new Date()
    const timeDiff = appointmentDate.getTime() - now.getTime()
    const minutesDiff = timeDiff / (1000 * 60)

    // Allow joining 15 minutes before and up to 1 hour after
    if (minutesDiff < -60) {
      alert('This appointment has ended')
      return
    }
    if (minutesDiff > 15) {
      alert(`You can join this call ${Math.floor(minutesDiff)} minutes before it starts`)
      return
    }

    navigate(`/video/${appointmentId}`)
  }

  const filteredAppointments = appointments.filter((apt) => {
    const now = new Date()
    const aptTime = new Date(apt.start_time)

    if (filter === 'upcoming') {
      return aptTime >= now && apt.status !== 'cancelled'
    } else if (filter === 'past') {
      return aptTime < now || apt.status === 'completed' || apt.status === 'cancelled'
    }
    return true
  })

  const getStatusColor = (status: Appointment['status']) => {
    switch (status) {
      case 'booked':
        return 'bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200'
      case 'confirmed':
        return 'bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200'
      case 'completed':
        return 'bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200'
      case 'cancelled':
        return 'bg-red-100 dark:bg-red-900 text-red-800 dark:text-red-200'
      case 'no_show':
        return 'bg-orange-100 dark:bg-orange-900 text-orange-800 dark:text-orange-200'
      default:
        return 'bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200'
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 dark:border-blue-400"></div>
      </div>
    )
  }

  return (
    <div className="px-4 py-6 max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold dark:text-gray-100">My Appointments</h1>
        <div className="flex items-center gap-2">
          {isConnected && (
            <div className="flex items-center gap-2 text-sm text-green-600 dark:text-green-400">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              Live Updates
            </div>
          )}
          {user?.role === 'patient' && (
            <button
              onClick={() => navigate('/search-doctors')}
              className="btn-primary"
            >
              Book New Appointment
            </button>
          )}
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2 mb-6">
        <button
          onClick={() => setFilter('all')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'all'
              ? 'bg-blue-600 dark:bg-blue-700 text-white'
              : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-200 dark:hover:bg-gray-600'
          }`}
        >
          All
        </button>
        <button
          onClick={() => setFilter('upcoming')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'upcoming'
              ? 'bg-blue-600 dark:bg-blue-700 text-white'
              : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-200 dark:hover:bg-gray-600'
          }`}
        >
          Upcoming
        </button>
        <button
          onClick={() => setFilter('past')}
          className={`px-4 py-2 rounded-lg transition-colors ${
            filter === 'past'
              ? 'bg-blue-600 dark:bg-blue-700 text-white'
              : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-200 dark:hover:bg-gray-600'
          }`}
        >
          Past
        </button>
      </div>

      {/* Appointments List */}
      <div className="space-y-4">
        {filteredAppointments.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-gray-500 dark:text-gray-400">No appointments found</p>
          </div>
        ) : (
          filteredAppointments.map((apt) => (
            <div key={apt.id} className="card hover:shadow-lg transition-shadow">
              <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-lg font-semibold dark:text-gray-100">
                      {user?.role === 'patient' ? 'Dr.' : 'Patient'} #{apt.doctor_id}
                    </h3>
                    <span className={`px-3 py-1 text-xs font-medium rounded-full ${getStatusColor(apt.status)}`}>
                      {apt.status.replace('_', ' ').toUpperCase()}
                    </span>
                  </div>

                  <div className="space-y-1 text-sm text-gray-600 dark:text-gray-400">
                    <p>
                      📅 {new Date(apt.start_time).toLocaleDateString('en-IN', {
                        weekday: 'long',
                        year: 'numeric',
                        month: 'long',
                        day: 'numeric',
                        timeZone: 'Asia/Kolkata',
                      })}
                    </p>
                    <p>
                      🕐 {new Date(apt.start_time).toLocaleTimeString('en-IN', {
                        hour: '2-digit',
                        minute: '2-digit',
                        timeZone: 'Asia/Kolkata',
                      })}{' '}
                      -{' '}
                      {new Date(apt.end_time).toLocaleTimeString('en-IN', {
                        hour: '2-digit',
                        minute: '2-digit',
                        timeZone: 'Asia/Kolkata',
                      })} IST
                    </p>
                    {apt.notes && <p>📝 {apt.notes}</p>}
                    {apt.cancellation_reason && (
                      <p className="text-red-600 dark:text-red-400">❌ Cancelled: {apt.cancellation_reason}</p>
                    )}
                  </div>
                </div>

                {/* Actions */}
                <div className="flex flex-wrap gap-2">
                  {apt.status === 'booked' && user?.role === 'patient' && !apt.confirmed_by_patient && (
                    <button
                      onClick={() => handleConfirmAppointment(apt.id)}
                      className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
                    >
                      Confirm
                    </button>
                  )}

                  {(apt.status === 'booked' || apt.status === 'confirmed') && (
                    <>
                      <button
                        onClick={() => handleJoinVideo(apt.id, apt.start_time)}
                        className="px-4 py-2 bg-blue-600 dark:bg-blue-700 text-white rounded-lg hover:bg-blue-700 dark:hover:bg-blue-600 transition-colors"
                      >
                        📹 Join Video
                      </button>
                      <button
                        onClick={() => handleCancelAppointment(apt.id)}
                        className="px-4 py-2 border border-red-600 dark:border-red-500 text-red-600 dark:text-red-400 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/30 transition-colors"
                      >
                        Cancel
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
