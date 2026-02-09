# 🎬 Video Call Testing Guide - One Laptop Method

This guide explains how to test the complete video calling functionality using **just ONE laptop** with two browser windows.

---

## 🎯 Why One Laptop Works

- Modern browsers support multiple simultaneous connections
- You can open two separate browser sessions (regular + incognito)
- Both will connect to the same Twilio room on the backend
- You can simulate doctor and patient in one window each
- Audio/video is real (uses your actual microphone and camera)

---

## 📋 Prerequisites

### 1. Project Running Locally

Make sure your project is running:

```bash
# From project root
docker-compose up --build

# OR if running locally without Docker:
# Terminal 1: Backend
uvicorn app.main:app --reload

# Terminal 2: Frontend  
npm run dev
```

You should have:
- ✅ Frontend: http://localhost:5173
- ✅ Backend: http://localhost:8000
- ✅ API Docs: http://localhost:8000/docs

### 2. Twilio Account (Free Trial)

Get free Twilio credentials:

1. Go to: https://www.twilio.com/try-twilio
2. Sign up with any email (no credit card needed)
3. Go to **Console** → **Auth Tokens & API Keys**
4. Create an API Key:
   - Click **+ Create API Key**
   - Name it something like "telemedicine"
   - Copy the **SID** and **Secret**
5. Copy your **Account SID** from the top of the page

Add to `.env`:

```env
VIDEO_PROVIDER=twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
TWILIO_API_KEY=SKxxxxxxxxxxxxx
TWILIO_API_SECRET=xxxxxxxxxxxxxxxxx
```

**Restart backend after updating .env!**

---

## 🚀 Step-by-Step Video Testing

### Setup (Do Once)

1. **Create Test Accounts**

**Window 1 (Doctor):**
- Register as Doctor
  - Email: `doctor@test.com`
  - Password: `password123`
  - Role: Doctor
  - Specialty: Cardiology
  - City: Delhi
  - License: DOC123456

**Window 2 (Patient):**
- Register as Patient
  - Email: `patient@test.com`
  - Password: `password123`
  - Role: Patient

---

### Test Flow

#### Step 1: Doctor Creates Availability

**In Doctor Window:**

1. Login as doctor@test.com
2. Go to **"My Calendar"**
3. Click on a time slot (tomorrow at 10 AM)
4. Click **"Create Availability"**
5. Set:
   - Start: Tomorrow 10:00 AM
   - End: Tomorrow 10:30 AM
   - Recurrence: Once
6. Click **"Create"**

You should see the blue slot appear on the calendar.

---

#### Step 2: Patient Searches and Books

**In Patient Window:**

1. Login as patient@test.com
2. Go to **"Find a Doctor"**
3. Search for Cardiologist in Delhi
4. Click the doctor
5. You should see **the blue availability slot** ✨
6. Click the time slot → **"Book Appointment"**

✅ **Real-time update**: Doctor window should show a notification!

---

#### Step 3: Join Video Call

**In Patient Window:**

1. Go to **"My Appointments"**
2. Find the appointment just booked
3. Click **"Join Video Call"**
4. **Allow camera & microphone permissions**
5. You should see:
   - Your local video (your camera)
   - "Waiting for doctor..." message

**In Doctor Window:**

1. Go to **"My Appointments"**
2. Find the appointment
3. Click **"Join Video Call"**  
4. **Allow camera & microphone permissions**
5. You should see:
   - Your local video
   - **Patient's video appearing** ✨✨

---

### Test Controls

Once both users are in the video call, test these features:

| Control | Action | Expected Result |
|---------|--------|-----------------|
| 🎤 Microphone | Click to toggle | Your audio mutes/unmutes |
| 📹 Camera | Click to toggle | Your video on/off |
| 📊 Screen Share | Click to share screen | Your screen broadcast to other user |
| ❌ Leave Call | Click to end | Redirect to appointments list |

---

## 🔧 Troubleshooting Video Calls

### Problem: "Failed to get video token"

**Cause:** Twilio credentials not set or backend not restarted

**Solution:**
1. Check `.env` has all three Twilio values:
   - `TWILIO_ACCOUNT_SID`
   - `TWILIO_API_KEY`
   - `TWILIO_API_SECRET`
2. Restart backend server (Ctrl+C, then run again)
3. Try again

Check backend logs for error messages.

---

### Problem: Video connects but no video stream visible

**Cause:** Camera/microphone permission denied

**Solution:**
1. Check browser permission prompt (click Allow)
2. Go to browser Settings → Privacy & Security → Camera/Microphone
3. Make sure http://localhost:5173 is allowed
4. Close and reopen the video call

