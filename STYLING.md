# 🎨 Styling & Customization Guide

## Quick Style Changes

### 1. Change Primary Success Color (Green)

**Current**: `#4CAF50` (Forest Green)

Find and replace in `templates/dashboard.html`:

```css
/* Search for: */
color: #4CAF50;
background: linear-gradient(135deg, #4CAF50 0%, #388E3C 100%);

/* Replace #4CAF50 with your color */
color: #00BCD4;  /* Cyan */
background: linear-gradient(135deg, #00BCD4 0%, #0097A7 100%);
```

### 2. Change Failure Color (Red)

**Current**: `#F44336` (Crimson Red)

```css
/* Search for: */
color: #F44336;
background: linear-gradient(135deg, #B3261E 0%, #7F180D 100%);

/* Replace with: */
color: #FF6B6B;  /* Bright red */
background: linear-gradient(135deg, #FF6B6B 0%, #EE5A52 100%);
```

### 3. Change Background Color

**Current**: `#0E1117` (Dark Charcoal)

```css
/* In body and various background definitions */
background: #0E1117;  /* Current */
background: #1a1a2e;  /* Alternative dark blue */
```

### 4. Change Card/Panel Background

**Current**: `#11151C` (Jet Black)

```css
background: #11151C;  /* Current */
background: #16213e;  /* Alternative */
```

## Color Palette Reference

### Professional Dark Palettes

#### Palette 1: Current (Banking Theme)
```
Canvas:    #0E1117
Cards:     #11151C
Console:   #0A0E13
Success:   #4CAF50
Failure:   #F44336
Warning:   #FF9800
Text:      #E0E6ED
Muted:     #A8B3C1
```

#### Palette 2: Modern Blue
```
Canvas:    #0F172A
Cards:     #1E293B
Console:   #0F1419
Success:   #10B981
Failure:   #EF4444
Warning:   #F59E0B
Text:      #F1F5F9
Muted:     #94A3B8
```

#### Palette 3: High Contrast
```
Canvas:    #000000
Cards:     #1A1A1A
Console:   #0D0D0D
Success:   #00FF00
Failure:   #FF0000
Warning:   #FFD700
Text:      #FFFFFF
Muted:     #CCCCCC
```

#### Palette 4: Purple Theme
```
Canvas:    #1A0033
Cards:     #330066
Console:   #0D001A
Success:   #00D084
Failure:   #FF1493
Warning:   #FFB300
Text:      #E8DAFF
Muted:     #B8A0D1
```

## Detailed Customization

### Font Changes

#### Serif Fonts (Professional)
```css
/* Search for: */
font-family: 'Inter', 'Google Sans', ...

/* Replace with: */
font-family: 'Georgia', 'Times New Roman', serif;
```

#### Monospace Fonts (Console)
```css
/* For console/terminal output */
font-family: 'Courier New', monospace;  /* Current */
font-family: 'Fira Code', monospace;    /* Modern alternative */
font-family: 'Consolas', monospace;     /* Windows clean */
```

### Size Adjustments

#### Make Everything Larger
```css
/* Increase base font size from 14px to 16px */
html { font-size: 16px; }

/* Increase padding */
.sidebar { padding: 32px; }  /* Was 24px */
.metric-card { padding: 20px; }  /* Was 16px */
```

#### Make Everything Smaller
```css
/* Decrease to fit more info */
html { font-size: 12px; }

/* Compact sidebar */
.sidebar { padding: 16px; }
```

### Spacing Adjustments

```css
/* Increase gaps between cards */
.metrics-grid { gap: 24px; }  /* Was 16px */

/* Decrease gaps */
.metrics-grid { gap: 8px; }

/* Sidebar parameter spacing */
.parameter-section { margin-bottom: 40px; }  /* Was 32px */
```

### Border Radius Changes

```css
/* More rounded (modern/playful) */
border-radius: 16px;  /* Was 8px */

/* Sharp/corporate */
border-radius: 2px;   /* Was 8px */

/* Circle/pill buttons */
border-radius: 50%;   /* For avatar circles */
```

### Animation Speed

```css
/* Faster animations */
transition: all 0.1s ease;  /* Was 0.3s */

/* Slower animations */
transition: all 0.5s ease-out;  /* Was 0.3s */

/* Animation duration for floating effect */
animation: float 2s ease-in-out infinite;  /* Was 3s */
```

## Logo & Branding

### Change Shield Emoji

In both HTML files, search for `🛡️` and replace:

```html
<!-- Current -->
<div class="logo">🛡️</div>

<!-- Alternatives -->
<div class="logo">🔐</div>  <!-- Lock -->
<div class="logo">✅</div>  <!-- Check -->
<div class="logo">⚙️</div>  <!-- Gear -->
<div class="logo">🚀</div>  <!-- Rocket -->
<div class="logo">📊</div>  <!-- Chart -->
```

### Change Application Title

In `main.py`:
```python
app = FastAPI(title="SafeGuard ML Dashboard")
# Change to:
app = FastAPI(title="Your App Name Dashboard")
```

In HTML files:
```html
<title>SafeGuard ML - Login</title>
<!-- Change to: -->
<title>Your App Name - Login</title>
```

