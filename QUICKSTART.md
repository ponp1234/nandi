# ⚡ Quick Start Guide - SafeGuard ML Dashboard

## 🎯 What You Just Built

A **professional banking Model Risk Management (MRM) dashboard** with:
- ✅ Enterprise-grade dark theme UI
- ✅ Real-time parameter simulation with sliders
- ✅ Live metric validation and status tracking
- ✅ Realistic MLOps pipeline simulation console
- ✅ User authentication system
- ✅ Fully responsive design

## 🚀 Getting Started (3 Steps)

### Step 1: Navigate to Project
```bash
cd c:\Users\ponpr\nandi
```

### Step 2: Install Dependencies (First Time Only)
```bash
pip install -r requirements.txt
```

### Step 3: Start the Server
```bash
python main.py
```

**Output should show:**
```
INFO:     Started server process [XXXXX]
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

## 🌐 Access the Dashboard

Open your browser and go to:
```
http://localhost:8000
```

## 🔐 Login Credentials

Choose one:

| Username | Password |
|----------|----------|
| **admin** | **password123** |
| user | user123 |

## 📊 Dashboard Layout

```
┌─────────────────────────────────────────────────────────────────────┐
│                                                                       │
│  [Sidebar with Sliders]     [Status Banner: PASSED/FAILED]          │
│  ⚙️ Parameters              [4 Metric Cards showing validation]      │
│                             [Console showing pipeline logs]         │
│  📊 Data Drift             
│  🔢 Missing Values          
│  🎯 F1-Score               
│  ⚖️ Disparity              
│                             
│  🚀 Trigger Run             
│                             
└─────────────────────────────────────────────────────────────────────┘
```

## 🎮 How to Use

### 1. Adjust Parameters (Left Sidebar)
Drag the sliders to simulate different metrics:
- **Data Drift (PSI)**: 0.00 - 0.50 (Default: 0.12)
- **Missing Values**: 0.0% - 5.0% (Default: 0.5%)
- **F1-Score**: 0.50 - 1.00 (Default: 0.88)
- **Segment Disparity**: 1.00 - 2.00 (Default: 1.08)

### 2. Watch Real-Time Updates
- **Metric Cards** show if each metric is ✓ OK or ✗ FAIL
- **Status Banner** changes color:
  - 🟢 **GREEN (PASSED)** - All metrics within thresholds
  - 🔴 **RED (FAILED)** - One or more metrics breached

### 3. Trigger Pipeline Simulation
Click **🚀 Trigger Run** to:
- Execute pipeline checks
- See real-time console logs
- Watch validation results

## 🎯 Demo Scenarios for Presentations

### Scenario 1: The Golden Path ✅
1. Keep all sliders at **default values**
2. Click **Trigger Run**
3. **Result**: Green PASSED status, exit code 0
4. **Message**: "Promoting artifact to Model Registry"

### Scenario 2: Data Drift Crisis 🚨
1. Drag **Data Drift** slider to **0.35** (above 0.25 threshold)
2. Watch banner turn RED immediately
3. Click **Trigger Run**
4. **Result**: Fails with "Gate Breach: Data Drift"

### Scenario 3: Fairness Issue ⚖️
1. Drag **Segment Disparity** to **1.45** (above 1.20)
2. Status turns RED
3. Trigger pipeline
4. **Result**: Fails with "Segment Disparity" breach message

### Scenario 4: Multiple Breaches 💥
1. Set **F1-Score** to **0.75** (below 0.80)
2. Set **Missing Values** to **2.5%** (above 2.0%)
3. Click **Trigger Run**
4. **Result**: Lists all breached metrics

## 🎨 Features Showcase

### Smart Status System
- ✓ Colors change based on metric validation
- ✓ Banner pulses when FAILED
- ✓ Clear breach messages

### Professional Console
- ✓ Real-time log streaming
- ✓ Color-coded messages:
  - 🟢 Green: PASSED checks
  - 🔴 Red: BREACHED checks
  - 🔵 Blue: Information/initialization
- ✓ Realistic timestamps

### Responsive Design
- ✓ Works on desktop
- ✓ Adapts to tablet
- ✓ Professional dark theme

## ⌨️ Keyboard Shortcuts
- **Ctrl+R** (or **Cmd+R**) - Trigger pipeline
- **Ctrl+L** (or **Cmd+L**) - Logout

## 📁 Project Files

```
c:\Users\ponpr\nandi\
├── main.py                    # FastAPI backend (login, validation, logs)
├── requirements.txt           # Python dependencies
├── README.md                  # Full documentation
├── QUICKSTART.md             # This file
├── templates/
│   ├── login.html            # Login page with demo credentials
│   └── dashboard.html        # Main dashboard interface
└── static/
    └── dashboard.js          # Interactive dashboard logic
```

## 🔄 How It Works

1. **Frontend** (HTML + JavaScript)
   - Captures slider movements
   - Updates metrics display in real-time
   - Sends API requests when triggered

2. **Backend** (FastAPI)
   - Validates metrics against thresholds
   - Generates pipeline logs
   - Returns results to frontend

3. **Validation Logic**
   - Data Drift: Must be < 0.25
   - Missing Values: Must be < 2.0%
   - F1-Score: Must be > 0.80
   - Segment Disparity: Must be < 1.20

## 🛠️ Customization Ideas

Want to extend it?

### Change Default Values
Edit `templates/dashboard.html` (search for `value="0.12"`)

### Adjust Thresholds
Edit `main.py` (search for `THRESHOLDS` constant)

### Modify Colors
Edit `templates/dashboard.html` CSS section:
- Success: `#4CAF50`
- Failure: `#F44336`
- Background: `#0E1117`

### Add More Metrics
1. Add slider in sidebar
2. Add metric card in grid
3. Add validation logic in backend
4. Add threshold constant

## 🐛 Troubleshooting

### "Port 8000 in use"
```bash
python main.py  # Or change port manually in main.py
```

### "Module not found" error
```bash
pip install --upgrade -r requirements.txt
```

### Refresh doesn't show changes
```
Press Ctrl+Shift+R (hard refresh)
```

### Lost session/logged out
```
Login again with admin/password123
```

## 💡 Pro Tips

1. **For Demos**: Start with Scenario 1 (golden path) then show failures
2. **Impress Judges**: Explain the thresholds and compliance context
3. **Speed**: Use keyboard shortcut Ctrl+R to trigger quickly
4. **Smooth**: Adjust sliders slowly to show real-time updates

## 📞 Support

If you encounter any issues:
1. Check that Python 3.8+ is installed
2. Verify pip dependencies with `pip list`
3. Ensure port 8000 is not in use
4. Check console output for error messages

---

**🎉 You're ready to demo! Good luck with your hackathon presentation!**

Press Ctrl+C in terminal to stop the server when done.
