# English-TTS

English-TTS is a skill for AI coding assistants that produces English voiceovers with local voice cloning. It covers reference recording, blind auditions, take selection, script editing, and audio finishing.

1. Record room tone and clean English references for the delivery your project needs.
2. Compare voices on a script the speaker has never read, with candidate names hidden and playback levels matched.
3. Generate takes locally and check for missed words, mispronunciations, and changes in voice between lines.
4. Edit the voiced draft for spoken English and regenerate the changed lines.
5. Set pauses, match levels, and export a finished WAV. Apply effects such as canyon echo, tape, or underwater voice where needed.

[Skill entry point](SKILL.md) · [English script editing guide](docs/05_script-editing.md) · [Fish Audio Drama 3 on Apple silicon](docs/03_drama-studio.md)

## Install

Give the repository to your assistant and ask it to install English-TTS, or run these commands from the repository root to install it for Claude Code.

```bash
english_tts_dir=~/.claude/skills/english-tts
mkdir -p "$english_tts_dir"
cp -R SKILL.md AGENTS.md LICENSE agents docs tools "$english_tts_dir/"
pip install -r "$english_tts_dir/tools/requirements.txt"
python "$english_tts_dir/tools/doctor.py"
```

For another assistant, copy the skill into its skills directory as `english-tts`. Try asking, “Use $english-tts to narrate this explainer in my voice.”

Local cloning and alignment were tested on Apple-silicon Macs with MLX. The first run downloads model weights. The bundled English recording session takes about 15 minutes, including retakes. Mandarin voice generation and script checks are available with `--lang zh`, and the recorder includes `tools/recorder/list_zh.json`.

## Related workflow

English-TTS produces the narration. Kazi can use the finished narration and word timings to sync animation. [Kazi repository](https://github.com/syydaniel/kazi)

## License

English-TTS is MIT-licensed. Each model has its own license. Confirm that you have the speaker's consent before cloning someone else's voice. [English-TTS license](LICENSE)
