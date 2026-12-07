# Step 3. Generate cloned takes

For Fish Audio Drama 3, use the native Drama Studio backend with `voice.py --engine drama3`. Choose it before drafting if you want to direct individual lines with performance cues. [Drama 3 setup and performance scripts](03_drama-studio.md)

Use Qwen3-TTS Base through `tools/voice.py`. It handles English generation, Whisper review, saved voice settings, and reuse of finished lines whose spoken text stays the same. The bundled runner uses MLX on Apple silicon. See the environment check for setup.

```bash
python tools/voice.py script.txt vo --lang en --ref ref/explaining/ref.wav \
  --takes 4 --like ref/raw/V_1.wav ref/raw/V_2.wav ref/raw/V_3.wav
```

Keep `ref.txt` next to `ref.wav` with the exact words spoken. Use an English reference in the accent and delivery you want to hear. Use `--like` with held-out clips in the same language. The Qwen runner uses its own speaker encoder for this signal.

## Generate by sentence or by short passage

Start with one sentence per line and four takes per sentence. This makes it easy to replace a line and set its gap at assembly. For English passages that sound disconnected across takes, audition `--chunk-words 60` in a separate output directory. It groups adjacent lines within a section and splits the resulting audio at word-aligned boundaries. In chunk mode, `--only 2,5` selects groups containing those lines.

After an edit, rerun into the same directory to reuse unchanged audio. To audition fresh takes of unchanged wording, use a new output directory so the cache does not return the last selection. Keep the original takes until the final listen.

Save the winning Qwen settings as a voice bundle for use on later scripts.

```bash
python tools/voice.py script.txt vo --lang en --ref ref/explaining/ref.wav \
  --save-voice voices/narrator
python tools/voice.py next-script.txt vo-next --voice voices/narrator
```

Use `--rate` only when you have a target speech rate measured in syllables per second, excluding pauses. The generation scorer uses it as a preference. `--fit-rate` applies a bounded tempo adjustment to the selected English takes. `--ref-tempo` changes the prompt recording's tempo before synthesis.

## Compare other local models

The original MLX experiments used the following model conversions. Use the same unheard audition text and verify English pronunciation on your own material. The repository's Mandarin smoke tests do not establish English rankings.

- `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16`. Use a 24 kHz reference with a clean ending. The Python generation call takes `lang_code="english"`.
- `mlx-community/VoxCPM1.5`. Use a 44.1 kHz reference, with about 0.05 seconds of trailing room tone and a short fade. Check for runaway silence and trim leading dead air. The Mandarin tokenizer workaround from the original experiments applies to Mandarin text.
- `mlx-community/LongCat-AudioDiT-1B-bf16`. Use a 24 kHz reference with a -6 dBFS peak. The repository's experiments used the Python interface with `guidance_method="apg"`, `cfg_strength=4.0`, `steps=16`, and a seed.

For models other than Qwen, call the model directly and save each take as a WAV file. With `mlx-audio==0.6.5`, the original adapters used a resampled mono MLX array for `ref_audio` and an exact transcript for `ref_text`.

```python
import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model

# reference is a mono float waveform at the model's sample rate.
model = load_model("mlx-community/LongCat-AudioDiT-1B-bf16")
parts = model.generate(
    text=text,
    ref_audio=mx.array(reference),
    ref_text=reference_transcript,
    guidance_method="apg",
    cfg_strength=4.0,
    steps=16,
    seed=3,
)
waveform = np.concatenate([
    np.asarray(part.audio, dtype=np.float32).reshape(-1) for part in parts
])
```

For VoxCPM1.5, load its model ID and pass `inference_timesteps=10` and `cfg_value=2.0` in place of the LongCat options. Bound the generation length with `max_tokens`. Check each take for missing words and long silence before assembling an audition. Convert selected clips to mono 24 kHz WAV for the bundled timeline tool. Once model files are cached locally, you can set `HF_HUB_OFFLINE=1` to avoid repeated hub checks.

Use [the audition tool](../tools/audition/README.md) for model comparisons. Record the model, reference, and settings when you choose a winner.
