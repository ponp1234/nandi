# 🏗️ Technical Architecture - SafeGuard ML Dashboard

## Overview

SafeGuard ML is a **full-stack web application** that simulates an automated Model Risk Management (MRM) validation system. It combines a modern FastAPI backend with a responsive HTML/CSS/JavaScript frontend.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    USER'S WEB BROWSER                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Login Page (login.html)                                 │   │
│  │  └─ Username/Password Input                              │   │
│  │  └─ Form Submission to /api/login                        │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          ↓↑ HTTP                                 │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Dashboard (dashboard.html + dashboard.js)               │   │
│  │  ├─ Sidebar with Parameter Sliders                       │   │
│  │  ├─ Status Banner (PASSED/FAILED)                        │   │
│  │  ├─ Metric Cards Display                                 │   │
│  │  └─ Console/Terminal Output                              │   │
│  └──────────────────────────────────────────────────────────┘   │
│                          ↓↑ JSON/HTTP                            │
└─────────────────────────────────────────────────────────────────┘
                          ↓↑ PORT 8000
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI SERVER                               │
│  (main.py)                                                      │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Authentication Layer                                    │   │
│  │  ├─ POST /api/login      → Validate credentials         │   │
│  │  ├─ GET  /api/user       → Verify session               │   │
│  │  └─ POST /api/logout     → Clear session                │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Validation Engine                                       │   │
│  │  ├─ POST /api/validate-metrics   → Check thresholds     │   │
│  │  ├─ POST /api/trigger-pipeline   → Run simulation       │   │
│  │  └─ GET  /api/pipeline-logs      → Stream logs          │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Static File Server                                      │   │
│  │  └─ Serves HTML, CSS, JavaScript files                  │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Framework**: FastAPI (Python web framework)
- **Server**: Uvicorn (ASGI application server)
- **Language**: Python 3.8+
- **Libraries**:
  - Pydantic: Data validation
  - Python-multipart: Form handling
  - Starlette: ASGI toolkit (included with FastAPI)

### Frontend
- **Markup**: HTML5
- **Styling**: CSS3 (CSS Variables, Grid, Flexbox, Gradients)
- **Interactivity**: Vanilla JavaScript (ES6+)
- **DOM Manipulation**: Native DOM API (no jQuery)
- **API Communication**: Fetch API

### Deployment
- **Development Server**: Uvicorn
- **Port**: 8000 (customizable)
- **Platform**: Windows/macOS/Linux

## File Structure & Purpose

```
nandi/
│
├── main.py
│   ├─ FastAPI application setup
│   ├─ Authentication endpoints (/api/login, /api/logout, /api/user)
│   ├─ Validation logic (PipelineMetrics class)
│   ├─ API endpoints (/api/validate-metrics, /api/trigger-pipeline)
│   └─ Static file serving
│
├── templates/
│   ├─ login.html
│   │  ├─ Login form with demo credentials
│   │  ├─ Animated gradient background
│   │  ├─ Professional styling
│   │  └─ Form submission handler
│   │
│   └─ dashboard.html
│      ├─ Three-pane layout structure
│      ├─ Sidebar with slider controls
│      ├─ Main content area with status banner
│      ├─ Metric cards grid
│      ├─ Console/terminal section
│      ├─ Comprehensive CSS styling
│      └─ User menu dropdown
│
├── static/
│   └─ dashboard.js
│      ├─ State management (metric values)
│      ├─ Event listeners (slider input)
│      ├─ Real-time metric updates
│      ├─ Status banner logic
│      ├─ Pipeline trigger function
│      ├─ Console log streaming
│      ├─ User session management
│      ├─ Keyboard shortcuts
│      └─ Logout handler
│
├── requirements.txt
│   └─ Python package dependencies with versions
│
├── README.md
│   └─ Complete documentation
│
├── QUICKSTART.md
│   └─ Quick start guide for users
│
└── ARCHITECTURE.md (this file)
    └─ Technical documentation
```

## Data Flow: Login

```
1. User enters credentials on login.html
2. JavaScript sends POST to /api/login
3. FastAPI authenticates against USERS dict
4. If valid:
   - Generates session UUID token
   - Stores session in memory (sessions dict)
   - Returns token in JSON
   - JavaScript saves token in HTTP-only cookie
5. Page redirects to /
6. Browser loads dashboard.html with session cookie
```

