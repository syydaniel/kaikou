# Fish Audio Drama 3 in Drama Studio

Use this engine when the script needs changes in delivery within a line, audible reactions, or sound cues. English-TTS sends each performance prompt to Drama Studio's local API and keeps the spoken wording for Whisper review and caption timing.

## Set up on this Mac

The Apple M5 Pro Mac has 64 GB of unified memory, macOS 27.2.1, and about 308 GiB of available disk space at setup check. Use Drama Studio's own `fishaudio/drama-3` installation with the native Metal engine and Core ML codec. The upstream recommendation is 64 GB or more and about 49 GB of free disk space. Its published hardware test used a 128 GB M3 Max, so use a single short take to check throughput on this machine before a full batch. [Drama Studio setup](https://github.com/maralski/drama-studio/tree/v3.1.0#install)

1. Install the Apple-silicon Drama Studio app from its release page. Choose **Drama 3** during setup. Read and accept the Fish Audio license in the app if you agree, then let it download the pinned model weights and codec and tune the GPU kernels. [Drama Studio releases](https://github.com/maralski/drama-studio/releases)
2. Start the local API from the menu bar and leave Drama Studio open. The default port is 8780. English-TTS reads the bearer token from Drama Studio's `api-token` file in its application data directory. If the app was started with a custom `DRAMA_STUDIO_HOME`, set the same environment variable for English-TTS. Pass `--drama-port` when using another port. [Local API](https://github.com/maralski/drama-studio/tree/v3.1.0#agents-and-programs)
3. Prepare a clean reference with an exact sibling transcript. Keep its performance close to the baseline you want. Save the strongest reaction or change of delivery for the line where it belongs.

```bash
curl --fail --silent --show-error http://127.0.0.1:8780/v1/health
python tools/voice.py script.txt vo-drama3-smoke --engine drama3 --lang en \
  --ref ref/explaining/ref.wav --only 1 --takes 1 --expressiveness 0.5
```

Check the first WAV, then generate into `vo-drama3` without `--only 1` and set the number of takes for the full pass. For an A/B test of expressiveness, keep the reference and words fixed and generate into separate output folders. At `0.5`, Drama Studio uses the vendor's sampling settings. Adjust it within `0–1` and listen for clarity and resemblance. Exact delivery still varies between takes.

## Write for a performance

Write the words the speaker should actually say. Keep an interjection such as “Well,” “Oh,” or “Wait” where it serves a turn in the thought and fits the speaker. A hesitation such as “I, uh, left the mic on” can work when the stumble is part of the delivery. Say these words plainly in the script so the caption and word check include them.

Add a short `[bracket cue]` where a delivery changes. A mood cue can shape what follows. A cue such as `[sigh]` can add an audible reaction. Use paired tags such as `<whisper>…</whisper>` for a defined span. Keep each tag pair within one script line. Reserve a bracketed line by itself for a section heading. Put a nonverbal cue on the same line as its related speech. [Drama 3 voice directions](https://drama3.app/zh/drama-3-voice-directions)

```text
[Opening]
[curious] Wait, did you hear that? | 0.45
Well, [sigh] I'd left the fan on the whole time. | 0.5
[relieved] Oh, there it is. I can hear the difference now. | 0.45
<whisper>Listen to the room before I start talking.</whisper> | 0.5
```

Give each cue a clear purpose. Leave ordinary sentences unmarked and use cues at changes in intent, energy, or volume. Start with one cue on the affected line. Listen to both versions of a line when a cue changes the character of the voice. Keep the direction that sounds like something the speaker would do.

A cue edit changes the generated take even if the spoken words are identical. English-TTS includes the performance prompt, model snapshot, and expressiveness in cache matching. A caption-only edit that preserves the prompt can reuse audio. To keep a settled reference and expressiveness, add `--save-voice voices/drama-narrator` and reuse it with `--voice voices/drama-narrator` on another script.

## Review and assemble

```bash
python tools/lint_script.py script.txt --engine drama3
python tools/timeline.py script.txt vo-drama3 vo-drama3/align.json --engine drama3
python tools/pace.py vo-drama3 vo-drama3/paced
python tools/timeline.py script.txt vo-drama3/paced vo-drama3/timeline.json \
  --engine drama3 --wav vo-drama3/narration.wav --speech-gap
```

The API returns WAV audio and English-TTS converts it to mono 24 kHz for the existing timeline. The word check and captions use the cue-free wording, including any spoken interjections. Listen to sighs, laughter, and whispered phrases in context to catch weak effects, excess silence, or clipped reactions.

Label blind audition entries as `S1__drama3__base` or `S1__drama3__expressive`. Use the same spoken words for each candidate and compare against a held-out recording. [Blind audition](../tools/audition/README.md)
