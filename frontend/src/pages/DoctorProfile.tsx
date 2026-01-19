import { useState, useEffect } from 'react'
import { useAuthStore } from '../store/authStore'
import { apiClient } from '../api/axios'

interface DoctorProfile {
  specialty: string
  clinic_name: string
  city: string
  license_no: string
  bio: string
  consultation_fee: number
  years_of_experience: number
  address: string
  latitude: number | null
  longitude: number | null
}

export const DoctorProfile = () => {
  const { user } = useAuthStore()
  const [loading, setLoading] = useState(false)
  const [name, setName] = useState('')
  const [profile, setProfile] = useState<DoctorProfile>({
    specialty: '',
    clinic_name: '',
    city: '',
    license_no: '',
    bio: '',
    consultation_fee: 0,
    years_of_experience: 0,
    address: '',
    latitude: null,
    longitude: null,
  })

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
    loadProfile()
  }, [])

  const loadProfile = async () => {
    try {
      // Load user data for name
      const userResponse = await apiClient.get('/users/me')
      if (userResponse.data) {
        setName(userResponse.data.name || '')
      }

      // Load doctor profile
      const response = await apiClient.get('/doctors/profile')
      if (response.data) {
        setProfile({
          specialty: response.data.specialty || '',
          clinic_name: response.data.clinic_name || '',
          city: response.data.city || '',
          license_no: response.data.license_no || '',
          bio: response.data.bio || '',
          consultation_fee: response.data.consultation_fee || 0,
          years_of_experience: response.data.years_of_experience || 0,
          address: response.data.address || '',
          latitude: response.data.latitude || null,
          longitude: response.data.longitude || null,
        })
      }
    } catch (error: any) {
      console.error('Failed to load profile:', error)
      // Profile doesn't exist yet - use default empty values
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    try {
      // Update user name
      if (name) {
        await apiClient.patch('/users/me', { name })
      }

      // Update doctor profile
      await apiClient.post('/doctors/profile', {
        ...profile,
        consultation_fee: Number(profile.consultation_fee),
        years_of_experience: Number(profile.years_of_experience),
        latitude: profile.latitude ? Number(profile.latitude) : null,
        longitude: profile.longitude ? Number(profile.longitude) : null,
      })

      alert('Profile updated successfully!')
    } catch (error: any) {
      console.error('Failed to update profile:', error)
      alert(error.response?.data?.detail || 'Failed to update profile. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleGetCurrentLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setProfile({
            ...profile,
            latitude: position.coords.latitude,
            longitude: position.coords.longitude,
          })
          alert('Location captured! Coordinates have been filled in.')
        },
        (error) => {
          alert('Failed to get location. Please enter coordinates manually or enable location permissions.')
          console.error('Geolocation error:', error)
        }
      )
    } else {
      alert('Geolocation is not supported by your browser.')
    }
  }

  return (
    <div className="px-4 py-6 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold mb-6 dark:text-gray-100">Doctor Profile</h1>

      <form onSubmit={handleSubmit} className="card space-y-6">
        {/* Name Field */}
        <div>
          <label className="label">Full Name *</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            placeholder="Dr. Your Name"
            className="input"
          />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Specialty */}
          <div>
            <label className="label">Specialty *</label>
            <select
              value={profile.specialty}
              onChange={(e) => setProfile({ ...profile, specialty: e.target.value })}
              required
              className="input"
            >
              <option value="">Select Specialty</option>
              {specialties.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>

          {/* City */}
          <div>
            <label className="label">City *</label>
            <select
              value={profile.city}
              onChange={(e) => setProfile({ ...profile, city: e.target.value })}
              required
              className="input"
            >
              <option value="">Select City</option>
              {cities.map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>

          {/* Clinic Name */}
          <div>
            <label className="label">Clinic Name</label>
            <input
              type="text"
              value={profile.clinic_name}
              onChange={(e) => setProfile({ ...profile, clinic_name: e.target.value })}
              placeholder="Your clinic or hospital name"
              className="input"
            />
          </div>

          {/* License Number */}
          <div>
            <label className="label">License Number *</label>
            <input
              type="text"
              value={profile.license_no}
              onChange={(e) => setProfile({ ...profile, license_no: e.target.value })}
              required
              placeholder="Medical license number"
              className="input"
            />
          </div>

          {/* Years of Experience */}
          <div>
            <label className="label">Years of Experience</label>
            <input
              type="number"
              value={profile.years_of_experience}
              onChange={(e) => setProfile({ ...profile, years_of_experience: Number(e.target.value) })}
              min="0"
              placeholder="e.g., 10"
              className="input"
            />
          </div>

          {/* Consultation Fee */}
          <div>
            <label className="label">Consultation Fee (₹)</label>
            <input
              type="number"
              value={profile.consultation_fee / 100}
              onChange={(e) => setProfile({ ...profile, consultation_fee: Number(e.target.value) * 100 })}
              min="0"
              placeholder="e.g., 500"
              className="input"
            />
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Enter amount in rupees</p>
          </div>
        </div>

        {/* Bio */}
        <div>
          <label className="label">Bio</label>
          <textarea
            value={profile.bio}
            onChange={(e) => setProfile({ ...profile, bio: e.target.value })}
            rows={4}
            placeholder="Tell patients about yourself, your expertise, and experience..."
            className="input"
          />
        </div>

        {/* Address */}
        <div>
          <label className="label">Clinic Address</label>
          <input
            type="text"
            value={profile.address}
            onChange={(e) => setProfile({ ...profile, address: e.target.value })}
            placeholder="Full address of your clinic"
            className="input"
          />
        </div>

        {/* Location Section */}
        <div className="border-t border-gray-200 dark:border-gray-700 pt-6">
          <h3 className="text-lg font-semibold mb-4 dark:text-gray-100">
            📍 Location Coordinates (for Map)
          </h3>
          <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
            Add your location to appear on the map view for patients. You can use the button below to auto-detect, or enter manually.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
            <div>
              <label className="label">Latitude</label>
              <input
                type="number"
                step="any"
                value={profile.latitude || ''}
                onChange={(e) => setProfile({ ...profile, latitude: e.target.value ? Number(e.target.value) : null })}
                placeholder="e.g., 19.0760"
                className="input"
              />
            </div>

            <div>
              <label className="label">Longitude</label>
              <input
                type="number"
                step="any"
                value={profile.longitude || ''}
                onChange={(e) => setProfile({ ...profile, longitude: e.target.value ? Number(e.target.value) : null })}
                placeholder="e.g., 72.8777"
                className="input"
              />
            </div>
          </div>

          <button
            type="button"
            onClick={handleGetCurrentLocation}
            className="btn-secondary"
          >
            📍 Use Current Location
          </button>
        </div>

        {/* Submit Button */}
        <div className="flex justify-end gap-3 pt-4 border-t border-gray-200 dark:border-gray-700">
          <button
            type="submit"
            disabled={loading}
            className="btn-primary"
          >
            {loading ? 'Saving...' : 'Save Profile'}
          </button>
        </div>
      </form>
    </div>
  )
}
