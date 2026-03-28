# Frontend - Passwordless Multi-Factor Authentication UI

A modern, responsive web interface for the multi-factor passwordless authentication system.

## 🎨 Features

### Signup Flow (4 Steps)
1. **Account Creation** - Register with full name, email, and username
2. **Pendrive Setup** - Register your USB security key
3. **Bluetooth Device** - Register a Bluetooth hardware token
4. **Facial Recognition** - Capture biometric data

### Login Flow (3 Steps)
1. **Credentials** - Enter email and password
2. **Device Verification** - Bluetooth device OR Mobile OTP
3. **Facial Verification** - Complete facial recognition

## 🏗️ Architecture

### Technology Stack
- **HTML5** - Semantic markup
- **CSS3** - Modern styling with animations
- **Vanilla JavaScript** - No framework dependencies
- **Tailwind CSS** - Utility-first CSS framework (via CDN)
- **Responsive Design** - Mobile-first approach

### Design Highlights
- **Glass Morphism** - Modern frosted glass effect
- **Smooth Animations** - Fade-in and slide-in effects
- **Step Indicators** - Visual progress through auth flows
- **Error Handling** - User-friendly alert notifications
- **Mobile Optimized** - Touch-friendly interface

## 📁 File Structure

```
frontend/
├── index.html          # Main HTML with embedded CSS/layout
└── app.js             # Application logic and API integration
```

## 🚀 Quick Start

### Prerequisites
- Running FastAPI backend on `http://localhost:8000`
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Access the Frontend
Open your browser and navigate to:
```
http://localhost:8000
```

## 🎯 Usage Guide

### For New Users (Signup)

1. **Start** - Click "Create Account" button
2. **Account Info** - Fill in your details:
   - Full Name (e.g., "John Doe")
   - Email (e.g., "john@example.com")
   - Username (e.g., "johndoe")
3. **Pendrive** - Register your USB key:
   - Optionally name your device
   - System will generate encryption key
4. **Bluetooth** - Register hardware token:
   - Provide device name
   - Enter MAC address (format: AA:BB:CC:DD:EE:FF)
5. **Face** - Complete facial setup:
   - Click "Start Camera & Capture Face"
   - Allow camera access
   - Position your face clearly
   - Submit when ready

### For Existing Users (Login)

1. **Start** - Click "Sign In" button
2. **Credentials** - Enter your email and password
3. **Device** - Choose verification method:
   - **Bluetooth Device** - Use registered token
   - **Mobile OTP** - Use registered phone
4. **Face** - Complete facial verification:
   - Start camera and position face
   - System verifies match
   - Sign in successful!

## 🔌 API Integration

The frontend communicates with the backend API:

**Base URL:** `http://localhost:8000/api/v1/auth`

### Signup Endpoints
- `POST /signup/step1` - Create user account
- `POST /signup/step2-pendrive` - Register pendrive key
- `POST /signup/step3-bluetooth` - Register Bluetooth device
- `POST /signup/step4-facial` - Capture facial features

### Login Endpoints
- `POST /login/step1-pendrive` - Verify credentials
- `POST /login/step2-bluetooth` - Verify Bluetooth device
- `POST /login/step2-mobile-otp` - Verify mobile OTP
- `POST /login/step3-facial` - Verify facial features

## 🎨 Customization

### Colors
Edit the CSS variables in `index.html`:
```css
:root {
    --primary: #3b82f6;           /* Blue */
    --primary-dark: #1e40af;      /* Dark Blue */
    --success: #10b981;           /* Green */
    --danger: #ef4444;            /* Red */
    --warning: #f59e0b;           /* Amber */
}
```

### Styling
- **Modern Glass Effect** - Backdrop blur and transparency
- **Responsive Grid** - Adapts to all screen sizes
- **Dark Mode Compatible** - Adjust colors as needed
- **Accessibility** - High contrast and readable fonts

## 🔒 Security Features

- **Client-side Validation** - Input validation before API calls
- **HTTPS Ready** - Works with both HTTP and HTTPS
- **CORS Protected** - API endpoint validation
- **Session Management** - Token-based authentication
- **Camera Permissions** - Browser native permissions for biometrics

## 📱 Browser Support

| Browser | Version | Support |
|---------|---------|---------|
| Chrome  | Latest  | ✅ Full |
| Firefox | Latest  | ✅ Full |
| Safari  | Latest  | ✅ Full |
| Edge    | Latest  | ✅ Full |
| Mobile  | Modern  | ✅ Full |

## 🐛 Debugging

### Enable Console Logs
Open browser DevTools (F12) and check the Console tab for API responses.

### API Endpoints
- View API info: `http://localhost:8000/api-info`
- Health check: `http://localhost:8000/health`
- API docs: `http://localhost:8000/docs`

### Common Issues

**Issue:** "Frontend not available"
- **Solution:** Ensure `frontend/` directory exists with `index.html` and `app.js`

**Issue:** API requests failing
- **Solution:** Check backend is running on port 8000
- Verify CORS is enabled in FastAPI

**Issue:** Camera not working
- **Solution:** Check browser has camera permission
- Ensure HTTPS (or localhost for HTTP)

## 📊 Component Breakdown

### State Management (`app` object)
- `currentView` - Current screen (auth-choice, signup, login)
- `authMode` - Mode type (signup or login)
- `signupStep` / `loginStep` - Current step number
- `signupData` / `loginData` - Collected user data

### Render Functions
- `renderAuthChoice()` - Initial screen
- `renderSignup()` - Signup form for current step
- `renderLogin()` - Login form for current step

### API Functions
- `handleSignupStep1-4()` - Handle signup progression
- `handleLoginStep1-3()` - Handle login progression
- `startFacialCapture()` - Initialize camera for signup
- `startLoginFacialCapture()` - Initialize camera for login

## 🎓 Learning Resources

### Frontend Technologies
- [Tailwind CSS](https://tailwindcss.com/docs)
- [MDN Web Docs](https://developer.mozilla.org/)
- [Fetch API](https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API)
- [WebRTC](https://webrtc.org/)

### Form Handling
- **Email Validation** - Built-in HTML5
- **MAC Address Pattern** - Regex validation
- **File Upload** - Multipart form data

## 📝 Future Enhancements

- [ ] Dark mode toggle
- [ ] Multi-language support
- [ ] Progressive Web App (PWA)
- [ ] Offline capability
- [ ] React/Vue framework version
- [ ] WebSocket real-time updates
- [ ] Device list management
- [ ] Session history

## 📄 License

This frontend is part of the Passwordless Authentication System. See main README for license details.

## 🤝 Contributing

Suggestions for improvements:
1. Fork the project
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

**Developed for:** Multi-Factor Passwordless Authentication System  
**Created:** 2026  
**Status:** Active Development
