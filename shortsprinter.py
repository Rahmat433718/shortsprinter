#!/usr/bin/env python3
"""ShortsPrinter: generate a vertical short video from a topic.

Topic -> script (any OpenAI-compatible LLM API, or built-in template)
      -> voice-over (edge-tts, free) -> subtitles -> 1080x1920 MP4 (ffmpeg)

Examples:
  python3 shortsprinter.py "Why the ocean is blue"
  python3 shortsprinter.py "5 money habits" --script my-script.txt
  OPENAI_API_KEY=... python3 shortsprinter.py "Space facts" --llm
"""
import argparse, json, os, subprocess, sys, textwrap, urllib.request
from pathlib import Path

def template_script(topic):
    return (f"Did you know this about {topic}? "
            f"Most people never think about {topic} until it affects them. "
            f"Here is the part nobody tells you. "
            f"Small changes, done every day, beat big plans done once. "
            f"Start today, and follow for more.")

def llm_script(topic):
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        sys.exit("Set OPENAI_API_KEY or drop --llm to use the template script")
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    body = json.dumps({"model": model, "messages": [
        {"role": "system", "content": "Write a 60-80 word spoken script for a vertical short video. Hook in first sentence. Plain text only."},
        {"role": "user", "content": f"Topic: {topic}"}]}).encode()
    req = urllib.request.Request(base + "/chat/completions", data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())["choices"][0]["message"]["content"].strip()

def make_voice(script, out_mp3, voice):
    try:
        import edge_tts, asyncio
    except ImportError:
        sys.exit("Install voice engine: pip install edge-tts")
    asyncio.run(edge_tts.Communicate(script, voice).save(str(out_mp3)))

def probe_duration(path):
    out = subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration","-of","csv=p=0",str(path)]).decode().strip()
    return float(out)

def make_srt(script, duration, out_srt):
    words = script.split()
    chunks = [" ".join(words[i:i+6]) for i in range(0, len(words), 6)]
    step = duration / max(len(chunks), 1)
    def ts(s):
        h, m = int(s//3600), int(s%3600//60); sec = s % 60
        return f"{h:02d}:{m:02d}:{sec:06.3f}".replace(".", ",")
    lines = []
    for i, c in enumerate(chunks):
        lines += [str(i+1), f"{ts(i*step)} --> {ts((i+1)*step)}", c, ""]
    Path(out_srt).write_text("\n".join(lines))

def render(topic, voice_mp3, srt, out_mp4, bg_video=None):
    dur = probe_duration(voice_mp3)
    title = topic[:60]
    for ch in "\\':%[],;=":
        title = title.replace(ch, "\\" + ch)
    if bg_video:
        inputs = ["-stream_loop","-1","-i",bg_video,"-i",str(voice_mp3)]
        base = "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[bg]"
    else:
        inputs = ["-f","lavfi","-i",f"gradients=s=1080x1920:c0=0x0f2027:c1=0x2c5364:speed=0.01:d={dur}","-i",str(voice_mp3)]
        base = "[0:v]setsar=1[bg]"
    fc = (base + f";[bg]drawtext=text='{title}':fontcolor=white:fontsize=64:"
          f"x=(w-text_w)/2:y=180:box=1:boxcolor=black@0.45:boxborderw=24,"
          f"subtitles={srt}:force_style='FontSize=20,Bold=1,PrimaryColour=&HFFFFFF,"
          f"OutlineColour=&H000000,Outline=2,Alignment=2,MarginV=220'[v]")
    cmd = ["ffmpeg","-y",*inputs,"-t",str(dur),"-filter_complex",fc,
           "-map","[v]","-map","1:a","-c:v","libx264","-preset","veryfast",
           "-crf","20","-c:a","aac","-movflags","+faststart",str(out_mp4)]
    subprocess.check_call(cmd)

def main():
    p = argparse.ArgumentParser(description="Generate a vertical short from a topic.")
    p.add_argument("topic")
    p.add_argument("--script", help="Use this script file instead of generating")
    p.add_argument("--llm", action="store_true", help="Write script with an LLM API")
    p.add_argument("--voice", default="en-US-ChristopherNeural")
    p.add_argument("--bg", help="Background video file (loops, muted)")
    p.add_argument("--voice-file", help="Use this voice-over audio file instead of TTS")
    p.add_argument("-o","--output", default="short.mp4")
    a = p.parse_args()
    script = Path(a.script).read_text().strip() if a.script else (
        llm_script(a.topic) if a.llm else template_script(a.topic))
    if not script:
        sys.exit("Script is empty - give a topic or a non-empty --script file")
    import shutil as _sh
    if not _sh.which("ffmpeg") or not _sh.which("ffprobe"):
        sys.exit("ffmpeg/ffprobe not found. Install ffmpeg first: https://ffmpeg.org/download.html")
    print("Script:", script)
    work = Path("work"); work.mkdir(exist_ok=True)
    if a.voice_file:
        import shutil; shutil.copy(a.voice_file, work/"voice.mp3")
    else:
        make_voice(script, work/"voice.mp3", a.voice)
    make_srt(script, probe_duration(work/"voice.mp3"), work/"subs.srt")
    render(a.topic, work/"voice.mp3", work/"subs.srt", a.output, a.bg)
    print("Done:", a.output)

if __name__ == "__main__":
    main()
