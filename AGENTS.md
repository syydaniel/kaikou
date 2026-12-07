# English-TTS

English-TTS is a skill for AI coding assistants that uses open-source voice models to produce natural-sounding narration.

- Start with `SKILL.md` and read the relevant step under `docs/`.
- Resolve `tools/` and `docs/` paths relative to the directory containing `SKILL.md`.
- To install for Claude Code, put the skill under `~/.claude/skills/english-tts/` or the project's `.claude/skills/english-tts/`. For another assistant, use its skill directory with the same name. The original installation was tested with Claude Code.
- After installing, run `pip install -r tools/requirements.txt` and `python tools/doctor.py` from the skill directory.
- Before cloning someone else's voice, confirm that the user has their consent.
