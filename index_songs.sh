#!/bin/bash
# Run this from your ~/songs folder whenever you add new songs
# It generates files.json which search.html uses to list all songs

SONGS_DIR="${1:-$HOME/songs}"
OUTPUT="$SONGS_DIR/files.json"

echo "Indexing $SONGS_DIR..."

python3 -c "
import os, json
songs_dir = '$SONGS_DIR'
exts = {'.mp3','.flac','.wav','.ogg','.m4a','.aac','.opus','.wma','.aiff','.alac'}
files = [f for f in os.listdir(songs_dir) if os.path.splitext(f)[1].lower() in exts]
files.sort(key=lambda f: os.path.getmtime(os.path.join(songs_dir, f)), reverse=True)
with open('$OUTPUT', 'w') as out:
    json.dump(files, out, ensure_ascii=False)
print(f'Done! Indexed {len(files)} songs to $OUTPUT')
"
