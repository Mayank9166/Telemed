import { useState, useRef, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'

interface Message {
  id: number
  text: string
  sender: 'bot' | 'user'
  timestamp: Date
}

interface ChatbotProps {
  onClose: () => void
}

const responses: Record<string, string[]> = {
  greeting: [
    "Hello! I'm your TeleMed assistant. How can I help you today?",
    "Hi there! I can help you book appointments, find doctors, or answer questions about our services.",
  ],
  book: [
    "To book an appointment, please visit the 'Find Doctors' page from the menu. You can search for doctors by specialty and city, then select a doctor to view their available time slots.",
  ],
  doctors: [
    "We have doctors across multiple specialties including Cardiology, Dermatology, Pediatrics, Psychiatry, Orthopedics, Neurology, and Gynecology. You can search for doctors on the 'Find Doctors' page.",
  ],
  cost: [
    "Consultation fees vary by doctor and specialty. You can see each doctor's fee when you search for doctors. Most consultations range from ₹500 to ₹2000.",
  ],
  video: [
    "All our doctors offer video consultations through our secure platform. When you book an appointment, you'll receive a link to join the video call at your scheduled time.",
  ],
  cancel: [
    "To cancel an appointment, go to the 'Appointments' page, find your appointment, and click the cancel button. Please cancel at least 24 hours in advance if possible.",
  ],
  help: [
    "I can help you with:\n• Booking appointments\n• Finding doctors\n• Understanding our services\n• Video consultation info\n• Cancellation policies\n\nJust ask me anything!",
  ],
  default: [
    "I'm not sure I understand. Could you rephrase that? I can help with booking appointments, finding doctors, or general questions about TeleMed.",
    "I didn't quite get that. Try asking about:\n• How to book an appointment\n• Finding a doctor\n• Video consultations\n• Cancellation policies",
  ],
}

const keywords: Record<string, string> = {
  'hi|hello|hey': 'greeting',
  'book|appointment|schedule': 'book',
  'doctor|specialist|find': 'doctors',
  'cost|fee|price|pay': 'cost',
  'video|call|consultation': 'video',
  'cancel|refund': 'cancel',
  'help|support': 'help',
}

export const Chatbot = ({ onClose }: ChatbotProps) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      text: "Hello! I'm your TeleMed assistant. How can I help you today?",
      sender: 'bot',
      timestamp: new Date(),
    },
  ])
  const [input, setInput] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const navigate = useNavigate()
  const { user } = useAuthStore()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const getResponse = (userMessage: string): string => {
    const lowerMessage = userMessage.toLowerCase()

    // Check for keywords
    for (const [pattern, category] of Object.entries(keywords)) {
      const regex = new RegExp(pattern, 'i')
      if (regex.test(lowerMessage)) {
        const categoryResponses = responses[category]
        return categoryResponses[Math.floor(Math.random() * categoryResponses.length)]
      }
    }

    // Default response
    const defaultResponses = responses.default
    return defaultResponses[Math.floor(Math.random() * defaultResponses.length)]
  }

  const handleQuickAction = (action: string) => {
    if (action === 'book') {
      navigate('/search-doctors')
      onClose()
    } else if (action === 'appointments') {
      navigate('/appointments')
      onClose()
    }
  }

  const handleSend = () => {
    if (!input.trim()) return

    // Add user message
    const userMessage: Message = {
      id: messages.length + 1,
      text: input,
      sender: 'user',
      timestamp: new Date(),
    }

    setMessages([...messages, userMessage])

    // Get bot response
    setTimeout(() => {
      const botResponse: Message = {
        id: messages.length + 2,
        text: getResponse(input),
        sender: 'bot',
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, botResponse])
    }, 500)

    setInput('')
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    
    <div className="fixed bottom-4 right-4 w-96 h-[600px] bg-white dark:bg-gray-800 rounded-xl shadow-2xl flex flex-col z-50 border border-gray-200 dark:border-gray-700">
      {/* Header */}
      <div className="bg-blue-600 dark:bg-blue-700 text-white px-4 py-3 rounded-t-xl flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-white rounded-full flex items-center justify-center">
            <span className="text-blue-600 text-xl">🤖</span>
          </div>
          <div>
            <h3 className="font-semibold">TeleMed Assistant</h3>
            <p className="text-xs text-blue-100">Always here to help</p>
          </div>
        </div>
        <button
          onClick={onClose}
          className="text-white hover:text-gray-200 transition-colors"
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] px-4 py-2 rounded-lg ${
                message.sender === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100'
              }`}
            >
              <p className="text-sm whitespace-pre-line">{message.text}</p>
              <p className="text-xs mt-1 opacity-70">
                {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </p>
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Actions */}
      {user && (
        <div className="px-4 py-2 border-t border-gray-200 dark:border-gray-700 flex gap-2">
          <button
            onClick={() => handleQuickAction('book')}
            className="text-xs px-3 py-1 bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-200 rounded-full hover:bg-blue-200 dark:hover:bg-blue-800 transition-colors"
          >
            📅 Book Appointment
          </button>
          <button
            onClick={() => handleQuickAction('appointments')}
            className="text-xs px-3 py-1 bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-200 rounded-full hover:bg-blue-200 dark:hover:bg-blue-800 transition-colors"
          >
            📋 My Appointments
          </button>
        </div>
      )}

      {/* Input */}
      <div className="p-4 border-t border-gray-200 dark:border-gray-700">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message..."
            className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim()}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          </button>
        </div>
      </div>
    </div>
    
  )
}
