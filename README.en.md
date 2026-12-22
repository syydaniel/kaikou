# Kaikou 开口

Record voice-overs with a clone of your own voice, and get them close to how you actually talk.

Open-source voice cloning is good now, but the same person using the same model can still get very different results. Most of the difference comes from outside the model: the room you recorded in, how you spoke in the reference clip, which take you kept, how the script reads aloud, and how the audio was finished.

Kaikou is a skill for AI coding assistants (Claude Code, Codex and others). It takes you through these steps:

1. Record. Start with 5 seconds of room tone to measure the noise floor. If the reference clip has echo, remove it first.
2. Record a reference for each kind of delivery: explaining, chatting, storytelling, English mixed with numbers, an energetic opener. Use the one that fits the content.
3. Clone. Three open-source models that allow commercial use (Qwen3-TTS, VoxCPM1.5, LongCat-AudioDiT) run on your machine. None of them has an emotion switch. Each sentence gets four takes.
4. Pick takes. Another AI listens back and checks for misread words, then for how much it sounds like you, then for how well it fits the lines around it.
5. Fix the script. Listen to the draft and rewrite the lines that sound machine-written. These rules are mainly for Chinese: finish your sentences, prefer two-character words, vary the length, and go easy on particles, catchphrases and idioms.
6. Finish the audio. Change speed without changing pitch, reset the pauses by meaning, match loudness line by line, and keep other processing light.
7. Add a voice effect if you need one: canyon echo, old tape recorder, underwater.

If you only want to edit the script, [Renwei](https://github.com/syydaniel/renwei) is enough.

## Install

Give the repository URL to your AI assistant and ask it to install the skill, or:

```bash
git clone https://github.com/syydaniel/kaikou ~/.claude/skills/kaikou
pip install -r ~/.claude/skills/kaikou/tools/requirements.txt
python ~/.claude/skills/kaikou/tools/doctor.py
```

## Requirements

An Apple-silicon Mac (models run locally via mlx-audio; `tools/doctor.py` lists alternatives for other platforms), about 20 minutes of recording, no paid APIs.

## Licence

MIT. Model licences: Qwen3-TTS and VoxCPM are Apache-2.0, LongCat-AudioDiT is MIT. Check their latest terms before use. Get consent before cloning anyone else's voice.
