# Dim Screen Feature Implementation Guide

## Overview

The dim screen feature allows users to turn off the screen display with a single button click. The screen automatically turns back on when any remote button is pressed.

## How It Works

### Android Layer
- **File**: `starboard/android/apk/app/src/main/java/dev/cobalt/coat/CobaltActivity.java`
- **Methods**:
  - `setDimScreen(float dimPercent)`: Sets the dim level (0-100%)
  - `onKeyDown(int keyCode, KeyEvent event)`: Automatically undims when any remote button is pressed

### C++/JavaScript Bridge Layer  
- **Files**: 
  - `cobalt/h5vcc/h5vcc_tizen_tube.idl` (API interface)
  - `cobalt/h5vcc/h5vcc_tizen_tube.h` (header)
  - `cobalt/h5vcc/h5vcc_tizen_tube.cc` (implementation)
- **Methods**:
  - `SetDimScreen(float dim_level)`: Call from JavaScript to set dim level
  - `ToggleDimScreen()`: Call from JavaScript to toggle between dim and normal

## Usage in JavaScript

### Method 1: Direct API Calls

```javascript
// Dim the screen to 100% (fully black)
window.h5vcc.titaniumTube.SetDimScreen(100);

// Turn off dim (0%)
window.h5vcc.titaniumTube.SetDimScreen(0);

// Toggle between dimmed and normal
window.h5vcc.titaniumTube.ToggleDimScreen();

// Set custom dim level (e.g., 50% opacity)
window.h5vcc.titaniumTube.SetDimScreen(50);
```

### Method 2: YouTube Player Integration

Add this script to your HTML to inject a button into YouTube's player:

```javascript
// Wait for YouTube player to load
const injectDimButton = () => {
  // Find the player controls container
  const controlsContainer = document.querySelector('.ytp-right-controls');
  
  if (!controlsContainer) {
    // If not found, retry after a short delay
    setTimeout(injectDimButton, 500);
    return;
  }

  // Create the dim button
  const dimButton = document.createElement('button');
  dimButton.className = 'ytp-button';
  dimButton.title = 'Toggle Screen Dim (Press any button to restore)';
  dimButton.innerHTML = '🔆'; // Sun emoji or custom icon
  dimButton.style.padding = '8px 12px';
  dimButton.style.fontSize = '18px';
  dimButton.style.cursor = 'pointer';
  dimButton.style.border = 'none';
  dimButton.style.background = 'transparent';
  dimButton.style.color = 'white';
  
  let isDimmed = false;

  dimButton.addEventListener('click', () => {
    if (window.h5vcc && window.h5vcc.titaniumTube) {
      window.h5vcc.titaniumTube.ToggleDimScreen();
      isDimmed = !isDimmed;
      dimButton.innerHTML = isDimmed ? '🌙' : '🔆'; // Change icon based on state
    }
  });

  controlsContainer.insertBefore(dimButton, controlsContainer.firstChild);
};

// Start injection when page is ready
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', injectDimButton);
} else {
  injectDimButton();
}
```

### Method 3: Custom Userscript (Tampermonkey/Greasemonkey)

```javascript
// ==UserScript==
// @name         YouTube Dim Screen Button
// @namespace    http://tampermonkey.net/
// @version      1.0
// @description  Adds a dim screen button to YouTube player
// @author       Your Name
// @match        https://www.youtube.com/*
// @run-at       document-end
// ==/UserScript==

(function() {
  'use strict';

  function injectDimButton() {
    const controlsContainer = document.querySelector('.ytp-right-controls');
    if (!controlsContainer || document.getElementById('tizentube-dim-button')) {
      return;
    }

    const dimButton = document.createElement('button');
    dimButton.id = 'tizentube-dim-button';
    dimButton.className = 'ytp-button';
    dimButton.title = 'Toggle Screen Dim (Press any button to restore)';
    dimButton.innerHTML = '🔆';
    dimButton.style.cssText = `
      padding: 8px 12px;
      font-size: 18px;
      cursor: pointer;
      border: none;
      background: transparent;
      color: white;
    `;

    let isDimmed = false;

    dimButton.addEventListener('click', () => {
      if (window.h5vcc && window.h5vcc.titaniumTube) {
        window.h5vcc.titaniumTube.ToggleDimScreen();
        isDimmed = !isDimmed;
        dimButton.innerHTML = isDimmed ? '🌙' : '🔆';
      }
    });

    controlsContainer.insertBefore(dimButton, controlsContainer.firstChild);
  }

  // Inject button when player is ready
  setTimeout(injectDimButton, 1000);
  
  // Also inject on navigation (for YouTube's dynamic loading)
  const observer = new MutationObserver(injectDimButton);
  observer.observe(document.body, { subtree: true, childList: true });
})();
```

## Feature Behavior

### Dimming
- Screen dims to 100% opacity (fully black overlay)
- Overlay appears on top of all content
- Player controls are blocked while screen is dimmed

### Auto-Restore
- **Any remote button press** automatically turns off the dim
- This includes: D-pad, OK/Select, return, play/pause, etc.
- User just needs to press any button on their TV remote

### Integration Points
- **YouTube**: Search for or fork a userscript that injects the button
- **Other Platforms**: Modify the insertion selector and styling for your platform

## Testing

1. **Build and install the APK**:
   ```bash
   cd starboard/android/apk
   ./gradlew assembleDebug
   adb install app/build/outputs/apk/debug/app-debug.apk
   ```

2. **Open the app and navigate to YouTube** (or your streaming service)

3. **Open browser console** (Chrome DevTools, or use Inspector)

4. **Test the API**:
   ```javascript
   // Test basic dim
   window.h5vcc.titaniumTube.SetDimScreen(100);
   
   // Should dim the screen
   // Press any remote button - screen should turn back on
   ```

5. **If using injected button**:
   - Click the button to toggle dim
   - Press any remote button to restore
   - Icon should change based on dim state

## Troubleshooting

### API Not Available
- Ensure you're using a recent build of TizenTubeCobalt
- Check that h5vcc object exists: `console.log(window.h5vcc)`

### Button Not Appearing
- Check console for JavaScript errors
- Verify CSS selectors match the current player layout
- The YouTube player structure may change frequently

### Screen Doesn't Undim on Key Press
- Verify `onKeyDown` override is in CobaltActivity
- Try pressing different remote buttons (some may be captured by the player)
- Check Android logcat for any errors: `adb logcat | grep TizenTube`

## Files Modified

1. `cobalt/h5vcc/h5vcc_tizen_tube.idl` - Added ToggleDimScreen() method
2. `cobalt/h5vcc/h5vcc_tizen_tube.h` - Added method declaration and current_dim_level_ field
3. `cobalt/h5vcc/h5vcc_tizen_tube.cc` - Implemented ToggleDimScreen() and dim tracking
4. `starboard/android/apk/app/src/main/java/dev/cobalt/coat/CobaltActivity.java`:
   - Added `isScreenDimmed` field
   - Updated `setDimScreen()` to track state
   - Added `onKeyDown()` override to auto-undim

## Next Steps

1. Build and test the feature
2. Inject button JavaScript into your streaming website
3. Customize the button styling to match your UI
4. Consider creating a platform-specific implementation guide

