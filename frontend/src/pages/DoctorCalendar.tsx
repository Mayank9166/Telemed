import { useState, useEffect, useCallback } from 'react'
import { Calendar, momentLocalizer, View, SlotInfo } from 'react-big-calendar'
import moment from 'moment'
import 'moment-timezone'
import 'react-big-calendar/lib/css/react-big-calendar.css'
import { doctorsApi } from '../api/doctors'
import { appointmentsApi, Appointment } from '../api/appointments'
import { useAuthStore } from '../store/authStore'
import { useWebSocket } from '../hooks/useWebSocket'

// Set default timezone to IST
moment.tz.setDefault('Asia/Kolkata')
const localizer = momentLocalizer(moment)

interface CalendarEvent {
  id: string | number
  title: string
  start: Date
  end: Date
  type: 'appointment' | 'availability' | 'blocked'
  data?: any
}

export const DoctorCalendar = () => {
  const { user, accessToken } = useAuthStore()
  const [events, setEvents] = useState<CalendarEvent[]>([])
  const [view, setView] = useState<View>('week')
  const [date, setDate] = useState(new Date())
  const [showModal, setShowModal] = useState(false)
  const [selectedSlot, setSelectedSlot] = useState<SlotInfo | null>(null)
  const [doctorId, setDoctorId] = useState<number | null>(null)
  
  // Form state for creating availability
  const [availabilityDate, setAvailabilityDate] = useState('')
  const [startTime, setStartTime] = useState('')
  const [endTime, setEndTime] = useState('')
  const [isRecurring, setIsRecurring] = useState(false)

  // WebSocket for real-time updates - only connect if user and doctorId exist
  const { lastMessage } = useWebSocket(
    doctorId || 0,
    'doctor',
    !doctorId // disable if no doctorId loaded yet
  )

  useEffect(() => {
    if (user?.role === 'doctor') {
      loadDoctorProfile()
    }
  }, [user])

  useEffect(() => {
    if (doctorId) {
      loadCalendarData()
    }
  }, [doctorId, date, view])

  // Handle WebSocket messages
  useEffect(() => {
    if (lastMessage) {
      if (
        lastMessage.type === 'appointment_created' ||
        lastMessage.type === 'appointment_updated' ||
        lastMessage.type === 'availability_updated'
      ) {
        loadCalendarData()
      }
    }
  }, [lastMessage])

  const loadDoctorProfile = async () => {
    try {
      // First, create doctor profile if it doesn't exist
      if (!user || !accessToken) return

      try {
        // Try to create/update doctor profile with minimal data
        const response = await fetch('http://localhost:8000/doctors/profile', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${accessToken}`
          },
          body: JSON.stringify({
            specialty: 'General Practice',
            city: 'Mumbai',
            license_no: `LIC-${user.id}-${Date.now()}`
          })
        })
        
        if (response.ok) {
          const doctorProfile = await response.json()
          setDoctorId(doctorProfile.id)
        } else {
          alert('Please complete your doctor profile first. Go to Dashboard and set up your profile.')
        }
      } catch (err) {
        console.error('Failed to get doctor profile:', err)
        alert('Error loading doctor profile. Please try again.')
      }
    } catch (error) {
      console.error('Failed to load doctor profile:', error)
    }
  }

  const loadCalendarData = async () => {
    if (!doctorId) return

    try {
      const startDate = moment(date).startOf(view).toISOString()
      const endDate = moment(date).endOf(view).toISOString()

      // Load availability slots (include blocked for doctor's view)
      const availability = await doctorsApi.getDoctorAvailability(
        doctorId,
        startDate,
        endDate,
        true
      )

      // Load appointments
      const appointments = await appointmentsApi.getDoctorAppointments(doctorId)

      // Convert to calendar events with IST times and unique keys
      const availabilityEvents: CalendarEvent[] = availability.map((slot) => {
        const start = new Date(slot.start_time)
        const end = new Date(slot.end_time)
        const timeStr = start.toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata' })
        return {
          id: `availability-${slot.id}`,
          title: slot.is_blocked ? 'Blocked' : `Available ${timeStr}`,
          start,
          end,
          type: slot.is_blocked ? 'blocked' : 'availability',
          data: slot,
        }
      })

      const appointmentEvents: CalendarEvent[] = appointments.map((apt) => {
        const start = new Date(apt.start_time)
        const end = new Date(apt.end_time)
        const timeStr = start.toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata' })
        return {
          id: `appointment-${apt.id}`,
          title: `Appointment ${timeStr} - ${apt.status}`,
          start,
          end,
          type: 'appointment',
          data: apt,
        }
      })

      // Filter out availability slots that overlap with appointments
      const filteredAvailability = availabilityEvents.filter(avail => {
        // Check if this availability slot overlaps with any appointment
        return !appointmentEvents.some(apt => {
          return (
            (avail.start >= apt.start && avail.start < apt.end) ||
            (avail.end > apt.start && avail.end <= apt.end) ||
            (avail.start <= apt.start && avail.end >= apt.end)
          )
        })
      })

      setEvents([...filteredAvailability, ...appointmentEvents])
    } catch (error) {
      console.error('Failed to load calendar data:', error)
    }
  }

  const handleSelectSlot = (slotInfo: SlotInfo) => {
    // Removed - calendar is now read-only
  }

  const handleCreateAvailabilityFromForm = async () => {
    console.log('Form values:', { doctorId, availabilityDate, startTime, endTime })
    
    if (!doctorId || !availabilityDate || !startTime || !endTime) {
      alert('Please fill in all date and time fields')
      return
    }

    try {
      // Create datetime strings in IST format without timezone conversion
      // Format: YYYY-MM-DD HH:MM:SS (will be stored as-is in database)
      const startDateTime = `${availabilityDate}T${startTime}:00`
      const endDateTime = `${availabilityDate}T${endTime}:00`
      
      // Validate times using Date objects for comparison only
      const startDate = new Date(`${availabilityDate}T${startTime}`)
      const endDate = new Date(`${availabilityDate}T${endTime}`)
      
      if (endDate <= startDate) {
        alert('End time must be after start time on the same day')
        return
      }
      
      const now = new Date()
      if (startDate < now) {
        const nowStr = now.toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Kolkata' })
        alert(`Cannot create availability in the past. Current time is ${nowStr}. Please select a future time.`)
        return
      }

      console.log('Creating availability:', {
        inputStart: `${availabilityDate} ${startTime}`,
        inputEnd: `${availabilityDate} ${endTime}`,
        startDateTime,
        endDateTime,
      })

      await doctorsApi.createAvailability(doctorId, {
        start_time: startDateTime,
        end_time: endDateTime,
        recurrence_rule: isRecurring ? 'FREQ=WEEKLY;COUNT=12' : undefined,
      })

      alert('Availability created successfully!')
      setShowModal(false)
      // Reset form
      setAvailabilityDate('')
      setStartTime('')
      setEndTime('')
      setIsRecurring(false)
      loadCalendarData()
    } catch (error: any) {
      console.error('Failed to create availability:', error)
      const errorMessage = error.response?.data?.detail 
        || error.response?.data?.message
        || error.message 
        || 'Failed to create availability. Please try again.'
      alert(typeof errorMessage === 'string' ? errorMessage : JSON.stringify(errorMessage))
    }
  }

  const handleToggleBlock = async (eventId: string | number) => {
    try {
      const event = events.find((e) => e.id === eventId)
      if (!event || event.type !== 'availability') return

      // Extract actual availability ID from prefixed string
      const availabilityId = event.data.id

      await doctorsApi.updateAvailability(availabilityId, {
        is_blocked: !event.data.is_blocked,
      })

      loadCalendarData()
    } catch (error) {
      console.error('Failed to update availability:', error)
    }
  }

  const eventStyleGetter = (event: CalendarEvent) => {
    let backgroundColor = '#3174ad'
    
    if (event.type === 'appointment') {
      backgroundColor = '#10b981' // green
    } else if (event.type === 'blocked') {
      backgroundColor = '#ef4444' // red
    } else if (event.type === 'availability') {
      backgroundColor = '#3b82f6' // blue
    }

    return {
      style: {
        backgroundColor,
        borderRadius: '5px',
        opacity: 0.8,
        color: 'white',
        border: '0px',
        display: 'block',
      },
    }
  }

  return (
    <div className="px-4 py-6 max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold dark:text-gray-100">My Calendar</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setDate(new Date())}
            className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 dark:bg-gray-800 dark:text-gray-200 transition-colors"
          >
            Today
          </button>
          <button
            onClick={() => setShowModal(true)}
            className="px-4 py-2 bg-blue-600 dark:bg-blue-700 text-white rounded-lg hover:bg-blue-700 dark:hover:bg-blue-600 transition-colors"
          >
            + Add Availability
          </button>
        </div>
      </div>

      <div className="card mb-4">
        <div className="flex gap-4 mb-4">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-blue-500 rounded"></div>
            <span className="text-sm dark:text-gray-300">Available</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-green-500 rounded"></div>
            <span className="text-sm dark:text-gray-300">Appointments</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-red-500 rounded"></div>
            <span className="text-sm dark:text-gray-300">Blocked</span>
          </div>
        </div>
        <p className="text-sm text-gray-600 dark:text-gray-400">
          View your schedule below. Click existing slots to block/unblock them.
        </p>
      </div>

      <div className="card" style={{ height: '600px' }}>
        <Calendar
          localizer={localizer}
          events={events}
          startAccessor="start"
          endAccessor="end"
          view={view}
          onView={setView}
          date={date}
          onNavigate={setDate}
          onSelectEvent={(event) => {
            if (event.type === 'availability') {
              if (confirm(`Do you want to ${event.data.is_blocked ? 'unblock' : 'block'} this slot?`)) {
                handleToggleBlock(event.id)
              }
            }
          }}
          selectable={false}
          eventPropGetter={eventStyleGetter}
          step={30}
          timeslots={2}
          defaultView="week"
          views={['month', 'week', 'day']}
        />
      </div>

      {/* Create Availability Modal with Form */}
      {showModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white dark:bg-gray-800 rounded-lg p-6 max-w-md w-full mx-4 max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-bold mb-4 dark:text-gray-100">Add Availability</h2>
            
            <div className="space-y-4">
              <div>
                <label className="label">
                  Date
                </label>
                <input
                  type="date"
                  value={availabilityDate}
                  onChange={(e) => setAvailabilityDate(e.target.value)}
                  min={new Date().toISOString().split('T')[0]}
                  className="input"
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">
                    Start Time (IST)
                  </label>
                  <input
                    type="time"
                    value={startTime}
                    onChange={(e) => setStartTime(e.target.value)}
                    className="input"
                  />
                </div>

                <div>
                  <label className="label">
                    End Time (IST)
                  </label>
                  <input
                    type="time"
                    value={endTime}
                    onChange={(e) => setEndTime(e.target.value)}
                    className="input"
                  />
                </div>
              </div>

              {availabilityDate && startTime && endTime && (
                <div className="p-3 bg-blue-50 dark:bg-blue-900/30 border border-blue-200 dark:border-blue-700 rounded-md">
                  <p className="text-sm font-medium text-blue-900 dark:text-blue-200 mb-1">Preview:</p>
                  <p className="text-sm text-blue-700 dark:text-blue-300">
                    {availabilityDate} from {startTime} to {endTime} IST
                  </p>
                </div>
              )}

              <div className="flex items-center">
                <input
                  type="checkbox"
                  id="recurring"
                  checked={isRecurring}
                  onChange={(e) => setIsRecurring(e.target.checked)}
                  className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 dark:border-gray-600 rounded"
                />
                <label htmlFor="recurring" className="ml-2 block text-sm text-gray-700 dark:text-gray-300">
                  Repeat weekly for 12 weeks
                </label>
              </div>

              {isRecurring && (
                <p className="text-xs text-gray-500 dark:text-gray-400 pl-6">
                  This will create the same time slot every week for the next 12 weeks
                </p>
              )}
            </div>

            <div className="flex gap-3 mt-6">
              <button
                onClick={() => {
                  setShowModal(false)
                  setAvailabilityDate('')
                  setStartTime('')
                  setEndTime('')
                  setIsRecurring(false)
                }}
                className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 dark:bg-gray-800 dark:text-gray-200 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleCreateAvailabilityFromForm}
                disabled={!availabilityDate || !startTime || !endTime}
                className="flex-1 px-4 py-2 bg-blue-600 dark:bg-blue-700 text-white rounded-lg hover:bg-blue-700 dark:hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                Create Availability
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
