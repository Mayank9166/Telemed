# Frontend - React UI

This is the frontend for the telemedicine platform.

**For setup and running instructions, see the main [SETUP_AND_RUN.md](../SETUP_AND_RUN.md) in the project root.**

## Tech Stack

- **React 18** with TypeScript
- **Vite** for fast development & build
- **TailwindCSS** for styling
- **React Router** for navigation
- **Zustand** for state management
- **Axios** with JWT interceptors for API calls
- **React Big Calendar** for doctor availability calendar

## Project Structure

```
src/
├── pages/           # Page components (Login, Dashboard, Appointments, VideoCall, etc.)
├── components/      # Reusable UI components (Layout, ProtectedRoute, etc.)
├── api/             # API client functions
├── hooks/           # Custom React hooks
├── store/           # Zustand state stores (authStore, themeStore)
└── App.tsx          # Main app component with routing
```

## Key Pages

- **Login.tsx** - User login/registration
- **Dashboard.tsx** - Main dashboard (different for patient vs doctor)
- **DoctorSearch.tsx** - Patient searches for doctors
- **DoctorCalendar.tsx** - Patient views doctor availability and books appointments
- **Appointments.tsx** - View all appointments for patient/doctor
- **VideoCall.tsx** - Video call interface using Twilio SDK
- **DoctorProfile.tsx** - Doctor profile details

## Quick Commands

```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Run E2E tests
npm run test:e2e
```

See [SETUP_AND_RUN.md](../SETUP_AND_RUN.md) for complete instructions.

├── components/    # Reusable components
├── pages/         # Page components
├── store/         # State management
├── hooks/         # Custom React hooks
└── types/         # TypeScript types
```

## Features

- JWT authentication with auto-refresh
- Role-based routing (patient/doctor/admin)
- Real-time WebSocket updates
- Doctor search and filtering
- Appointment booking and management
- Video consultation integration
- Responsive design
