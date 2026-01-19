import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { doctorsApi, Doctor } from '../api/doctors'
import { DoctorMap } from '../components/DoctorMap'

export const DoctorSearch = () => {
  const navigate = useNavigate()
  const [doctors, setDoctors] = useState<Doctor[]>([])
  const [loading, setLoading] = useState(false)
  const [specialty, setSpecialty] = useState('')
  const [city, setCity] = useState('')
  const [minRating, setMinRating] = useState<number | ''>('')
  const [maxFee, setMaxFee] = useState<number | ''>('')
  const [minExperience, setMinExperience] = useState<number | ''>('')
  const [selectedDoctor, setSelectedDoctor] = useState<Doctor | null>(null)
  const [viewMode, setViewMode] = useState<'list' | 'map'>('list')

  const specialties = [
    'General Practice',
    'Cardiology',
    'Dermatology',
    'Pediatrics',
    'Psychiatry',
    'Orthopedics',
    'Neurology',
    'Gynecology',
  ]

  const cities = [
    'Mumbai',
    'Delhi',
    'Bangalore',
    'Hyderabad',
    'Chennai',
    'Kolkata',
    'Pune',
    'Ahmedabad',
  ]

  useEffect(() => {
    searchDoctors()
  }, [])

  const searchDoctors = async () => {
    setLoading(true)
    try {
      const results = await doctorsApi.searchDoctors(
        specialty || undefined,
        city || undefined,
        minRating !== '' ? Number(minRating) : undefined,
        maxFee !== '' ? Number(maxFee) : undefined,
        minExperience !== '' ? Number(minExperience) : undefined
      )
      setDoctors(results)
    } catch (error) {
      console.error('Failed to search doctors:', error)
      alert('Failed to load doctors. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    searchDoctors()
  }

  return (
    <div className="px-4 py-6 max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold dark:text-gray-100">Find a Doctor</h1>
        
        {/* View Toggle */}
        <div className="flex gap-2 bg-gray-100 dark:bg-gray-800 p-1 rounded-lg">
          <button
            type="button"
            onClick={() => setViewMode('list')}
            className={`px-4 py-2 rounded-md transition-colors ${
              viewMode === 'list'
                ? 'bg-white dark:bg-gray-700 text-blue-600 dark:text-blue-400 shadow-sm'
                : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200'
            }`}
          >
            📋 List View
          </button>
          <button
            type="button"
            onClick={() => setViewMode('map')}
            className={`px-4 py-2 rounded-md transition-colors ${
              viewMode === 'map'
                ? 'bg-white dark:bg-gray-700 text-blue-600 dark:text-blue-400 shadow-sm'
                : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200'
            }`}
          >
            🗺️ Map View
          </button>
        </div>
      </div>

      {/* Search Filters */}
      <form onSubmit={handleSearch} className="card mb-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div>
            <label className="label">
              Specialty
            </label>
            <select
              value={specialty}
              onChange={(e) => setSpecialty(e.target.value)}
              className="input"
            >
              <option value="">All Specialties</option>
              {specialties.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="label">
              City
            </label>
            <select
              value={city}
              onChange={(e) => setCity(e.target.value)}
              className="input"
            >
              <option value="">All Cities</option>
              {cities.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="label">
              Min Rating
            </label>
            <select
              value={minRating}
              onChange={(e) => setMinRating(e.target.value === '' ? '' : Number(e.target.value))}
              className="input"
            >
              <option value="">Any Rating</option>
              <option value="3">3+ Stars</option>
              <option value="4">4+ Stars</option>
              <option value="4.5">4.5+ Stars</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="label">
              Max Fee (₹)
            </label>
            <input
              type="number"
              value={maxFee}
              onChange={(e) => setMaxFee(e.target.value === '' ? '' : Number(e.target.value))}
              placeholder="e.g., 1000"
              min="0"
              className="input"
            />
          </div>

          <div>
            <label className="label">
              Min Experience (years)
            </label>
            <select
              value={minExperience}
              onChange={(e) => setMinExperience(e.target.value === '' ? '' : Number(e.target.value))}
              className="input"
            >
              <option value="">Any Experience</option>
              <option value="5">5+ years</option>
              <option value="10">10+ years</option>
              <option value="15">15+ years</option>
              <option value="20">20+ years</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              type="submit"
              disabled={loading}
              className="btn-primary w-full"
            >
              {loading ? 'Searching...' : 'Search'}
            </button>
          </div>
        </div>
      </form>

      {/* Results */}
      {viewMode === 'list' ? (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {doctors.map((doctor) => (
          <div key={doctor.id} className="card hover:shadow-lg transition-shadow">
            <div className="flex items-start justify-between mb-3">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                  Dr. {doctor.email?.split('@')[0] || `Doctor ${doctor.id}`}
                </h3>
                <p className="text-sm text-blue-600 dark:text-blue-400">{doctor.specialty}</p>
                {doctor.rating !== undefined && doctor.rating > 0 && (
                  <div className="flex items-center gap-1 mt-1">
                    <span className="text-yellow-500">★</span>
                    <span className="text-sm font-medium dark:text-gray-200">{doctor.rating.toFixed(1)}</span>
                    {doctor.total_reviews !== undefined && doctor.total_reviews > 0 && (
                      <span className="text-xs text-gray-500 dark:text-gray-400">({doctor.total_reviews} reviews)</span>
                    )}
                  </div>
                )}
              </div>
              {doctor.telemedicine_enabled && (
                <span className="px-2 py-1 text-xs bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200 rounded">
                  Video Available
                </span>
              )}
            </div>

            <div className="space-y-2 text-sm text-gray-600 dark:text-gray-400 mb-4">
              <p>📍 {doctor.city}</p>
              {doctor.clinic_name && <p>🏥 {doctor.clinic_name}</p>}
              {doctor.years_of_experience !== undefined && doctor.years_of_experience > 0 && (
                <p>👨‍⚕️ {doctor.years_of_experience} years experience</p>
              )}
              <p>💰 ₹{(doctor.consultation_fee / 100).toFixed(0)}</p>
            </div>

            {doctor.bio && (
              <p className="text-sm text-gray-700 dark:text-gray-300 mb-4 line-clamp-3">{doctor.bio}</p>
            )}

            <button
              onClick={() => setSelectedDoctor(doctor)}
              className="btn-primary w-full"
            >
              Book Appointment
            </button>
          </div>
        ))}
          </div>

          {doctors.length === 0 && !loading && (
            <div className="text-center py-12">
              <p className="text-gray-500 dark:text-gray-400 text-lg">No doctors found. Try adjusting your filters.</p>
            </div>
          )}
        </>
      ) : (
        <DoctorMap doctors={doctors} onDoctorSelect={setSelectedDoctor} />
      )}

      {/* Booking Modal */}
      {selectedDoctor && (
        <BookingModal
          doctor={selectedDoctor}
          onClose={() => setSelectedDoctor(null)}
        />
      )}
    </div>
  )
}

// Booking Modal Component
interface BookingModalProps {
  doctor: Doctor
  onClose: () => void
}

const BookingModal = ({ doctor, onClose }: BookingModalProps) => {
  const navigate = useNavigate()
  const [availableSlots, setAvailableSlots] = useState<any[]>([])
  const [selectedSlot, setSelectedSlot] = useState<any | null>(null)
  const [loading, setLoading] = useState(true)
  const [notes, setNotes] = useState('')

  useEffect(() => {
    loadAvailability()
  }, [])

  const loadAvailability = async () => {
    try {
      const startDate = new Date().toISOString()
      const endDate = new Date(Date.now() + 14 * 24 * 60 * 60 * 1000).toISOString()
      const slots = await doctorsApi.getDoctorAvailability(doctor.id, startDate, endDate)
      
      console.log('=== AVAILABILITY DEBUG ===')
      console.log('Current time:', new Date().toISOString())
      console.log('Fetched slots:', slots)
      
      // Filter out blocked slots AND past slots
      const now = new Date()
      const futureSlots = slots.filter((s) => {
        const slotStart = new Date(s.start_time)
        const isFuture = slotStart > now
        console.log(`Slot ${s.id}: start=${s.start_time}, slotStart=${slotStart.toISOString()}, now=${now.toISOString()}, isFuture=${isFuture}, isBlocked=${s.is_blocked}`)
        return !s.is_blocked && isFuture
      })
      
      console.log('Filtered future slots:', futureSlots)
      setAvailableSlots(futureSlots)
    } catch (error) {
      console.error('Failed to load availability:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleBook = async () => {
    if (!selectedSlot) return

    try {
      const { appointmentsApi } = await import('../api/appointments')
      
      // Use the slot times directly (already in IST format from backend)
      await appointmentsApi.createAppointment({
        doctor_id: doctor.id,
        start_time: selectedSlot.start_time,
        end_time: selectedSlot.end_time,
        notes,
      })
      alert('Appointment booked successfully!')
      onClose()
      navigate('/appointments')
    } catch (error: any) {
      console.error('Failed to book appointment:', error)
      const errorMessage = error.response?.data?.detail 
        || error.response?.data?.message
        || error.message 
        || 'Failed to book appointment. Please try again.'
      alert(typeof errorMessage === 'string' ? errorMessage : JSON.stringify(errorMessage))
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white dark:bg-gray-800 rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-start mb-6">
            <h2 className="text-2xl font-bold dark:text-gray-100">Book Appointment</h2>
            <button onClick={onClose} className="text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200 text-2xl">
              ×
            </button>
          </div>

          <div className="mb-6">
            <h3 className="font-semibold text-lg dark:text-gray-100">
              Dr. {doctor.email?.split('@')[0] || `Doctor ${doctor.id}`}
            </h3>
            <p className="text-gray-600 dark:text-gray-400">{doctor.specialty} • {doctor.city}</p>
          </div>

          {loading ? (
            <p className="text-center py-8 dark:text-gray-300">Loading available slots...</p>
          ) : availableSlots.length === 0 ? (
            <p className="text-center py-8 text-gray-500 dark:text-gray-400">No available slots in the next 14 days</p>
          ) : (
            <>
              <div className="mb-6">
                <label className="label">
                  Select Time Slot
                </label>
                <div className="grid grid-cols-2 gap-3 max-h-64 overflow-y-auto">
                  {availableSlots.map((slot) => (
                    <button
                      key={slot.id}
                      onClick={() => setSelectedSlot(slot)}
                      className={`p-3 border rounded-lg text-sm text-left transition-colors ${
                        selectedSlot?.id === slot.id
                          ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/30 dark:border-blue-400 dark:text-gray-100'
                          : 'border-gray-300 dark:border-gray-600 hover:border-blue-300 dark:hover:border-blue-500 dark:text-gray-200 dark:bg-gray-700/50'
                      }`}
                    >
                      <div className="font-medium">
                        {new Date(slot.start_time).toLocaleString('en-IN', {
                          month: 'short',
                          day: 'numeric',
                          year: 'numeric',
                          hour: 'numeric',
                          minute: '2-digit',
                          timeZone: 'Asia/Kolkata',
                        })} IST
                      </div>
                      <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                        {new Date(slot.start_time).toLocaleTimeString('en-IN', {
                          hour: 'numeric',
                          minute: '2-digit',
                          timeZone: 'Asia/Kolkata',
                        })} - {new Date(slot.end_time).toLocaleTimeString('en-IN', {
                          hour: 'numeric',
                          minute: '2-digit',
                          timeZone: 'Asia/Kolkata',
                        })} IST
                      </div>
                    </button>
                  ))}
                </div>
              </div>

              <div className="mb-6">
                <label className="label">
                  Notes (Optional)
                </label>
                <textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  rows={3}
                  className="input"
                  placeholder="Any specific concerns or information..."
                />
              </div>

              <div className="flex gap-3">
                <button onClick={onClose} className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 dark:bg-gray-700 dark:text-gray-200 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-600 transition-colors">
                  Cancel
                </button>
                <button
                  onClick={handleBook}
                  disabled={!selectedSlot}
                  className="flex-1 btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  Confirm Booking
                </button>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
