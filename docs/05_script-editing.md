# Step 5. Edit the script for spoken English

An English voiceover should make sense on the first listen and sound like something this speaker would say. Listen to the first voiced draft without reading along. Mark the moment you lose track of an idea, hear a stumble, or notice a shift into a voice the speaker wouldn't use.

## Start with the speaker

Ask for a short unscripted explanation or use the free-talk clip from the recording session. Listen for how the speaker starts an explanation, connects ideas, and reacts to a result. Keep expressions and contractions they actually use. Trim fillers, false starts, and repeated qualifiers when they obscure the point. Match the project's tone and the speaker's English variety, including their pronunciation of names and technical terms.

For a longer explainer, tell listeners what they'll learn near the start. Give each section a job and use transitions that describe what happens next. Anchor abstract claims in a specific result, comparison, or demo. Lead into a demo with what to listen or look for. Short formats may need only a concrete opening and a clean handoff.

## Edit for breath, stress, and meaning

- Put the actor and action early. Change “A comparison of the four variants was performed” to “I listened to all four takes” when that is what happened.
- Give each breath group one main idea. A clause that needs a second breath or buries its main verb is a candidate for a split. Use a short sentence where the listener needs a moment, and longer sentences where the thought flows naturally.
- Place the word you want stressed where it can carry the point. “I kept the second take. It sounds like me.” gives the result its own beat. If the emphasis still lands in the wrong place, try a different take or simplify the wording around it.
- Use contractions where the speaker would use them. “We'll listen to the samples first” works for a casual walkthrough. “Do not share the reference recording” can suit a formal instruction where the extra stress matters.
- Use words the speaker can say at speed. “We used the same mic for every take” gives the listener an action to follow. Keep terms the audience needs, and explain an unfamiliar term where it first matters.
- Replace stock openings and empty transitions with details. Read repeated sentence openings and evenly spaced lists aloud. Keep rhythm that serves the content, such as a deliberate parallel list.
- Give important numbers breathing room. Keep the figure exact in speech when precision matters. Where several numbers form a comparison, make their relationship clear and give the graphic or captions room to carry the detail.

## Example edits

- “In today's rapidly evolving world of voice cloning, it is important to consider the recording environment.” → “Listen to this take. You can hear the fan under every word.”
- “After implementing normalization across all of the samples, we proceeded to evaluate the results.” → “I matched the playback levels. Then I listened to each version again.”
- “The first sample demonstrated superior intelligibility, while the second sample exhibited a greater degree of speaker similarity.” → “I could make out every word in the first take. The second one sounded more like me.”
- “We achieved a significant improvement in processing time.” → “The export took two minutes. The last one took five.” Use those numbers only if the test supports them.

## Write what the model should say

Use `{spoken form=>caption}` only where the desired pronunciation differs from the displayed text. Confirm the intended reading with the speaker when a name, acronym, date, or number has more than one plausible reading. Use the person's usual phrasing, such as “four four three” for a port or “four hundred and forty-three” for a total.

```text
[Blind audition]
I rendered four takes and matched their playback levels. | 0.45
The first take sounded fine on its own. | 0.4
Then I heard the second one. | 0.55
@gap 3 sample
I checked the export with {F F M peg=>FFmpeg}. | 0.4
The room tone came in at {minus fifty-two dee bee eff ess=>-52 dBFS}. | 0.55
```

Use punctuation to help the voice group words. To create a clear pause between thoughts, split the line and set the sentence gap with `| <seconds>`. Use `@gap <seconds> <name>` for a demo or other planned space. Verify tricky readings by listening, even when the speech recognizer returns the expected spelling.

## Write performance cues for Drama 3

On Drama 3, keep spoken interjections such as “Well,” “Oh,” or “Wait” where the speaker would naturally use them. Add a short cue such as `[surprised] Wait, did you hear that?` when a line needs a change in delivery. Use `<whisper>…</whisper>` to direct a specific span. Include the spoken words and the direction on the same line. Run the linter and timeline with `--engine drama3` for a script with these cues. [Drama 3 performance scripts](03_drama-studio.md)

## Check and rerender

```bash
python tools/lint_script.py script.txt --lang en --wpm 155
```

The linter estimates runtime from the spoken form, including written pauses and gaps. It flags unusually long unbroken phrases and a short list of stock phrases for review. Set `--wpm` from a representative read when you have one. Adjust `--max-breath` for the project or pass `--tics 'you know,I mean'` to count expressions you want to review. Use a read-aloud pass to judge breath, emphasis, and voice.

If a single take stumbles on a clear line, audition another take. If several takes stumble in the same place, try shortening the phrase, moving the stress, or spelling out the pronunciation. A delivery problem across the whole section calls for a different reference or a short multi-sentence test.

Generate the edited script into the same output directory with the same voice settings. The cache reuses unchanged spoken lines. A caption-only or pause-only edit can reuse the audio. Listen to each edit in context and rebuild the timed narration from the current script. Share a review copy with the changed lines before finishing.