## Data Flow: Metric Validation

```
1. User adjusts slider on dashboard.html
2. JavaScript event listener fires
3. State object updated with new value
4. updateMetricsDisplay() function:
   - Updates UI values
   - Calculates if metrics breach thresholds
   - Updates card styling (green/red)
   - Updates status banner color
5. No API call yet (all client-side)
```

## Data Flow: Pipeline Execution

```
1. User clicks "Trigger Run" button
2. JavaScript:
   - Disables button (prevents double-click)
   - Clears console output
   - Sends POST /api/trigger-pipeline with current metrics
3. FastAPI backend:
   - Creates PipelineMetrics object
   - Validates against THRESHOLDS
   - Generates realistic log lines
   - Calls validate() method
   - Returns JSON with logs and results
4. JavaScript:
   - Streams logs to console with delays (300ms each)
   - Color-codes logs based on content
   - Auto-scrolls to bottom
   - Re-enables button when complete
5. Status banner updates with final result
```

## Validation Logic

```python
THRESHOLDS = {
    "drift_psi": 0.25,          # Data Drift must be < 0.25
    "missing_percent": 2.0,     # Missing Values must be < 2.0%
    "f1_score": 0.80,           # F1-Score must be > 0.80
    "disparity_ratio": 1.20     # Disparity must be < 1.20
}

Validation Rules:
├─ If drift_psi >= 0.25    → BREACHED
├─ If missing_percent >= 2.0 → BREACHED
├─ If f1_score < 0.80       → BREACHED
└─ If disparity_ratio >= 1.20 → BREACHED

Result:
├─ All metrics OK  → PASSED (green status)
└─ Any breach      → FAILED (red status)
```

## Authentication System

### Session Management
```
User Logs In
    ↓
POST /api/login (username, password)
    ↓
Validate against USERS dict (in-memory)
    ↓
Generate UUID token
    ↓
Store in sessions dict: {token: {username, created_at, expires_at}}
    ↓
Return token to client
    ↓
Client stores in document.cookie (session_token)
    ↓
All subsequent API calls include token in cookie
    ↓
verify_session dependency checks token validity
```

### Demo Credentials
```
users = {
    "admin": "password123",
    "user": "user123"
}
```

## CSS Architecture

### Color System
```
Dark Mode Palette:
├─ Canvas Background:  #0E1117 (Pure dark charcoal)
├─ Card Background:    #11151C (Subtle darker shade)
├─ Console Terminal:   #0A0E13 (Darkest for contrast)
├─ Text Primary:       #E0E6ED (Light gray text)
├─ Text Secondary:     #A8B3C1 (Dimmed text)
├─ Success/Green:      #4CAF50 (Forest green, vibrant)
├─ Failure/Red:        #F44336 (Crimson, commanding)
├─ Warning/Orange:     #FF9800 (Amber for caution)
└─ Borders:            #1e2a3a (Subtle gray)

Gradients:
├─ Success: linear-gradient(135deg, #146C2E 0%, #1B5E20 100%)
├─ Failure: linear-gradient(135deg, #B3261E 0%, #7F180D 100%)
└─ Button: linear-gradient(135deg, #4CAF50 0%, #388E3C 100%)
```

### Layout System
```
Desktop Layout (100vw x 100vh):
├─ Sidebar (25% width)
│  ├─ Fixed height scrollable
│  ├─ Parameter controls
│  └─ Trigger button at bottom
│
└─ Main Content (75% width)
   ├─ Header bar
   ├─ Status banner (fixed height)
   ├─ Metrics grid (4 columns)
   └─ Console section (remaining flex)

Mobile Layout (responsive < 768px):
├─ Sidebar becomes top panel (max 30vh)
├─ Main content stacks below
└─ Metrics grid becomes 1 column
```

