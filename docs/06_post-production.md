# Step 6. Finish the narration

Start from the approved takes. If the whole read needs a small tempo change, use `tempo.py` to preserve pitch. Use a fresh destination when trying a revised set of source takes because tempo results are cached by spoken text and tempo.

```bash
python tools/tempo.py vo vo/fast --tempo 1.07
python tools/timeline.py script.txt vo/fast vo/fast/align.json
python tools/pace.py vo/fast vo/paced --report vo/pacing.tsv
python tools/timeline.py script.txt vo/paced vo/timeline.json \
  --wav vo/narration.wav --speech-gap
```

For Drama 3 scripts with performance cues, pass `--engine drama3` to both timeline commands.

Use `vo` in place of `vo/fast` in the alignment and pacing commands when the original tempo works. Align the source clips before running `pace.py` so it can locate existing pauses using word timings. It trims edges and uses short fades. With `--speech-gap`, the timeline treats `| 0.4` as 0.4 seconds from the end of speech to the next onset, allowing for silence already in the clips.

Set gaps according to meaning. Try roughly 0.35–0.45 seconds for closely related sentences, 0.5–0.65 seconds for a section break, and a longer beat when a reveal or demo needs space. Play the transition and adjust by ear. Split a line in the script to add a deliberate break within continuous speech.

Listen to sentence ends for lost consonants and breath tails. A drop from -12 dB to -40 dB in under 40 ms is a cue to check for a cut-off. Audition another take if the model ended early. Keep speech and its ending intact during trimming.

## Level and deliver

- Measure the selected lines and apply gain to tame distracting jumps while preserving intentional emphasis. The original workflow used -23.5 LUFS per clip as a starting point and reviewed adjacent lines for jumps above about 0.5 LU.
- Apply light compression, de-essing, or tonal adjustment only where listening calls for it. Keep the narration dry unless the scene calls for an effect.
- If the project uses music, lower it under speech and during sound comparisons. Set the loudness target on the finished mix.
- Measure integrated loudness and true peak with your audio meter or FFmpeg loudness filters. Follow the delivery spec. For a web-video draft without one, the original workflow targeted about -14 LUFS and a maximum of -1.5 dBTP.
- Play the assembled WAV through. Report its duration, integrated loudness, true peak, and any remaining pronunciation or edit notes.
