---
name: english-tts
description: Produce natural-sounding English voiceovers with local voice cloning. Use for recording voice references, choosing cloned takes by listening, editing English narration for speech, finishing narration audio, or applying voice effects.
---

# English-TTS

Match the reference delivery to the project. Judge the cloned voice in context and edit any lines that sound awkward aloud. Get the speaker's consent before cloning anyone else's voice.

Read the relevant step below. Resolve `docs/` and `tools/` relative to this file. Keep scripts, recordings, and outputs in the user's project.

## Start here

- For script editing alone, use step 5. Read it aloud when a voiced draft is unavailable.
- For a voiceover from an existing script, run steps 1–6. Keep the wording unless the user requests edits or approves specific changes.
- Use the four review points below for a full production. If the user asks to skip approvals, still listen for errors in step 4 and measure loudness in step 6.
- Check the setup with `python tools/doctor.py`. The repository's local cloning and alignment workflow was tested with MLX on Apple silicon. Ask about the audience, format, target runtime, script, or recording access only when that information matters and is missing.

## Workflow

1. Record five seconds of room tone, then capture clean speech. Measure the noise floor and keep the original recordings. [Recording and prep](docs/01_recording-and-prep.md)
2. Record several English delivery styles with the same setup. Keep a separate set of real clips for comparison. Use the same unheard script for every audition candidate. [Reference recordings](docs/02_reference-recordings.md)
   - **Review 1.** Let the speaker choose a voice in a blind audition. Save the decision in `picks.json`. [Blind audition](tools/audition/README.md)
3. Choose the engine before writing for delivery. Use Fish Audio Drama 3 for inline performance cues via Drama Studio on Apple silicon. Start with one short take to check the local setup, then increase takes for difficult lines. Use the standard cloning guide for Qwen and the other local models. [Voice cloning](docs/03_voice-cloning.md) · [Drama 3 setup and performance scripts](docs/03_drama-studio.md)
4. Check the words and pronunciations first, then speaker resemblance and continuity with neighboring lines. Keep all takes and save the selected clips in `vo/lines/`. [Take selection](docs/04_take-selection.md)
   - **Review 2.** Share a 30–60 second sample from the actual script to confirm the voice and delivery.
5. Listen to the voiced draft. Edit the lines that are hard to follow or sound unlike the speaker. Render the changed lines and check their neighbors. [English script editing](docs/05_script-editing.md)
   - **Review 3.** Share the revised wording and the corresponding audio when the script has changed.
6. Adjust tempo, set pauses by meaning, match loudness across clips, and check the assembled narration. [Post-production](docs/06_post-production.md)
7. Apply effects to specific clips when the project calls for them. [Voice effects](docs/07_voice-effects.md)
   - **Review 4.** Deliver the final WAV and a short report with duration, loudness, peak level, and any lines flagged during review.

## Project layout

```text
script.txt     One sentence per line, optionally followed by | and pause seconds
ref/raw/       Original recordings
ref/           Clean references, comparison clips, and audition rounds
vo/takes/      Generated takes
vo/lines/      Selected takes and metadata
vo/narration.wav
```
