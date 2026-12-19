# ShortsPrinter

Generate a vertical short video (1080x1920) from a topic — script, voice-over, subtitles and render in one command. Free and open source.

```
Topic -> script -> voice-over -> subtitles -> MP4 ready for TikTok / Shorts / Reels
```

## Quick start

```bash
pip install edge-tts
python3 shortsprinter.py "Why the ocean is blue"
```

That gives you `short.mp4` with a spoken script, burned-in subtitles and an animated background.

## Better scripts with an LLM

Any OpenAI-compatible API works (OpenAI, OpenRouter, local servers):

```bash
export OPENAI_API_KEY=your_key
python3 shortsprinter.py "5 money habits that actually work" --llm
```

Or bring your own script:

```bash
python3 shortsprinter.py "My topic" --script script.txt --bg gameplay.mp4
```

## Options

| Flag | Default | Meaning |
|---|---|---|
| `--llm` | off | Write the script with an LLM API |
| `--script` | — | Use a script text file |
| `--voice` | `en-US-ChristopherNeural` | edge-tts voice name |
| `--bg` | gradient | Background video (loops, muted) |
| `-o, --output` | `short.mp4` | Output file |

Environment: `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`.

## Requirements

- Python 3.10+, ffmpeg on PATH, `pip install edge-tts`

## Agent skill

Includes `SKILL.md` — Claude Code / Codex agents can generate shorts for you.

## License

MIT
