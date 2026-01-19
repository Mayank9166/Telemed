import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet'
import { Icon } from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { Doctor } from '../api/doctors'

interface DoctorMapProps {
  doctors: Doctor[]
  onDoctorSelect: (doctor: Doctor) => void
}

// Fix for default marker icons in React Leaflet
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'

const defaultIcon = new Icon({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41]
})

export const DoctorMap = ({ doctors, onDoctorSelect }: DoctorMapProps) => {
  // Filter doctors with valid coordinates
  const doctorsWithLocation = doctors.filter(
    (d) => d.latitude !== null && d.latitude !== undefined && 
           d.longitude !== null && d.longitude !== undefined
  )

  // Default to India center if no doctors with location
  const center: [number, number] = doctorsWithLocation.length > 0
    ? [doctorsWithLocation[0].latitude!, doctorsWithLocation[0].longitude!]
    : [20.5937, 78.9629] // Center of India

  if (doctorsWithLocation.length === 0) {
    return (
      <div className="card text-center py-12">
        <p className="text-gray-500 dark:text-gray-400">
          No doctors with location data available. Doctors need to add their location to appear on the map.
        </p>
      </div>
    )
  }

  return (
    <div className="card p-0 overflow-hidden" style={{ height: '500px' }}>
      <MapContainer
        center={center}
        zoom={5}
        style={{ height: '100%', width: '100%' }}
        className="z-0"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {doctorsWithLocation.map((doctor) => (
          <Marker
            key={doctor.id}
            position={[doctor.latitude!, doctor.longitude!]}
            icon={defaultIcon}
          >
            <Popup>
              <div className="p-2">
                <h3 className="font-semibold text-lg mb-1">
                  Dr. {doctor.email?.split('@')[0] || `Doctor ${doctor.id}`}
                </h3>
                <p className="text-sm text-blue-600 mb-2">{doctor.specialty}</p>
                <div className="space-y-1 text-sm text-gray-600 mb-3">
                  <p>📍 {doctor.city}</p>
                  {doctor.years_of_experience && doctor.years_of_experience > 0 && (
                    <p>👨‍⚕️ {doctor.years_of_experience} years exp</p>
                  )}
                  {doctor.rating && doctor.rating > 0 && (
                    <p>⭐ {doctor.rating.toFixed(1)} rating</p>
                  )}
                  <p>💰 ₹{(doctor.consultation_fee / 100).toFixed(0)}</p>
                </div>
                <button
                  onClick={() => onDoctorSelect(doctor)}
                  className="btn-primary w-full text-sm py-2"
                >
                  Book Appointment
                </button>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  )
}
