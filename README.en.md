# Kaikou 开口

Voice-overs in your own cloned voice.

My first attempt was ten seconds recorded on a phone, a script straight from an AI, one take, done. It sounded exactly like that.

I never changed the model after that. What changed was everything around it, and that is what this skill walks your assistant (Claude Code, Codex) through. A few things I only learned by getting them wrong:

- The clone copies whatever is in the reference: the air conditioner, the echo, the phone's own noise reduction. Record five seconds of silence first and see if the room is usable.
- I assumed an explainer needed the "explaining" reference. In a blind listen, the chatty one won.
- Out of four takes of a line, one or two are usable. The model doesn't know when it misreads a word, so a second model transcribes every take and compares it with the script.
- If the voice already sounds like you and the line still sounds like AI, it's the script. For that part alone, [Renwei](https://github.com/syydaniel/renwei) is enough.
- Leave the ends of sentences alone. I once trimmed them too tight and every last word sounded cut in half.

It uses Qwen3-TTS, VoxCPM1.5 and LongCat-AudioDiT, all open source, all fine for commercial use, all running on your own machine. There are also three voice effects, canyon echo, old tape recorder and underwater.

The script-editing rules are written for Chinese.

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
