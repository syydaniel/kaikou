# Step 7. Add voice effects

Start from a clean voice clip. Run the preset on the section that needs the effect and listen in context.

```bash
python tools/fx.py canyon vo/lines/L012.wav vo/fx/canyon.wav
python tools/fx.py tape vo/lines/L012.wav vo/fx/tape.wav
python tools/fx.py water vo/lines/L012.wav vo/fx/underwater.wav
python tools/fx.py all vo/lines/L012.wav vo/fx
```

- **Canyon.** A dark reverb tail and spaced echoes. Leave room for the delayed words before the next line.
- **Tape.** A narrow frequency band, soft saturation, speed fluctuations, and quiet hiss. Check consonants on small speakers.
- **Underwater.** Low-pass filtering, a slow wobble, bubbles, and short reverb. Check whether the words remain clear enough for the scene.

The presets in `tools/fx.py` generate their own effects with NumPy and SciPy. They use a repeatable seed and match output level to the source. Recheck the affected transitions and peaks once the clip is in the mix.
