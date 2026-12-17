# Audio Library Search

A lightweight single-file web interface designed for NAS servers and local directories. It transforms a standard directory listing into a searchable and mobile friendly music library without requiring a database or complex backend.

---

## Features

* **Zero Configuration**: Drop the file into any folder containing audio files and it works immediately.
* **Smart Search**: Real-time filtering for track names and file extensions.
* **Format Support**: Automatically detects and lists MP3, FLAC, WAV, OGG, M4A, OPUS and AIFF files.
* **Adaptive Design**: Separate layouts for desktop and mobile devices including a glassmorphism header.
* **No Dependencies**: Pure HTML, CSS and vanilla JavaScript with no external requests.

---

## Technical Details

The application works by fetching the local directory index and parsing anchor tags. It is ideal for low power hardware like Raspberry Pi or older NAS units because the client side handles all processing.

### Performance
* Minimal CPU usage on the server.
* Debounced search input to prevent interface lag.
* Hardware accelerated CSS animations for smooth scrolling.

---

## Installation

1. Download the files.
2. Place it in the root of your music folder on your server.
3. Ensure your web server allows directory listings.
4. Access the file through your browser.

---

## Customization

The interface uses CSS variables for easy theming. You can modify the colors at the top of the file to match your setup:

```css
:root {
  --bg:      #0d0d0d;
  --surface: #161616;
  --accent:  #e8a045;
  --text:    #f0ebe3;
}
```

---

## Setup (for beginners)

This guide assumes you have **nothing installed** except a computer (or an old
Android phone) and a folder of music. You only need **Python 3** to run the
library — everything else is plain files.

### What is in the folder?

| File / folder        | What it is                                                     |
|----------------------|----------------------------------------------------------------|
| `search.html`        | The player: search, EQ, reverb, stereo width, 8D rotate        |
| `files.json`         | The song list that `search.html` reads (generated, never exported) |
| `index_songs.sh`     | Rebuilds `files.json` after you add songs                      |
| `thumbs/`            | Cover images (optional, the player works without them)         |
| `ytmp3.html`         | Page for downloading songs from YouTube (optional)             |
| `server.py`          | Small helper server for `ytmp3.html` (optional)                |
| `install_song.sh`    | Command-line YouTube downloader (optional)                     |
| `Export/`            | `export.py` + `export.sh` — packs everything into a zip        |

### Step 1 — Get the files

Either download the files from wherever they were shared, or use the exporter
(built into the library folder):

```bash
cd ~/songs/Export
python3 export.py          # clean copy (no songs, no cover images) → Export/audio-library-<date>.zip
./export.sh --all          # optional: everything INCLUDING the songs
./export.sh --thumbs       # optional: also include the cover images in thumbs/
```

The zip is written to the `Export/` folder — open it in a browser and download
it if it is on another machine. Unzip it into a new folder, for example
`~/songs`. The default export is a clean copy: it has no songs, no cover
images and no generated song list (`files.json` is rebuilt by
`index_songs.sh` on the receiving side), just an **empty `thumbs/` folder**
ready for covers (the player works fine without them).

### Step 2 — Install Python 3

**Linux / macOS / Raspberry Pi / NAS:** Python 3 is usually already there.
Check with:

```bash
python3 --version
```

If it is missing, install it (`sudo apt install python3` on Debian/Ubuntu, or
`brew install python` on macOS).

**Android (Termux — turns an old phone into the server):**

1. Install **Termux** (from F-Droid or the Play Store).
2. Open Termux and run:

```bash
pkg update && pkg upgrade -y
pkg install python -y
termux-setup-storage   # lets Termux see your files (tap Allow)
```

### Step 3 — Start a tiny web server

`search.html` has to be opened through a web server (double-clicking the file
is not enough — browsers block audio features on `file://` links).

Go into the library folder and start Python's built-in server:

```bash
cd ~/songs
python3 -m http.server 8000
```

Now open this address in the browser of any device on the same Wi-Fi:

