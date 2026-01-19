# User Flow Guide - Telemedicine Platform

## 🏥 Complete User Journey

### For Patients 🧑‍⚕️

#### 1. **Registration & Login**
```
1. Visit http://localhost:5173
2. Click "Register"
3. Enter email, password, phone (optional)
4. Select role: "Patient"
5. Submit registration
6. Login with credentials
```

#### 2. **Find a Doctor**
```
Dashboard → "Find a Doctor" button
   ↓
Search Page (http://localhost:5173/search-doctors)
   ↓
Filter by:
   - Specialty (General Practice, Cardiology, etc.)
   - City (New York, Los Angeles, etc.)
   ↓
Click "Search" to see results
   ↓
Browse doctor cards showing:
   - Doctor info
   - Specialty & location
   - Consultation fee
   - "Video Available" badge
```

#### 3. **Book Appointment**
```
Doctor Card → Click "Book Appointment"
   ↓
Booking Modal Opens:
   - Doctor details displayed
   - Available time slots shown (next 14 days)
   - Select a time slot
   - Add notes (optional)
   ↓
Click "Confirm Booking"
   ↓
Success! Redirected to Appointments page
```

#### 4. **Manage Appointments**
```
Navigation → "Appointments"
   ↓
View all appointments with filters:
   - All appointments
   - Upcoming (future + not cancelled)
   - Past (completed/cancelled)
   ↓
For each appointment:
   - See status badge (Booked/Confirmed/etc.)
   - Confirm appointment (if not confirmed)
   - Join video call (15 min before start)
   - Cancel with reason
```

#### 5. **Join Video Consultation**
```
Appointments → Click "📹 Join Video"
   ↓
Restrictions:
   - Can join 15 minutes before start
   - Up to 1 hour after start
   - Otherwise shows alert
   ↓
Video Call Page:
   - Your video (bottom-right PIP)
   - Doctor's video (full screen)
   - Controls: Mute/Unmute, Video On/Off, End Call
   ↓
Click "Leave Call" when done
```

---

### For Doctors 👨‍⚕️

#### 1. **Registration & Login**
```
1. Visit http://localhost:5173
2. Click "Register"
3. Enter email, password
4. Select role: "Doctor"
5. Complete doctor profile:
   - Specialty
   - City
   - License number
   - Clinic name (optional)
   - Bio (optional)
   - Consultation fee
6. Login
```

#### 2. **Set Up Availability**
```
Dashboard → "Manage Schedule" button
   ↓
Calendar Page (http://localhost:5173/calendar)
   ↓
Create availability:
   1. Click on any time slot on calendar
   2. Modal shows selected time range
   3. Choose:
      - "Once" - Create single slot
      - "Weekly (12 weeks)" - Create recurring slots
   ↓
Slots appear on calendar in BLUE
```

#### 3. **Manage Calendar**
```
Calendar View Options:
   - Month view (overview)
   - Week view (detailed)
   - Day view (hourly)
   ↓
Click "Today" to jump to current date
   ↓
Color coding:
   - 🟦 Blue = Available slots
   - 🟩 Green = Booked appointments
   - 🟥 Red = Blocked slots
   ↓
Click on availability slot:
   - Prompt to block/unblock
   - Confirm to toggle status
```

#### 4. **View Appointments** 
```
Navigation → "Appointments"
   ↓
See all patient appointments:
   - Real-time updates (green dot if connected)
   - Filter: All/Upcoming/Past
   - Patient info (ID shown)
   - Date & time
   - Status
   - Patient notes
   ↓
Actions:
   - Join video call (near appointment time)
   - Cancel appointment (with reason)
```

#### 5. **Conduct Video Consultation**
```
Same as patient flow:
   - Join 15 min before to 1 hour after
   - See patient video
   - Use controls for audio/video
   - End call when complete
```

---

## 🔄 Real-Time Features

### WebSocket Live Updates

**For Patients:**
- 🔔 Get notified when doctor confirms appointment
- ⚡ See appointment updates immediately
- 📍 Real-time availability changes

**For Doctors:**
- 🔔 Get notified of new bookings instantly
- ⚡ See appointment updates in real-time
- 📍 Availability changes reflected immediately

