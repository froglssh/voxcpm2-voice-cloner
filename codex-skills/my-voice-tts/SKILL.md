---
name: my-voice-tts
description: Use when the user asks to generate speech or a WAV audio file with a locally recorded VoxCPM2 cloned voice, including prompts like "用我的聲音產生以下文字", "用某某人的聲音說", or "用我的聲音朗讀".
---

# My Voice TTS

Use this skill to turn user-provided text into a WAV file with the local VoxCPM2 Voice Cloner project.

## Workflow

1. Confirm the user provided text to speak. If not, ask for it.
2. Use the requested voice name when specified; otherwise use the first available voice in `voices/`.
3. Locate the VoxCPM2 project directory:
   - Prefer `VOXCPM_PROJECT_DIR` when provided.
   - Otherwise use the current working directory if it contains `clone.py`.
   - Otherwise ask the user for the local project path.
4. Run `scripts/generate_voice.sh` with text, voice, and an output WAV path.
5. Return the generated WAV path.

## Command

```bash
VOXCPM_PROJECT_DIR=/path/to/voxcpm2-voice-cloner \
scripts/generate_voice.sh "要朗讀的文字" "聲音姓名" "output/result.wav"
```

## Notes

- Only generate voices the user owns or has permission to use.
- CPU generation is slow; keep test prompts short unless the user asks for long audio.
- `voices/` and `output/` are private local data and should not be committed.