## Banner & Status Customization

### Change Status Messages

In `templates/dashboard.html`, search for status text:

```html
<!-- PASSED state -->
<div class="status-text-main">PASSED — Validation checks successful</div>
<div class="status-text-sub">All metrics within acceptable thresholds. Ready for Model Registry promotion.</div>

<!-- FAILED state -->
<div class="status-text-main">FAILED — Deployment Blocked</div>
<div class="status-text-sub">Gate Breach: {{issueText}}</div>
```

Replace with your custom messages:

```html
<!-- Example custom messages -->
<div class="status-text-main">✓ All Systems Green</div>
<div class="status-text-sub">Model is ready for production deployment</div>
```

## Responsive Design Adjustments

### Adjust Breakpoints

```css
/* Current tablet breakpoint */
@media (max-width: 1400px) {
    .metrics-grid { grid-template-columns: repeat(2, 1fr); }
}

/* Change to 1200px for earlier breakpoint */
@media (max-width: 1200px) {
    .metrics-grid { grid-template-columns: repeat(2, 1fr); }
}

/* Mobile breakpoint */
@media (max-width: 768px) {
    /* Styles here */
}
```

### Adjust Sidebar Width

```css
/* Current */
.sidebar { width: 280px; }

/* Wider sidebar */
.sidebar { width: 350px; }

/* Narrower sidebar */
.sidebar { width: 220px; }
```

## Advanced Customizations

### Add Custom Scrollbar

```css
/* Add to console-output style */
.console-output::-webkit-scrollbar {
    width: 12px;  /* Changed from 8px */
}

.console-output::-webkit-scrollbar-thumb {
    background: linear-gradient(180deg, #4CAF50, #2E7D32);
    border-radius: 6px;
}

.console-output::-webkit-scrollbar-thumb:hover {
    background: #4CAF50;
}
```

### Add Animations

```css
/* Slide-in animation for cards */
.metric-card {
    animation: slideIn 0.5s ease-out;
}

@keyframes slideIn {
    from {
        opacity: 0;
        transform: translateX(-20px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

/* Bounce effect on hover */
.metric-card:hover {
    animation: bounce 0.6s ease;
}

@keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}
```

### Add Box Shadows

```css
/* Subtle shadow */
box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);

/* Medium shadow */
box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);

/* Deep shadow */
box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);

/* Colored shadow (on PASSED state) */
.status-banner.passed {
    box-shadow: 0 8px 24px rgba(76, 175, 80, 0.3);
}
```

### Custom Gradients

```css
/* Diagonal gradient */
background: linear-gradient(135deg, #4CAF50 0%, #2E7D32 100%);

/* Vertical gradient */
background: linear-gradient(180deg, #4CAF50 0%, #2E7D32 100%);

/* Radial gradient */
background: radial-gradient(circle, #4CAF50 0%, #2E7D32 100%);

/* Complex multi-color gradient */
background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
```

## Slider Styling

### Change Slider Color Gradient

```css
input[type="range"] {
    /* Green to Red gradient for risk indication */
    background: linear-gradient(to right, #4CAF50 0%, #FFC107 50%, #F44336 100%);
}

/* Alternative: All green */
input[type="range"] {
    background: linear-gradient(to right, #2E7D32 0%, #4CAF50 100%);
}

/* Alternative: Blue scale */
input[type="range"] {
    background: linear-gradient(to right, #1976D2 0%, #42A5F5 100%);
}
```

### Change Thumb (Slider Dot)

```css
input[type="range"]::-webkit-slider-thumb {
    width: 20px;      /* Make bigger */
    height: 20px;
    background: #4CAF50;
    box-shadow: 0 4px 12px rgba(76, 175, 80, 0.6);
}
```

## Print Stylesheet

```css
/* Add to dashboard.html for printing */
@media print {
    .sidebar { display: none; }
    .console-section { display: none; }
    
    body {
        background: white;
        color: black;
    }
    
    .metric-card {
        border: 1px solid black;
        background: white;
    }
}
```

## Dark Mode Toggle (Advanced)

To add a light mode toggle:

```javascript
// Add to dashboard.js
function toggleDarkMode() {
    document.body.classList.toggle('light-mode');
}

// Add to CSS
body.light-mode {
    background: #FFFFFF;
    color: #000000;
}

body.light-mode .sidebar {
    background: #F5F5F5;
}

body.light-mode .metric-card {
    background: #FFFFFF;
    border-color: #CCCCCC;
}
```

## Testing Changes

After making CSS changes:

1. **Save the file** (`Ctrl+S`)
2. **Refresh browser** (`Ctrl+R` or `Cmd+R`)
3. **Clear cache** if needed (`Ctrl+Shift+R`)
4. **Check mobile view** (F12 → Toggle Device Toolbar)

## Useful CSS Tools

- **Color Picker**: https://htmlcolorcodes.com
- **Gradient Generator**: https://www.cssmatic.com/gradient-generator
- **Animation Timing**: https://easings.net
- **Box Shadow Generator**: https://www.cssmatic.com/box-shadow
- **Font Pairing**: https://www.fontpair.co

---

**Happy customizing! 🎨**
