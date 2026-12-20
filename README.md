# NAS-Player

A self-hosted music library and player for a NAS, Raspberry Pi, computer, or old
Android phone. No database, no accounts, no frameworks: static files, a folder of
music and Python 3.

![NAS-Player preview](preview.png)

*Example screenshot.*

## What's new in 1.2.0

- **Processed downloads end cleanly at the selection** — when you download an A→B
  snippet (or a whole track) with tempo, pitch or effects applied, the WAV now ends
  exactly where the selection ends (scaled by the tempo/pitch settings).
  Previously the offline renderer appended the full reverb impulse-response length
  as a tail — 2.8 s for Concert Hall, 3.9 s for Stadium, 4.6 s for Cathedral — and
  almost all of that was inaudible decay, so the last 4–5 seconds of the file were
  blank and quiet. The tail is now trimmed off and the cut gets a clean 5 ms
  fade-out, like a normal song ending. Reverb still rings throughout the selection.
- **MIT License** added.
- Username references updated to `katiesoc`.

## Features

- **Search** — filters the library in real time by song name.
- **Dark UI** — responsive grid layout with cover thumbnails; works on desktop and mobile.
- **Format support** — MP3, FLAC, WAV, OGG, M4A, AAC, OPUS, WMA, AIFF and ALAC.
- **Audio engine** (Web Audio API):
  - 10-band graphic equalizer with presets (Flat, Bass Boost, Vocal, Presence, Warm, Rock, Electronic, Loudness)
  - preamp and extra bass boost
  - automatic headroom trimming and safety limiter, so heavy boosts do not clip or crackle
  - convolution reverb / room presets (Room, Studio, Club, Concert Hall, Cathedral, Stadium, Plate) with wet/dry mix
  - mid/side stereo width control (0–200 %)
  - **8D Rotate** — HRTF spatial audio orbiting your head (best with headphones)
- **Tempo and pitch** — adjusted independently.
- **A–B loop** — sets A and B points to loop any section of a track.
- **Download with effects** — **DL** downloads the original file directly when nothing
  is changed, or a WAV rendered offline through the current tempo, pitch, EQ, reverb,
  width, 8D and limiter settings. When a loop is set, only the A→B section is rendered.
- **YouTube → MP3 downloader** — optional web page (`ytmp3.html`) and small helper
  server (`server.py`) using `yt-dlp` to download audio, fetch and embed thumbnails,
  and re-index the library automatically.
- **Portable** — `Export/` contains a one-command zip exporter for sharing the toolkit
  or making a full backup.
- **Installable pages** — `search.html` and `ytmp3.html` include web app manifests and
  home-screen icons.

## Requirements

| What | Needed for |
| --- | --- |
| Python 3 (standard library only) | Serving the library (`python3 -m http.server` or `http-server`), `index_songs.sh`, `server.py`, `Export/` |
| Python 3 + Node.js/npm (optional) | Serving with `npx http-server` instead of Python's built-in server |
| yt-dlp + ffmpeg (optional) | YouTube downloads (`ytmp3.html`, `server.py`, `install_song.sh`) |
| mutagen (optional Python package) | Embedding cover art into downloaded MP3 files |

The player itself (`search.html`) is a single self-contained HTML file, with no build
step and no server-side logic required. It loads Google Fonts when online and falls
back to system fonts offline.

## Quick start

```bash
# 1. Put the NAS-Player files and your music in a folder, e.g. ~/songs
mkdir -p ~/songs/thumbs
cp search.html index_songs.sh ytmp3.html server.py icon.png ~/songs/
cp -r Export ~/songs/
cp your-music/*.mp3 ~/songs/

# 2. Build the song list
cd ~/songs
bash index_songs.sh

# 3. Serve it
python3 -m http.server 8000
```

Open `http://<server-ip>:8000/search.html` in any browser on the same network
(on the server itself: `http://localhost:8000/search.html`).

## Installation guides

### Computer, NAS or Raspberry Pi

1. Install Python 3 if it is not already present:
   - Debian/Ubuntu/Raspberry Pi OS: `sudo apt install python3`
   - macOS: `brew install python`
   - Most NAS systems have Python 3 via their package manager or a container.

2. Copy the project into your music folder (for example `~/songs`) and put your
   audio files there.

3. Generate `files.json` (the song list the player reads):

   ```bash
   bash ~/songs/index_songs.sh
   ```

   Run this again any time you add or remove songs.

