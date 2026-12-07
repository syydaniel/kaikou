# Blind audition

Compare takes of the same English passage with candidate names hidden and playback levels matched. Use a passage the speaker has never read. For a first round, try three to six WAVs from different reference styles or model settings. A held-out recording gives the speaker a real voice to compare against.

## Set up a round

```bash
python tools/audition/make_round.py ref/audition/round1 --text audition.txt \
  S1__qwen__base=vo-try/explaining \
  S2__qwen__base=vo-try/conversational.wav \
  --real ref/raw/V_1.wav
python tools/audition/server.py ref/audition/round1
```

An entry can be a WAV file or a `voice.py` output directory. The latter uses the selected clips under `lines/`. Use `reference__model__variant` names to show those fields after reveal. A directory of WAV files can also be served directly. Files whose names start with a dot or underscore are excluded as candidates. `make_round.py` requires `--force` to replace an existing candidate of the same name.

Open `http://127.0.0.1:8766`. Use **1–9** to play candidates, **Space** to pause or resume, and **0** to hear the real recording. Click a waveform to seek. Score resemblance and naturalness separately, add notes for anything you hear, and choose the strongest overall take with **Choose this take**. The page reveals the names and saves the choice to `picks.json`.

[Blind round preview](screenshot_before.png) · [Results preview](screenshot_after.png)

## Run a follow-up

Keep the previous winner as a control and change one thing at a time. Try a fresh take with the same settings, a slightly different temperature, a faster prompt with `--ref-tempo 1.05`, or a cleaner reference. Use a fresh output directory for a new generation so the existing selection cache does not supply the previous clip.

**Shuffle and listen again** hides identities and changes the order for the same round. The next saved result moves the old `picks.json` to `picks.prev.json`. Save the winning Qwen settings with `voice.py --save-voice` as shown in the cloning guide. [Voice cloning](../../docs/03_voice-cloning.md)

## Options and output

- `make_round.py --text` accepts a script path or text. It writes `text.txt`, candidate WAVs, and `sources.json`. `--real` adds `_real.wav`.
- Both commands accept `--lufs` for the target playback level (default -23 LUFS) and `--no-trim` to retain the original leading and trailing silence. The playback server also accepts `--no-level` and `--port`.
- The server keeps the shuffle seed in `seed.json` so refreshing preserves each candidate number. `picks.json` records the selected ID, playback order, scores, and notes.
- The service listens on loopback. The server adjusts files for playback in memory. The original recordings and source takes stay in their project folders.
