# Step 1. Record and prepare the audio

Use a small room with soft furnishings. Turn off fans and HVAC if possible. Place the microphone about 8 inches (20 cm) from your mouth and slightly off-axis. Use lossless capture on your phone or recorder if available, and turn off automatic gain, noise suppression, and voice isolation. Keep the original files.

## Record five seconds of room tone

Start the [recorder](../tools/recorder/README.md) with the bundled English session.

```bash
python tools/recorder/server.py --out ref/raw
```

Record before speaking. A median floor below -50 dBFS is quiet. Between -50 and -42 dBFS is usable if speech is at least 22 dB above the room tone. Above -42 dBFS, try a quieter space before recording the full session. Repeat any room tone clip with a chair scrape, keystroke, or voice.

Use the same setup for the delivery styles, comparison lines, and free talk in [step 2](02_reference-recordings.md).

## Prepare one delivery style at a time

Recordings made in the browser come with a matching text file. Pass the transcript for that set of readings to `ref_prep.py`. The script takes a plain transcript, with one line per sentence.

```bash
python tools/ref_prep.py ref/raw/S1_1.wav ref/raw/S1_2.wav ref/raw/S1_3.wav \
  --script ref/raw/S1_1.txt --out ref/explaining --lang en
```

The tool removes DC offset and filters rumble below 70 Hz. It uses mild noise reduction above a -62 dBFS noise floor and caps attenuation at 12 dB. It uses speech recognition to find clean spans of complete sentences and writes `ref.wav`, `ref.txt`, alternate candidates, and a report. Listen to each candidate you plan to use and correct its transcript to match the exact words spoken.

Choose a reference that ends after a complete word and preserves its quiet final sound. Leave roughly 0.2 seconds after the final word for Qwen. A clipped word or the start of a following word can bleed into the generation.

A long drop-off after speech can indicate room reflections. The recorder's `tail_drop_db` measures how far the signal falls during the first 120 ms of a pause. Treat low values as a prompt to listen. If re-recording is impractical, try `ref_prep.py --wpe` and compare cloned samples with and without dereverberation.