4. Start a web server in the library folder:

   ```bash
   cd ~/songs
   python3 -m http.server 8000
   ```

   If you prefer [http-server](https://www.npmjs.com/package/http-server), start it
   with caching disabled so browsers always pick up changes:
   `npx --yes http-server -p 8000 -c-1`

5. Open the player at `http://<server-ip>:8000/search.html`.

   Find your IP with `ip addr` (Linux) or `ifconfig` (macOS). To keep it running in
   the background on Linux, use `tmux`, `screen` or a systemd service.

### Android phone with Termux

Turn an old Android phone into a pocket music server:

1. Install Termux (recommended: from F-Droid) and open it.
2. Install the basics:

   ```bash
   pkg update && pkg upgrade -y
   pkg install python -y
   termux-setup-storage    # allows access to shared storage (tap Allow)
   ```

3. Put the NAS-Player files and your music in `~/songs` (the home directory inside Termux).
4. Index and start the server:

   ```bash
   cd ~/songs
   bash index_songs.sh
   python3 -m http.server 8000
   ```

5. Open `http://localhost:8000/search.html` on the phone itself, or
   `http://<phone-wifi-ip>:8000/search.html` from any other device on the same Wi-Fi.

6. Keep playback running in the background:
   - Keep Termux open, or acquire a wake lock from the Termux notification.
   - Disable battery optimisation for Termux in Android settings (otherwise playback
     may stop when the screen locks).

The YouTube helper (`server.py`) expects the library in `~/songs` (its default). Keep
your songs there for the one-click YouTube workflow.

## Managing your music

### Copy songs in manually

Copy any supported audio files into `~/songs`, then rebuild the index:

```bash
bash ~/songs/index_songs.sh
```

Refresh the player page and the new songs appear.

### Cover art / thumbnails

Put `.jpg` images in `thumbs/` with the same base name as the song:

```
songs/My Song.mp3
songs/thumbs/My Song.jpg
```

Thumbnails are optional; songs without one show a music-note fallback. Other image
formats supported by the browser (PNG, WebP, GIF) also work in `thumbs/`.

### Download from YouTube — web UI

The included `ytmp3.html` page and `server.py` helper download audio, grab a
thumbnail, embed it into the MP3 and re-index the library automatically.

1. Install the tools (Termux shown; on Linux use your package manager / pip):

   ```bash
   pkg install python ffmpeg yt-dlp -y
   pip install mutagen
   ```

2. Start the helper server in a second terminal (leave the web server running in the first):

   ```bash
   cd ~/songs
   python3 server.py          # listens on port 4326
   ```

3. Open `http://<server-ip>:4326/ytmp3.html`, or open
   `http://<server-ip>:8000/search.html` and tap the **YT → MP3** button in the header.

4. Paste a YouTube link, choose whether to take the thumbnail from the same link or
   search for it automatically, and press **Download**.

Extra buttons in the page header:

- **Update yt-dlp** — runs `pip install --upgrade yt-dlp` on the server.
- **Server** — points the page at a different backend address (for example when
  `ytmp3.html` is opened from another device or port).

### Download from YouTube — command line

`install_song.sh` does the same workflow interactively from a terminal:

```bash
bash ~/songs/install_song.sh
```

It asks for the YouTube link and whether to use the video's own thumbnail or search
automatically, downloads the MP3 with `yt-dlp`, embeds the cover with `mutagen`,
then runs `index_songs.sh`.

Requirements: `yt-dlp`, `ffmpeg`, `python3`, and `pip install mutagen`.

## Using the player

### Library and search

- Type in the search bar to filter songs instantly.
- Tap or click a song card to play it; the player bar slides up from the bottom.
- **Prev / Next** switch tracks; previous/next also follow the current search results.

### Progress bar

- Drag or tap anywhere on the progress bar to seek (mouse and touch supported).
- The **-10s / +10s** buttons skip backwards or forwards ten seconds.

### A–B loop

1. Play a song and press **A** to set the loop start.
2. Press **B** to set the loop end (must be at least 0.4 s after A).
3. Playback now loops between A and B.
4. Press **A** again to clear the loop, or **B** again to clear only B.

The current A/B positions are shown under the song title and as markers on the
progress bar.

### Download (DL) — snippets and rendered effects

The **DL** button adapts to what you are doing:

| State | What gets downloaded |
| --- | --- |
| No A/B selection, tempo/pitch unchanged, all effects neutral | The original file, untouched |
| A–B loop set | Only the A → B section (if only A is set: from A to the end of the track) |
| Tempo, pitch or any effect active (EQ, preamp, bass boost, reverb, stereo width, 8D) | The song (or A–B section) rendered offline through the exact same audio chain the player uses |

Details:

- Rendering happens entirely in the browser (Web Audio `OfflineAudioContext`) and
  produces a 16-bit stereo WAV.
- The file ends exactly at the end of the selection (or track), after tempo/pitch
  processing — no extra reverb tail is appended, and a 5 ms fade is applied at the
  start and end to avoid clicks.
- Filenames include the section when a selection is used, e.g. `Song (0m10s-0m20s).wav`,
  and `[processed]` when tempo/pitch/effects were baked in.
- **Tempo** preserves pitch (time-stretch); **Pitch** changes both pitch and speed by
  the same factor, matching live playback.
- The whole track is decoded in the browser before rendering, so very long files
  (e.g. hour-long mixes) may take a while and use significant memory.

### Equalizer and effects

Open the **EQ** panel from the player bar:

- **Presets:** Flat, Bass Boost, Vocal, Presence, Warm, Rock, Electronic, Loudness.
- **10 bands:** 32 Hz → 16 kHz, ±15 dB each; double-click/double-tap a slider to reset that band.
- **Preamp:** -12 to +12 dB make-up gain.
- **Bass Boost:** extra low-shelf at 90 Hz, 0 to +18 dB.
- **Room & Space:** Off, Room, Studio, Club, Concert Hall, Cathedral, Stadium, Plate,
  with a **Reverb** wet/dry mix slider (0–100 %).
- **Stereo Width:** 0–200 % mid/side widening (100 % = original).
- **8D Rotate:** HRTF orbit around your head; use headphones. Switching it on loads a
  balanced starting point (Flat EQ, Concert Hall at 30 %, width 100 %) that you can
  tweak afterwards.
- **Reset all** returns every effect to neutral.

All settings are saved in the browser (`localStorage`) and restored on reload.
Automatic headroom trimming and a final soft limiter keep the output clip-free at any
boost level.

### Tempo and pitch

- **Tempo:** 0.25× – 2.5×, pitch preserved (browser time-stretching).
- **Pitch:** -24 to +24 semitones.
- Both sliders have a reset button.

## Project structure

```
NAS-Player/
├── search.html          # The music library & player (single-file web app)
├── ytmp3.html           # YouTube → MP3 web page (talks to server.py)
├── server.py            # YouTube download helper server (port 4326, SSE streaming)
├── index_songs.sh       # Rebuilds files.json from the audio files in the folder
├── install_song.sh      # Interactive command-line YouTube downloader
├── icon.png             # App / home-screen icon (used by both pages)
├── preview.png          # Screenshot used in this README
├── thumbs/              # Cover images (optional; same name as the song, .jpg)
├── Export/
│   ├── export.py        # Packs the library into a shareable zip
│   └── export.sh        # Convenience wrapper for export.py
├── README.md            # This file
└── files.json           # Generated song list (created by index_songs.sh, not in git)
```

Folder layout on the server:

```
~/songs/
├── (all the files above)
├── files.json           # built by index_songs.sh
├── thumbs/              # cover images
└── *.mp3 / *.flac ...   # your music
```

## Sharing / exporting

`Export/export.py` (or the `./export.sh` wrapper) creates a zip of the library,
excluding your songs and cover images by default:

```bash
cd ~/songs/Export
python3 export.py          # clean copy: toolkit only, empty thumbs/ folder
./export.sh --all          # full backup: includes songs and files.json
./export.sh --thumbs       # also include cover images from thumbs/
./export.sh --no-thumbs    # don't include an empty thumbs/ folder
./export.sh -o FILE.zip    # choose the output file name/path
```

The zip is written to `Export/` by default and can be downloaded from any browser at
`http://<server-ip>:8000/Export/<file>.zip` while the web server is running.

A clean export leaves out songs, cover images, `files.json`, saved directory-listing
pages, backups (`*.bak-*`) and hidden files. The receiver unpacks it, adds songs,
runs `bash index_songs.sh`, and starts the server.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| Song list is empty | Run `bash ~/songs/index_songs.sh`, refresh the page |
| No sound / player does nothing | Open the page through `http://…/search.html`, not as a `file://` path. Tap play once; browsers require a user gesture to start audio |
| Other devices can't connect | Both devices must be on the same network; allow ports 8000 (web) and 4326 (YouTube helper) through the firewall |
| Cover images missing | Put `.jpg` files in `thumbs/` named exactly like the song file |
| Termux stops playing in the background | Disable battery optimisation for Termux and keep it open / acquire a wake lock |
| Page changes don't show up | Your browser cached the old page. With `http-server`, run with `-c-1`; otherwise hard-refresh (pull-to-refresh / Ctrl+F5) |
| YouTube download fails | Update yt-dlp with the **Update yt-dlp** button or `pip install -U yt-dlp`. Make sure `ffmpeg`, `yt-dlp` and `mutagen` are installed |
| Thumbnail not embedded | Install `mutagen` (`pip install mutagen`); the image still goes into `thumbs/` either way |
| Download rendering fails | The file codec may not be decodable by the browser, or the track is too large for available device memory. Try a shorter A–B selection |

## Releases

Ready-to-use zip packages are published in the
[Releases](https://github.com/katiesoc/NAS-Player/releases) section.
Download the latest zip, unzip it into an empty folder, then follow
[Quick start](#quick-start) or [Installation guides](#installation-guides).