### Interactive Elements
```
Sliders:
├─ Custom styled with gradient background
├─ Draggable thumb with shadow
├─ Hover effect enlargement
└─ Real-time value binding

Cards:
├─ Hover state: border color change, shadow
├─ Breach state: red border, red background tint
├─ Smooth transitions (0.3s ease)

Status Banner:
├─ Color-coded (green/red)
├─ Pulsing animation on FAILED state
├─ Icon floating animation
└─ Dynamic text content

Console:
├─ Dark monospaced font
├─ Color-coded logs (green/red/blue)
├─ Custom scrollbar styling
└─ Auto-scroll on new logs
```

## JavaScript State Management

```javascript
state = {
    driftPsi: 0.12,           // Current Data Drift value
    missingPercent: 0.5,      // Current Missing % value
    f1Score: 0.88,            // Current F1-Score value
    disparityRatio: 1.08,     // Current Disparity value
    isRunning: false,         // Pipeline execution flag
    currentUser: null         // Authenticated user object
}
```

## API Endpoints

### Authentication
```
POST /api/login
├─ Request: {username: string, password: string}
├─ Response: {success: bool, token: string, username: string}
└─ Errors: 401 Invalid credentials

GET /api/user (requires session)
├─ Response: {username: string, created_at: string, expires_at: string}
└─ Errors: 401 Unauthorized

POST /api/logout (requires session)
├─ Response: {success: bool}
└─ Clears session from server
```

### Validation
```
POST /api/validate-metrics (requires session)
├─ Request: {
│   drift_psi: float,
│   missing_percent: float,
│   f1_score: float,
│   disparity_ratio: float
│  }
├─ Response: {
│   passed: bool,
│   issues: [string],
│   breached_metrics: [string],
│   metrics: {...},
│   thresholds: {...}
│  }
└─ Validates against thresholds

POST /api/trigger-pipeline (requires session)
├─ Request: {same as validate-metrics}
├─ Response: {
│   passed: bool,
│   logs: [string],
│   issues: [string],
│   breached_metrics: [string]
│  }
└─ Returns realistic pipeline logs
```

## Event Flow Diagram

```
User Interaction → JavaScript Event → State Update → DOM Update → Visual Change

Example: Adjusting Data Drift Slider
1. User drags slider
2. 'input' event fires
3. state.driftPsi = new value
4. updateMetricsDisplay() called
5. DOM elements updated:
   - Value label
   - Metric card value
   - Card color (green/red)
   - Status banner color
6. User sees instant visual feedback
```

## Performance Considerations

1. **Client-Side Validation**: Thresholds checked instantly without server calls
2. **Efficient Updates**: Only modified DOM elements are updated
3. **Smooth Animations**: CSS transitions (0.3s) for professional feel
4. **Minimal Dependencies**: Vanilla JS, no jQuery overhead
5. **Responsive**: Flexbox for efficient layout calculation
6. **Console Streaming**: 300ms delays between logs for readability

## Security Notes (Demo Only)

⚠️ **This implementation is for demonstration/hackathon purposes only**

Current security measures:
- ✓ Session tokens stored server-side
- ✓ Session validation on protected endpoints
- ✓ Passwords stored in-memory (not hashed)

For production, add:
- [ ] HTTPS/TLS encryption
- [ ] Password hashing (bcrypt, Argon2)
- [ ] JWT tokens with expiration
- [ ] CSRF protection
- [ ] SQL injection prevention (not applicable here)
- [ ] Rate limiting
- [ ] Environment variables for secrets
- [ ] Proper error handling without info leakage

## Extensibility

### Adding a New Metric
1. Add slider in sidebar (dashboard.html)
2. Add state variable (dashboard.js)
3. Add event listener
4. Add threshold constant (main.py)
5. Add validation logic in PipelineMetrics.validate()
6. Add metric card in grid

### Changing Validation Logic
Edit `main.py` → `PipelineMetrics.validate()` method

### Customizing Colors
Edit CSS variables in `dashboard.html` → `:root` section

### Adding Real Backend Integration
Replace mock validation with actual model inference calls

## Deployment Considerations

### Development
```bash
python main.py  # Uses Uvicorn auto-reload
```

### Production
```bash
# Use production server
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app

# With environment variables
export DATABASE_URL=...
export SECRET_KEY=...
gunicorn -w 4 main:app
```

### Docker
```dockerfile
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0"]
```

---

**This architecture enables rapid development, easy testing, and smooth user experience while maintaining clean separation of concerns between frontend and backend.**
