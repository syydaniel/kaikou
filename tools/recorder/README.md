# Reference recorder

The recorder walks the speaker through a recording list, saves each take locally, and shows levels and room noise. When mlx-whisper is available, it also checks scripted takes against the text.

```bash
python tools/recorder/server.py --out ref/raw
python tools/recorder/server.py --list custom-list.json --out ref/custom
```

Open `http://127.0.0.1:8765` and select **Turn on microphone**. Allow microphone access in the browser. The local service listens on loopback.

## In the recorder

- **Space** starts and stops recording. Wait for the read prompt, then leave a second at the end. Room tone stops automatically.
- **P** plays the current take. **N** advances to the next unrecorded item.
- **Record again** moves the old WAV into `_old/` and records a fresh take.
- **Import file** accepts WAV, M4A, AIFF, CAF, MP3, and FLAC. Importing some formats requires FFmpeg or macOS `afconvert`.
- **Quick noise check** measures the room for three seconds without saving a file. Use a room-tone entry for the project's recorded noise measurement.
- Review flagged takes by ear. Whisper can normalize names and numbers, and its transcription may miss a pronunciation error.

## Recording lists

The default list is [list_en.json](list_en.json). For Mandarin, run `server.py --lang zh` or select [list_zh.json](list_zh.json). A custom list may specify `lang` for speech recognition and `ui` for interface language. The command-line `--lang` overrides the list's speech-recognition language.

```json
{
  "title": "Reference recordings",
  "lang": "en",
  "ui": "en",
  "default_place": "bedroom",
  "places": {
    "bedroom": {"label": "Bedroom", "note": "Close the window and turn off the fan"}
  },
  "items": [
    {"key": "R1", "type": "room", "title": "Room tone", "min_sec": 5},
    {
      "key": "S1", "type": "read", "title": "Explaining", "takes": 3,
      "text": "Put a mug on the scale and press tare. Now the display starts at zero."
    }
  ]
}
```

Items run in list order. A missing `place` inherits the previous place or `default_place`. Each `key` starts with a letter and uses up to 24 letters, numbers, or hyphens. Filenames use `<key>_<number>`.

- `room` records room tone for one place.
- `read` takes `text` with optional `takes`, or a `lines` array with one take per entry.
- `free` takes a `prompts` array for unscripted speech.
- `env` records the same text under different conditions. Items with the same `group` must share their `text`.
- `import` adds an external recording through the browser.

Items can set `hint`, `note`, `label`, `feeds`, `optional`, and `min_sec`. Set thresholds in the list with `thresholds`. A place used as a comparison may mark expected noise or reflections with `"expect": ["noise", "echo"]`.

## Output and options

Browser takes are mono WAV at 48 kHz and 24 bits. Scripted takes have a sibling `.txt` file. `takes.json` stores measurements and available transcripts. `skipped.json` lists skipped items, and `_orig/` holds original imports.

Room tone is measured in dBFS over 50 ms frames. The default quiet threshold is -50 dBFS, the usable threshold is -42 dBFS, and the speech-to-room-tone target is 22 dB. Long word-end decay is a prompt to listen for reflections.

Use `--port` to change the local port, `--asr` to choose a Whisper checkpoint, or `--no-asr` to disable transcription. Recording and file import still work without Whisper.
