# Step 4. Select and review takes

Apply these checks in order.

1. **Words and pronunciation.** Compare Whisper's transcript with the spoken text in the script. `voice.py` reports a normalized text-similarity ratio. Review substitutions, omissions, repetitions, clipped endings, changed numbers, and names that might have been pronounced incorrectly. Whisper may output the expected spelling even when it heard an incorrect pronunciation. Listen to proper nouns, acronyms, and words such as “record” when stress changes the meaning.
2. **Resemblance.** Compare the selected takes with real English recordings held out of the reference. Use speaker similarity to surface obvious misses. Use the blind audition to judge accent, tone, and delivery where scores are close. If you use a separate speaker verification model, compare all candidates against the same held-out clips.
3. **Continuity.** Play the previous, current, and next line together. Listen for abrupt pitch or pace shifts and shifts in room sound. Use median pitch as a cue to review outliers. Keep a change in pitch that serves the performance.

The CLI stores all generated WAVs in `vo/takes/` and the automatic selection plus metadata in `vo/lines/`. If you choose another take by ear, keep the WAV, metadata, and cached selection in sync so a rerun preserves the edit. If every take fails at the same spot, revise the pronunciation or try another reference on that section.

Share 30–60 seconds of the actual narration before producing the rest of the piece. Include a transition or a name that needs particular attention.
