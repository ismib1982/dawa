"""Assemble episode 1 «بسم الله نأكل»: clips + nasheed + Arabic lyric captions + end card.

Usage: python3 assemble.py WORKDIR FONT
  WORKDIR has clips/01.mp4..18.mp4, audio/a0.mp3, kf/12.png
"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
WORK, FONT = sys.argv[1], sys.argv[2]
SUB = os.path.join(WORK, "subs"); os.makedirs(SUB, exist_ok=True)

# (start, end, text) — timings from word-level alignment of the chosen track
LYRICS = [
    (0.0, 5.6, "طَقْ طَقْ طَقْ… المِلْعَقَةُ تَرْقُصْ"),
    (5.6, 11.0, "زَيْنٌ جَائِعٌ… وَلِينُ تَنْتَظِرْ"),
    (11.0, 16.1, "مَامَا تُنَادِي: يَا أَحْبَابِي"),
    (16.1, 21.5, "قَبْلَ الأَكْلِ… مَاذَا نَذْكُرْ؟"),
    (21.5, 27.4, "بِسْمِ اللهِ نَأْكُلْ"),
    (27.4, 35.6, "بِاليَمِينِ نَأْكُلْ"),
    (35.6, 40.0, "وَمِمَّا يَلِينَا نَأْكُلْ"),
    (40.0, 45.7, "تَمْرٌ حُلْوٌ… خُبْزٌ دَافِئْ"),
    (45.7, 50.8, "لُقْمَةٌ صَغِيرَةٌ… هَمْ هَمْ هَمْ"),
    (50.8, 55.7, "صُقَيْرٌ يُرِيدُ لُقْمَةْ"),
    (55.7, 62.0, "زَيْنٌ يَقُولُ: تَفَضَّلْ خُذْ"),
    (62.0, 67.4, "بِسْمِ اللهِ نَأْكُلْ"),
    (67.4, 77.6, "بِاليَمِينِ نَأْكُلْ"),
    (77.6, 82.4, "وَمِمَّا يَلِينَا نَأْكُلْ"),
    (82.4, 89.0, "شَبِعْنَا شَبِعْنَا… بُطُونُنَا سَعِيدَةْ"),
    (89.0, 93.5, "مَاذَا نَقُولُ بَعْدَ الطَّعَامْ؟"),
    (93.5, 101.5, "الحَمْدُ لِلهِ… الحَمْدُ لِلهِ"),
    (101.5, 106.5, "الحَمْدُ لِلهِ الَّذِي أَطْعَمَنَا"),
]


def caption(text, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 76); f.set_variation_by_name("Black")
    bb = d.textbbox((0, 0), text, font=f, direction="rtl")
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = (W - tw) // 2 - bb[0], H - 150 - th
    pad = 34
    d.rounded_rectangle((x + bb[0] - pad, y + bb[1] - 22, x + bb[2] + pad, y + bb[3] + 26),
                        radius=40, fill=(255, 255, 255, 215))
    d.text((x, y), text, font=f, fill=(20, 90, 95), direction="rtl",
           stroke_width=0)
    img.save(path)


def endcard(path):
    bg = Image.open(os.path.join(WORK, "kf", "12.png")).convert("RGB").resize((W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W, H), fill=(10, 60, 66, 120))
    f1 = ImageFont.truetype(FONT, 140); f1.set_variation_by_name("Black")
    f2 = ImageFont.truetype(FONT, 64); f2.set_variation_by_name("Bold")
    # Made-for-Kids: no bell/notification CTA (notifications are disabled for MFK videos)
    for txt, fnt, y, col in [("زين ولين", f1, 360, (255, 214, 102)),
                             ("نلتقي في الحلقة القادمة إن شاء الله", f2, 600, (255, 255, 255))]:
        bb = d.textbbox((0, 0), txt, font=fnt, direction="rtl")
        d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y), txt, font=fnt, fill=col,
               direction="rtl", stroke_width=4, stroke_fill=(10, 60, 66))
    Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB").save(path)


for i, (_, _, t) in enumerate(LYRICS):
    caption(t, os.path.join(SUB, f"s{i:02d}.png"))
endcard(os.path.join(WORK, "endcard.png"))

# SRT for YouTube captions
def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"
with open(os.path.join(WORK, "lyrics-ar.srt"), "w", encoding="utf-8") as fh:
    for i, (s, e, t) in enumerate(LYRICS, 1):
        fh.write(f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n")

# clips mirrored so the hand in use reads as the RIGHT hand
FLIP = {int(x) for x in os.environ.get("FLIP", "5,10,13").split(",") if x}

# 1) normalise + concat clips (18 × 6s = 108s)
norm = []
for n in range(1, 19):
    src = os.path.join(WORK, "clips", f"{n:02d}.mp4"); dst = os.path.join(WORK, "clips", f"n{n:02d}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-t", "6",
                    "-vf", ("hflip," if n in FLIP else "") + "setpts=PTS*6/5.875," + f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p",
                    "-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", dst], check=True)
    norm.append(dst)
# end card 4s
ec = os.path.join(WORK, "clips", "n19.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", os.path.join(WORK, "endcard.png"), "-t", "4",
                "-vf", f"fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.6", "-c:v", "libx264", "-crf", "18",
                "-preset", "veryfast", ec], check=True)
norm.append(ec)
lst = os.path.join(WORK, "list.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in norm))
base = os.path.join(WORK, "base.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base], check=True)

# 2) overlay captions + mux audio
inputs = ["-i", base, "-i", os.path.join(WORK, "audio", "a0.mp3")]
fc, last = [], "[0:v]"
for i, (s, e, _) in enumerate(LYRICS):
    inputs += ["-i", os.path.join(SUB, f"s{i:02d}.png")]
    out = f"[v{i}]"
    fc.append(f"{last}[{i+2}:v]overlay=0:0:enable='between(t,{s},{e})'{out}")
    last = out
fc.append(f"{last}fade=t=in:st=0:d=0.8,fade=t=out:st={112-1.2}:d=1.2[vout]")
fc.append("[1:a]afade=t=out:st=106.5:d=3,apad[aout]")
out = os.path.join(WORK, "zain-leen-ep01-bismillah.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                "-map", "[vout]", "-map", "[aout]", "-t", "112",
                "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
print(out)