---

### Problem: Can see own video but not other person's

**Cause:** Connection delay or permission issue on other end

**Solution:**
1. Wait 5-10 seconds for connection to establish
2. Make sure BOTH users have allowed permissions
3. Check if both users properly joined the room:
   - You should see "2 participants" in the room
   - Not just yourself
4. Try refreshing the page and rejoining

---

### Problem: "WebSocket connection failed"

**Cause:** Backend not running or wrong URL

**Solution:**
1. Make sure backend is running: `http://localhost:8000/health` should return `{"status": "healthy"}`
2. Check `ALLOWED_ORIGINS` in .env includes `http://localhost:5173`
3. Restart backend

---

### Problem: Audio/Video not working at all

**Cause:** Browser/device issue

**Solution:**
1. Test camera & mic on your device:
   - Open https://webcamtests.com/
   - See if camera works
2. Check browser console (F12) for JavaScript errors
3. Try a different browser (Chrome, Firefox, etc.)

---

## 📊 What Each File Does (Video System)

### Frontend Video Files

**`frontend/src/pages/VideoCall.tsx`**
- Main video call UI component
- Handles joining/leaving room
- Manages local & remote video streams
- Controls (mute, camera, screen share)
- Connects to Twilio via token

**`frontend/src/api/video.ts`**
- API functions for getting video tokens
- Makes POST request to `/video/token` endpoint

**`frontend/src/hooks/useWebSocket.ts`**
- Real-time notification hook
- Listens for appointment updates
- Notifies when other user joins/leaves

### Backend Video Files

**`backend/src/app/api/video.py`**
- POST `/video/token` - Returns video token
- Validates appointment & user permissions
- Generates Twilio or Agora tokens
- `generate_twilio_token()` - Creates JWT for Twilio
- `generate_agora_token()` - Creates token for Agora

**`backend/src/app/core/config.py`**
- Reads `TWILIO_ACCOUNT_SID`, `TWILIO_API_KEY`, `TWILIO_API_SECRET`
- Reads `VIDEO_PROVIDER` setting

**`backend/src/app/models/__init__.py`**
- `Appointment` model has `video_room_id` field
- Stores room for the appointment

---

## 🎬 Video Call Flow Diagram

```
1. Patient clicks "Join Video Call"
   ↓
2. Frontend calls GET /video/token endpoint
   ↓
3. Backend validates appointment & permissions
   ↓
4. Backend generates Twilio JWT token
   ↓
5. Frontend receives token
   ↓
6. Frontend uses Twilio SDK to join room with token
   ↓
7. WebRTC connection established
   ↓
8. Local video captured & sent
   ↓
9. Remote video received & displayed
   ↓
10. Both users see each other on screen
```

---

## 🧪 Testing Checklist

Use this checklist to verify all video features work:

- [ ] Doctor creates availability slot
- [ ] Patient sees the slot in real-time
- [ ] Patient books appointment successfully
- [ ] Doctor gets notification of booking
- [ ] Patient can access "My Appointments"
- [ ] Doctor can access "My Appointments"
- [ ] Patient clicks "Join Video Call"
- [ ] Video token request succeeds
- [ ] Twilio room joins successfully
- [ ] Camera/microphone allowed
- [ ] Local video displays
- [ ] Doctor joins the same call
- [ ] Remote video displays (see other person)
- [ ] Microphone toggle works
- [ ] Camera toggle works
- [ ] Both users can leave call
- [ ] Appointment updated in database

---

## 🎓 What Interviewers Look For

When demoing this feature:

1. **Full Flow Works** - Register → Book → Video Call seamlessly
2. **Error Handling** - What happens if token fails? Is there an error message?
3. **Real-time Updates** - Availability updates immediately (WebSocket)
4. **Security** - Only appointment participants can join
5. **Code Quality** - Comments, structure, error handling
6. **UI/UX** - Is the interface intuitive? Proper loading states?

---

## 💡 Pro Tips for Demo

1. **Pre-record a demo video** - Backup in case tech fails
2. **Test on your internet** - Different from office wifi
3. **Have credentials ready** - Have Twilio open in another tab
4. **Test both scenarios**:
   - One laptop (as shown here)
   - Two separate devices if available
5. **Check browser permissions** - Often the culprit!
6. **Have .env ready** - Show it if explaining setup

---

## ✅ You're Ready!

If all the checklist items pass, your video call system is working perfectly!

Next steps:
1. Commit code to GitHub
2. Add GitHub link to resume
3. During interviews, walk through the flow and explain:
   - Token generation for security
   - Real-time WebSocket updates
   - Twilio integration

Good luck! 🚀
