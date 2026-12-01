#!/usr/bin/env python3
"""Build a vertical promo video from a script, with zoom and fades.

Requirements: ffmpeg, pango-view (for correct text shaping) and a font
for the script language (such as Noto Sans Bengali for Bengali).
Pillow is used for insets.

Input: segments.json, a list of segments:
    {
      "voice": "spoken text for this segment, in the script language",
      "onscreen": ["line 1", "line 2"],
      "bg": "path/to/background.jpg",
      "inset": "path/to/product-image.jpg",        # optional
      "inset_y": 420                               # optional
    }
    Segment durations follow the length of each segment's voice text,
    so the picture changes when the subject changes.

Voice: one mp3 per segment (voice_01.mp3, voice_02.mp3, ...) in
--voice-dir, in segment order, OR one --voice file for the whole video
(then durations still follow the voice-text lengths).

Usage:
    python3 scripts/build_promo_video.py \\
        --segments segments.json --voice-dir ./voice --out promo.mp4
    python3 scripts/build_promo_video.py \\
        --segments segments.json --voice voice.mp3 --out promo.mp4
"""
import argparse
import json
import os
import subprocess
import sys

ENV = {**os.environ, "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8"}
FADE = 0.5


def run(cmd, label):
    r = subprocess.run(cmd, capture_output=True, text=True, env=ENV)
    if r.returncode != 0:
        print(f"{label} FAILED")
        print(r.stderr[-1000:])
        sys.exit(1)


def probe_duration(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path]).decode().strip()
    return float(out)


def render_text(lines, out, fontsize=62):
    with open("/tmp/bundle_text.txt", "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    run(["pango-view", "-q", "--pixels", f"--font=Noto Sans Bengali Bold {fontsize}",
         "--width=940", "--align=center", "--foreground=white",
         "--background=transparent", "-o", out, "/tmp/bundle_text.txt"],
        f"text {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--segments", required=True)
    ap.add_argument("--voice-dir")
    ap.add_argument("--voice")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    segments = json.load(open(args.segments, encoding="utf-8"))
    work = os.path.join(os.path.dirname(os.path.abspath(args.out)), "_clips")
    os.makedirs(work, exist_ok=True)

    if args.voice:
        voice_total = probe_duration(args.voice)
    else:
        voices = [os.path.join(args.voice_dir, f"voice_{i + 1:02d}.mp3")
                  for i in range(len(segments))]
        voice_total = sum(probe_duration(v) for v in voices)

    chars = [len(s["voice"]) for s in segments]
    total = sum(chars)
    seg_sum = voice_total + 1.5 + (len(segments) - 1) * FADE
    durs = [round(c / total * seg_sum, 2) for c in chars]
    durs[-1] = round(seg_sum - sum(durs[:-1]), 2)
    final_dur = round(sum(durs) - (len(segments) - 1) * FADE, 2)

    # Dark bar behind the on-screen text, so it stays readable.
    from PIL import Image
    bar = os.path.join(work, "bar.png")
    Image.new("RGBA", (1080, 300), (0, 0, 0, 115)).save(bar)

    clips = []
    for i, seg in enumerate(segments):
        frames = max(30, int(round(durs[i] * 30)))
        raw = os.path.join(work, f"s{i + 1}_raw.mp4")
        vf = (f"scale=2160:3840,zoompan=z='1+0.15*on/{frames}':"
              f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:"
              f"s=1080x1920:fps=30,format=yuv420p")
        run(["ffmpeg", "-y", "-framerate", "30", "-loop", "1", "-i", seg["bg"],
             "-vf", vf, "-frames:v", str(frames), "-c:v", "libx264",
             "-pix_fmt", "yuv420p", "-r", "30", raw], f"zoom {i + 1}")
        tp = os.path.join(work, f"text{i + 1}.png")
        render_text(seg["onscreen"], tp)
        clip = os.path.join(work, f"s{i + 1}.mp4")
        inputs = ["-i", raw, "-i", bar, "-i", tp]
        if seg.get("inset"):
            inputs += ["-i", seg["inset"]]
            iy = seg.get("inset_y", 420)
            fc = (f"[0][1]overlay=0:30[b];[b][2]overlay=(W-w)/2:55[t];"
                  f"[t][3]overlay=(W-w)/2:{iy},format=yuv420p[out]")
        else:
            fc = "[0][1]overlay=0:30[b];[b][2]overlay=(W-w)/2:55,format=yuv420p[out]"
        run(["ffmpeg", "-y"] + inputs + ["-filter_complex", fc, "-map", "[out]",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", clip],
            f"overlay {i + 1}")
        clips.append(clip)

    cmd = ["ffmpeg", "-y"]
    for c in clips:
        cmd += ["-i", c]
    if args.voice:
        cmd += ["-i", args.voice]
        audio_idx = len(clips)
        audio_filter = (f"[{audio_idx}:a]adelay=500|500,apad,atrim=0:{final_dur},"
                        f"afade=t=out:st={final_dur - FADE:.2f}:d={FADE}[aout]")
    else:
        for v in voices:
            cmd += ["-i", v]
        joins = "".join(f"[{len(clips) + k}:a]" for k in range(len(voices)))
        audio_filter = (f"{joins}concat=n={len(voices)}:v=0:a=1,"
                        f"adelay=500|500,apad,atrim=0:{final_dur},"
                        f"afade=t=out:st={final_dur - FADE:.2f}:d={FADE}[aout]")

    parts, prev, off = [], "[0:v]", durs[0] - FADE
    for k in range(1, len(clips)):
        lab = f"[x{k}]"
        parts.append(f"{prev}[{k}:v]xfade=transition=fade:duration={FADE}:"
                     f"offset={off:.2f}{lab}")
        prev, off = lab, off + durs[k] - FADE
    parts.append(f"{prev}fade=t=in:st=0:d={FADE},"
                 f"fade=t=out:st={final_dur - FADE:.2f}:d={FADE},"
                 f"format=yuv420p[vout]")
    parts.append(audio_filter)
    run(cmd + ["-filter_complex", ";".join(parts), "-map", "[vout]",
               "-map", "[aout]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "128k", "-r", "30", args.out], "assemble")
    print(f"Done: {args.out} ({final_dur}s, {os.path.getsize(args.out)} bytes)")


if __name__ == "__main__":
    main()