```
http://<the-computer's-IP>:8000/search.html
```

* On the computer itself: `http://localhost:8000/search.html`
* Find the IP with `ip addr` (Linux) or `ifconfig` (macOS) — e.g. `192.168.0.4`.

**On Android:** while Termux is open, `http://localhost:8000/search.html`
works in the phone's browser too. Keep Termux running (it must stay open while
you listen). To let other devices connect, use the phone's Wi-Fi IP
(Settings → About phone → Status → IP address).

### Step 4 — Put music in the library

**Option A — copy files in:** copy `.mp3` / `.flac` / `.wav` / `.ogg` / `.m4a` /
`.aac` / `.opus` / `.wma` / `.aiff` / `.alac` files directly into `~/songs`,
then rebuild the song list:

```bash
bash ~/songs/index_songs.sh
```

Refresh `search.html` and the songs appear. Cover art goes in `thumbs/` with
the same name as the song, e.g. `thumbs/My Song.jpg`.

**Option B — download from YouTube:** start the download helper in a second
Termux/terminal window (leave the web server running in the first one):

```bash
cd ~/songs
python3 server.py          # listens on port 4326
```

Then open `http://<IP>:4326/ytmp3.html` (or `http://localhost:4326/ytmp3.html`),
paste a YouTube link and press download. It uses `yt-dlp` (install with
`pkg install yt-dlp` on Termux, or `pip install yt-dlp`) and refreshes
`files.json` automatically when done.

### Step 5 — Listen

Open `search.html`, tap a song and use the player bar at the bottom:

* **EQ** (slider icon) — 10-band equalizer, presets, preamp, bass boost.
  Boosts are trimmed automatically so the sound never clips or crackles.
* **Room & Space** — reverb presets (`Room`, `Studio`, `Club`, `Concert Hall`,
  `Cathedral`, `Stadium`, `Plate`) with a wet/dry **Reverb** slider.
* **Stereo Width** — 0–200 % mid/side widening.
* **8D Rotate** — moves the sound in a real 3D circle around your head
  (HRTF). It works together with Room & Space: the reverb stays around you
  as room ambience while the dry sound orbits. Use headphones for the full
  effect. Switching it on resets the effects to a sensible starting point:
  Flat EQ, **Concert Hall** reverb at 30 %, stereo width 100 % — change
  any of them afterwards as you like.
* **A / B loop**, tempo and pitch sliders are on the player bar.

### Sharing the library with someone else 

```bash
cd ~/songs/Export
python3 export.py            # or: ./export.sh        → clean copy (no songs, no covers, empty thumbs/)
./export.sh --all            # full backup: includes the songs and files.json
./export.sh --thumbs         # also include the cover images in thumbs/
./export.sh --no-thumbs      # don't even add the empty thumbs/ folder
```

A clean copy ships only the toolkit — the pages, scripts, readme, icon and the
exporter. Everything personal or generated stays behind: songs, cover images,
`files.json` (the song list — built by `index_songs.sh` after unzipping),
saved directory-listing pages (e.g. a stray `index.html` from the web server)
and older exports in `Export/`.

While the web server is running, the zip can be downloaded from any browser
at `http://<IP>:8000/Export/<the-zip-file>.zip`. The person receiving it unzips
it, puts their songs in, runs `bash index_songs.sh` once to create their
`files.json`, and follows steps 2–5 above.

### Troubleshooting

| Problem | Fix |
|---|---|
| Song list is empty | Run `bash ~/songs/index_songs.sh` and refresh the page |
| No sound / player does nothing | Make sure you opened `http://.../search.html`, not the raw file; tap play once (browsers require a tap before audio starts) |
| Other devices can't connect | Both devices must be on the same Wi-Fi; allow port 8000 through the firewall |
| Cover images missing | Put `.jpg` files in `thumbs/` named exactly like the song file |
| Termux stops playing | Disable battery optimisation for Termux and keep it open |
