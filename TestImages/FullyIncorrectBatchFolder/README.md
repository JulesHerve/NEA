# ESP32 Spotify Now Playing Display

A real-time Spotify album artwork and track information display for ESP32-C6 with a 1.47" colour LCD, featuring smooth scrolling text, progress tracking, and next-track preview.

## Features

- **Real-time track information** - Song title, artist, and album artwork
- **Smooth scrolling text** - Long titles and next-track info scroll seamlessly
- **Progress tracking** - Visual progress bar with elapsed/total time
- **Pause detection** - Display stays on when music is paused
- **Next track preview** - Shows what's coming up in your queue
- **Spotify theme** - Authentic black and green colour scheme
- **Fast image transfer** - Optimised chunked transfer for 120×120 album art

## Hardware

- **ESP32-C6-LCD-1.47** ((https://thepihut.com/products/esp32-c6-1-47-display-development-board-172-x-320?variant=55121941791105))
  - 172×320 ST7789 IPS display
  - ESP32-C6 microcontroller
  - USB-C connectivity
- **USB-C cable** (must support data transfer)

## Software Requirements

### Arduino IDE Setup
1. **Install Arduino IDE**
2. **Install ESP32 board support:**
   - File → Preferences
   - Additional Board Manager URLs: `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
   - Tools → Board → Boards Manager
   - Search "esp32"
   - Install **version 3.x by Espressif Systems**
3. **Install Arduino_GFX library:**
   - Sketch → Include Library → Manage Libraries
   - Search "GFX Library for Arduino"
   - Install latest version

### Python Setup
1. **Python 3.8+** required
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Spotify API Setup
1. Go to [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Note your **Client ID** and **Client Secret**
4. Add redirect URI: `http://127.0.0.1:8888/callback`
5. Edit `now_playing.py` and add your credentials:
   ```python
   SPOTIFY_CLIENT_ID = "your_client_id_here"
   SPOTIFY_CLIENT_SECRET = "your_client_secret_here"
   ```

## Installation

### 1. Upload Arduino Sketch

1. Open `esp32_now_playing.ino` in Arduino IDE
2. Select board: **Tools → Board → ESP32C6 Dev Module**
3. Set **Tools → USB CDC On Boot → Enabled**
4. Select your COM port
5. Upload the sketch

### 2. Run Python Script

**Windows:**
```bash
# Quick start
python now_playing.py

# Or use the hidden mode launcher
run_spotify_display_hidden.vbs
```

**Mac/Linux:**
```bash
python3 now_playing.py
```

First run will open a browser for Spotify authentication. Credentials are cached in `.spotify_cache` for future runs.

## Usage

### Quick Start
1. Plug in ESP32 via USB-C
2. Run `run_spotify_display_hidden.vbs` (Windows) or `python now_playing.py`
3. Play music on Spotify
4. Display updates automatically

### Stop the Display
- **Windows:** Run `stop_spotify_display.bat` or close the terminal
- **Mac/Linux:** Press `Ctrl+C` in the terminal

## How It Works

### Architecture
```
Spotify API ← Python Script → Serial (115200 baud) → ESP32 → LCD Display
```

### Serial Protocol
The Python script sends commands over USB serial:

- `META:title|artist|elapsed_ms|duration_ms|playing\n` - Track metadata
- `IMG:120:120\n` + 28,800 bytes + `END\n` - Album artwork (RGB565)
- `UPD:elapsed_ms|playing\n` - Time updates
- `NEXT:title|artist\n` - Next track in queue
- `NONE\n` - Nothing playing

### Image Transfer
- Album art downloaded from Spotify CDN
- resized to 120×120 pixels
- Converted to RGB565 format (16-bit colour)
- Transferred in 2KB chunks with 10ms delays
- Progress bar shown during transfer

### Display Layout
```
┌──────────────────┐  y=0
│  ┌────────────┐  │  y=5     ← Album art (120×120)
│  │            │  │
│  │  ARTWORK   │  │
│  │            │  │
│  └────────────┘  │  y=125
├──────────────────┤  y=132   ← Divider
│   Song Title     │  y=145   ← Title (scrolls)
├──────────────────┤  y=190   ← Divider
│   Artist Name    │  y=200   ← Artist
│                  │
│  ████████░░░░░░  │  y=245   ← Progress bar
│   1:23 / 3:45    │  y=260   ← Time
│                  │
│ Next: Song Name  │  y=280   ← Next track (scrolls)
└──────────────────┘  y=320
```

## Troubleshooting

### Common Issues

**"Port not found" / Arduino can't see ESP32:**
- Make sure you're using a **data-capable USB-C cable**, not charge-only
- Install ESP32 board support version 2.0.17
- Enable **Tools → USB CDC On Boot**
- Try a different USB port

**"Spotify authentication failed":**
- Delete `.spotify_cache` file
- Check Client ID and Client Secret are correct
- Ensure redirect URI is `http://127.0.0.1:8888/callback` (not localhost)
- Run script again - browser will open for re-authentication

**"Image timeout" / Album art not loading:**
- Increase timeout in Arduino sketch (currently 60 seconds)
- Check serial connection is stable
- Reduce image size if needed (edit `ART_W` and `ART_H`)

**Display colours are wrong/inverted:**
- Ensure `IPS` parameter is set to `true` in the Arduino sketch:
  ```cpp
  new Arduino_ST7789(bus, RST_PIN, 0, true, ...)
  ```

**Time keeps running when paused:**
- Update interval is 1 second - up to 1 second drift is normal
- Check that `is_playing` state is being sent correctly

**Text wraps to next line:**
- Scrolling is enabled for long text
- Verify `SCROLL_GAP` and character width calculations

## Development Journey

This project went through extensive troubleshooting and optimisation. See [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md) for a detailed account of all challenges faced and solutions implemented.
