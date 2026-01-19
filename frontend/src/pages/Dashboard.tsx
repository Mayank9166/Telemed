import { useAuthStore } from '../store/authStore'

export const Dashboard = () => {
  const { user } = useAuthStore()

  return (
    <div className="px-4 py-6">
      <h1 className="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-6">
        Welcome, {user?.email}!
      </h1>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold mb-2 dark:text-gray-100">Your Profile</h3>
          <p className="text-gray-600 dark:text-gray-400">Role: {user?.role}</p>
          <p className="text-gray-600 dark:text-gray-400">Email: {user?.email}</p>
        </div>
        
        {user?.role === 'patient' && (
          <div className="card">
            <h3 className="text-lg font-semibold mb-2 dark:text-gray-100">Quick Actions</h3>
            <a href="/search-doctors" className="btn-primary block text-center mt-4">
              Find a Doctor
            </a>
          </div>
        )}
        
        {user?.role === 'doctor' && (
          <div className="card">
            <h3 className="text-lg font-semibold mb-2 dark:text-gray-100">Quick Actions</h3>
            <a href="/calendar" className="btn-primary block text-center mt-4">
              Manage Schedule
            </a>
          </div>
        )}
      </div>
    </div>
  )
}
