#!/bin/bash
cd ~/songs

# Step 1: prompt for link
echo "🎵 Paste the YouTube link:"
read -r LINK

# Step 2: download as mp3
echo ""
echo "⬇️  Downloading..."
yt-dlp -x --audio-format mp3 -o "%(title)s.%(ext)s" "$LINK"

# Step 3: thumbnail
echo ""
echo "🖼️  Fetch thumbnail from that exact link? (Y) or search automatically? (N)"
read -r THUMB_CHOICE

LATEST=$(ls -t ~/songs/*.mp3 | head -1)
FILENAME=$(basename "$LATEST" .mp3)
THUMB="thumbs/$FILENAME.jpg"

if [[ "$THUMB_CHOICE" =~ ^[Yy]$ ]]; then
    echo "📸 Grabbing thumbnail from link..."
    yt-dlp --write-thumbnail --convert-thumbnails jpg --skip-download \
        -o "thumbs/$FILENAME" "$LINK"
else
    echo "🔍 Searching for thumbnail automatically..."
    yt-dlp --write-thumbnail --convert-thumbnails jpg --skip-download \
        -o "thumbs/$FILENAME" \
        "ytsearch1:$FILENAME"
fi

# Step 4: embed thumbnail into mp3
if [ -f "$THUMB" ]; then
    echo "✅ Embedding thumbnail..."
    SONG_FILE="$LATEST" THUMB_FILE="$THUMB" python3 -c "
import os
from mutagen.id3 import ID3, APIC, ID3NoHeaderError
from mutagen.mp3 import MP3
f = os.environ['SONG_FILE']
t = os.environ['THUMB_FILE']
try:
    audio = ID3(f)
except ID3NoHeaderError:
    MP3(f).save()
    audio = ID3(f)
with open(t, 'rb') as img:
    audio['APIC:Cover'] = APIC(encoding=3, mime='image/jpeg', type=3, desc='Cover', data=img.read())
audio.save()
print('Embedded!')
"
else
    echo "⚠️  No thumbnail found, skipping embed"
fi

# Step 5: reindex
echo ""
echo "⏳ Waiting 15 seconds then updating library..."
sleep 15
bash ~/songs/index_songs.sh

echo ""
echo "🎉 Done! Song is in your library."
