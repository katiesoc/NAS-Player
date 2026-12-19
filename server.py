#!/usr/bin/env python3
"""
YT→MP3 backend server for ytmp3.html
Streams yt-dlp output as Server-Sent Events.

Usage:
    python3 server.py          # listens on port 4326
    python3 server.py 8080     # custom port
"""
import sys, os, json, subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

SONGS_DIR = Path.home() / "songs"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4326


def cors(h):
    h.send_header("Access-Control-Allow-Origin", "*")
    h.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
    h.send_header("Access-Control-Allow-Headers", "Content-Type")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a): pass  # silence default access logs

    def do_OPTIONS(self):
        self.send_response(204)
        cors(self)
        self.end_headers()

    def do_POST(self):
        if self.path != "/api/run":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length))
        cmd        = body.get("cmd")
        url        = body.get("url", "")
        thumb_mode = body.get("thumbMode", "link")  # 'link' | 'search'

        self.send_response(200)
        cors(self)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()

        def emit(line):
            try:
                self.wfile.write(f"data: {line}\n\n".encode())
                self.wfile.flush()
            except Exception:
                pass

        try:
            # ── UPDATE yt-dlp ──────────────────────────────────────────────
            if cmd == "update":
                emit("⬆  Updating yt-dlp via pip…")
                proc = subprocess.run(
                    [sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp"],
                    capture_output=True, text=True
                )
                for line in (proc.stdout + proc.stderr).splitlines():
                    emit(line)
                if proc.returncode == 0:
                    emit("✓ yt-dlp updated!")
                    emit("__DONE__")
                else:
                    emit("⚠ Update failed.")
                    emit("__ERROR__")
                return

            # ── DOWNLOAD ───────────────────────────────────────────────────
            if cmd == "download":
                if not url:
                    emit("⚠ No URL provided.")
                    emit("__ERROR__")
                    return

                os.chdir(SONGS_DIR)
                emit(f"⬇  Downloading: {url}")

                # Step 1: download as MP3
                # --print after_move:filepath tells yt-dlp to print the final
                # file path after conversion — reliable even for already-downloaded files
                dl_proc = subprocess.Popen(
                    ["yt-dlp", "-x", "--audio-format", "mp3",
                     "-o", "%(title)s.%(ext)s",
                     "--print", "after_move:filepath",
                     url],
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
                )
                detected_path = None
                for line in dl_proc.stdout:
                    stripped = line.rstrip()
                    # yt-dlp prints the filepath alone on its own line
                    if stripped.endswith(".mp3") and not stripped.startswith("["):
                        detected_path = stripped
                    else:
                        emit(stripped)
                dl_proc.wait()

                if dl_proc.returncode != 0:
                    emit("⚠ Download failed.")
                    emit("__ERROR__")
                    return

                if detected_path:
                    latest = Path(detected_path)
                    if not latest.is_absolute():
                        latest = SONGS_DIR / latest
                else:
                    # fallback: newest mp3 by mtime
                    mp3s = sorted(
                        SONGS_DIR.glob("*.mp3"),
                        key=lambda f: f.stat().st_mtime,
                        reverse=True
                    )
                    if not mp3s:
                        emit("⚠ Could not find downloaded MP3.")
                        emit("__ERROR__")
                        return
                    latest = mp3s[0]

                name = latest.stem
                emit(f"__NAME__:{name}")
                emit(f"✓ Downloaded: {name}.mp3")

                # Step 2: fetch thumbnail
                thumb_path = SONGS_DIR / "thumbs" / f"{name}.jpg"
                if thumb_mode == "link":
                    emit("🖼  Fetching thumbnail from link…")
                    t_src = url
                else:
                    emit(f"🔍 Searching thumbnail for: {name}")
                    t_src = f"ytsearch1:{name}"

                t_proc = subprocess.run(
                    ["yt-dlp", "--write-thumbnail", "--convert-thumbnails", "jpg",
                     "--skip-download", "-o", f"thumbs/{name}", t_src],
                    capture_output=True, text=True, cwd=SONGS_DIR
                )
                for line in (t_proc.stdout + t_proc.stderr).splitlines():
                    if line.strip():
                        emit(f"· {line}")

                # Step 3: embed thumbnail into MP3
                if thumb_path.exists():
                    emit("✓ Embedding thumbnail…")
                    embed_script = (
                        "import sys\n"
                        "from mutagen.id3 import ID3, APIC, ID3NoHeaderError\n"
                        "from mutagen.mp3 import MP3\n"
                        "f, t = sys.argv[1], sys.argv[2]\n"
                        "try:\n"
                        "    audio = ID3(f)\n"
                        "except ID3NoHeaderError:\n"
                        "    MP3(f).save()\n"
                        "    audio = ID3(f)\n"
                        "with open(t, 'rb') as img:\n"
                        "    audio['APIC:Cover'] = APIC(\n"
                        "        encoding=3, mime='image/jpeg',\n"
                        "        type=3, desc='Cover', data=img.read()\n"
                        "    )\n"
                        "audio.save()\n"
                        "print('Embedded!')\n"
                    )
                    ep = subprocess.run(
                        [sys.executable, "-c", embed_script, str(latest), str(thumb_path)],
                        capture_output=True, text=True
                    )
                    if ep.returncode == 0:
                        emit("✓ Thumbnail embedded.")
                    else:
                        emit("⚠ Embed failed — is mutagen installed?")
                        emit(f"· {ep.stderr.strip()}")
                else:
                    emit("⚠ No thumbnail found, skipping embed.")

                # Step 4: re-index library
                emit("⏳ Re-indexing library…")
                idx = subprocess.run(
                    ["bash", str(SONGS_DIR / "index_songs.sh")],
                    capture_output=True, text=True, cwd=SONGS_DIR
                )
                for line in idx.stdout.splitlines():
                    if line.strip():
                        emit(f"· {line}")
                emit("✓ Library updated.")
                emit("__DONE__")

        except Exception as e:
            emit(f"⚠ Exception: {e}")
            emit("__ERROR__")


if __name__ == "__main__":
    print(f"🎵 YT→MP3 server on http://localhost:{PORT}")
    print(f"   Songs dir : {SONGS_DIR}")
    print("   Stop with : Ctrl+C")
    HTTPServer(("", PORT), Handler).serve_forever()