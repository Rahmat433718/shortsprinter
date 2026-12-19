---
name: shortsprinter
description: Generate vertical short videos from a topic (script, voice-over, subtitles, 1080x1920 MP4). Use when the user wants an AI-generated TikTok/Short/Reel, faceless channel video, or topic-to-video automation.
---

# ShortsPrinter

```bash
pip install edge-tts
python3 shortsprinter.py "Why the ocean is blue"
OPENAI_API_KEY=... python3 shortsprinter.py "Space facts" --llm
python3 shortsprinter.py "My topic" --script script.txt --bg gameplay.mp4
```

Output: 1080x1920 MP4 with voice-over and burned-in subtitles.