**Connection Status:**
- Green dot with "Live Updates" = Connected
- Updates happen automatically without refresh

---

## 🎨 UI Components Explained

### Doctor Search Page
```
+------------------------+
| Find a Doctor          |
+------------------------+
| [Specialty ▼] [City ▼] [Search] |
+------------------------+
| ┌──────┐ ┌──────┐     |
| │Doctor│ │Doctor│     |
| │Card 1│ │Card 2│     |
| │      │ │      │     |
| │[Book]│ │[Book]│     |
| └──────┘ └──────┘     |
+------------------------+
```

### Calendar Page (Doctors)
```
+----------------------------------+
| My Calendar        [Today]       |
+----------------------------------+
| Legend: 🟦Available 🟩Appointments 🟥Blocked |
+----------------------------------+
| Mon | Tue | Wed | Thu | Fri     |
|-----|-----|-----|-----|------   |
| 9am | 9am | 9am | 9am | 9am     |
| 🟦  | 🟩  |     | 🟦  | 🟥      |
| 10am| 10am| 10am| 10am| 10am    |
+----------------------------------+
Click slot → Create/Manage
```

### Appointments Page
```
+----------------------------------+
| My Appointments    [📍Live]     |
|                    [Book New +]  |
+----------------------------------+
| [All] [Upcoming] [Past]         |
+----------------------------------+
| ┌─────────────────────────────┐ |
| │ Dr. Name       [CONFIRMED]  │ |
| │ 📅 Jan 15, 2026             │ |
| │ 🕐 2:00 PM - 2:30 PM        │ |
| │ [📹 Join Video] [Cancel]    │ |
| └─────────────────────────────┘ |
+----------------------------------+
```

### Video Call Page
```
+----------------------------------+
| Video Consultation    [Leave]   |
+----------------------------------+
|                                  |
|    Remote Video (Full Screen)   |
|                                  |
|              ┌──────────┐        |
|              │ Your     │        |
|              │ Video    │        |
|              └──────────┘        |
+----------------------------------+
| [🎤 Mute] [📹 Video] [📞 End]  |
+----------------------------------+
```

---

## 🔑 Key Actions Quick Reference

| Action | Patient | Doctor | URL |
|--------|---------|--------|-----|
| Search Doctors | ✅ | ❌ | `/search-doctors` |
| Book Appointment | ✅ | ❌ | Modal from search |
| Manage Calendar | ❌ | ✅ | `/calendar` |
| View Appointments | ✅ | ✅ | `/appointments` |
| Join Video Call | ✅ | ✅ | `/video/:id` |
| Confirm Appointment | ✅ | ❌ | Appointments page |
| Cancel Appointment | ✅ | ✅ | Appointments page |
| Block/Unblock Slots | ❌ | ✅ | Calendar page |

---

## 💡 Tips for Testing

1. **Use Two Browsers**:
   - Chrome (normal) → Patient account
   - Chrome (incognito) → Doctor account
   - Test booking flow end-to-end

2. **Test Real-Time Updates**:
   - Open appointments page in both browsers
   - Book appointment as patient
   - Watch doctor's page update automatically

3. **Test Video Calls**:
   - Need camera/microphone permissions
   - Use localhost (some features need HTTPS in production)
   - Join from both patient and doctor accounts

4. **Test Calendar**:
   - Create recurring slots
   - Try different views (month/week/day)
   - Block/unblock slots
   - Book appointments and see them appear

---

## 🚨 Common Issues

### "No available slots"
→ Doctor needs to create availability first

### "Failed to load appointments"
→ Check backend is running, check browser console

### WebSocket not connecting
→ Verify backend WebSocket endpoints are accessible

### Video call fails
→ Check video provider credentials in backend .env

### Calendar not showing events
→ Make sure doctor ID is correctly linked to user

---

## 📱 Mobile Responsiveness

The UI is responsive and works on:
- 💻 Desktop (best experience)
- 📱 Tablet (good)
- 📱 Mobile (basic support)

Tailwind classes used:
- `md:grid-cols-2` - Responsive grids
- `flex-col md:flex-row` - Responsive layouts
- Mobile-first design approach

---

You're ready to use the full telemedicine platform! 🎉
