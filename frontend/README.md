# Telemedicine Appointment Scheduler - Frontend

React-based frontend for the telemedicine platform with real-time updates and video consultations.

## Tech Stack

- **React 18** with TypeScript
- **Vite** for build tooling
- **TailwindCSS** for styling
- **React Router** for navigation
- **React Query** for server state management
- **Zustand** for client state management
- **Axios** with JWT interceptors
- **React Big Calendar** for doctor scheduling
- **Playwright** for E2E testing

## Development

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm test
npm run test:e2e

# Lint code
npm run lint
```

## Environment Variables

Create a `.env` file:

```env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000
```

## Project Structure

```
src/
├── api/           # API client and endpoints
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
