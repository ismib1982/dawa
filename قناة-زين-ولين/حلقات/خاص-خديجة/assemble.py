"""Assemble the special «أنا خديجة» (voices only, no instruments).
Usage: python3 assemble.py WORKDIR FONT   (WORKDIR: clips/01..14.mp4, audio/k0.mp3, kf/hero.png)
"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, N, CLIP = 1920, 1080, 30, 14, 6.0
WORK, FONT = sys.argv[1], sys.argv[2]
SUB = os.path.join(WORK, "subs"); os.makedirs(SUB, exist_ok=True)
END = N * CLIP            # 84s of picture, then a 4s end card
TOTAL = END + 4

LYRICS = [
    (0.0, 7.0, "خَدِيجَة… خَدِيجَة…"),
    (7.0, 10.0, "صَبَاحُ الخَيْرِ يَا شَمْسُ"),
    (10.0, 12.7, "أَنَا خَدِيجَةُ الصَّغِيرَةْ"),
    (12.7, 15.1, "أَصْحُو وَأَقُولُ بِفَرَحٍ:"),
    (15.1, 19.3, "الحَمْدُ لِلهِ الَّذِي أَحْيَانَا"),
    (19.3, 24.9, "خَدِيجَةُ خَدِيجَةْ… بِنْتٌ حُلْوَةٌ لَطِيفَةْ"),
    (24.9, 31.8, "تُحِبُّ اللهَ الكَرِيمَ… وَتُحِبُّ مَامَا وَبَابَا"),
    (31.8, 38.3, "أَغْسِلُ يَدَيَّ وَوَجْهِي… وَأُمَشِّطُ شَعْرِي الجَمِيلْ"),
    (38.3, 41.1, "أَلْبَسُ فُسْتَانَ الوَرْدِ"),
    (41.1, 46.3, "وَأُقَبِّلُ يَدَ مَامَا وَبَابَا"),
    (46.3, 52.5, "أَلْعَبُ مَعَ أَصْحَابِي… وَأُشَارِكُهُمْ أَلْعَابِي"),
    (52.5, 58.1, "وَأَبْتَسِمُ لِلْجَمِيعِ… ابْتِسَامَتِي صَدَقَةْ"),
    (58.1, 63.6, "خَدِيجَةُ خَدِيجَةْ… بِنْتٌ حُلْوَةٌ لَطِيفَةْ"),
    (63.6, 70.8, "تُحِبُّ اللهَ الكَرِيمَ… وَتُحِبُّ مَامَا وَبَابَا"),
    (71.3, 77.5, "مَعَ السَّلَامَةْ يَا أَحْبَابِي"),
    (78.4, 83.0, "خَدِيجَةُ تُحِبُّكُمْ"),
]

def font(size, var):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_name(var); return f

def caption(text, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = font(72, "Black")
    bb = d.textbbox((0, 0), text, font=f, direction="rtl")
    x, y = (W - (bb[2] - bb[0])) // 2 - bb[0], H - 150 - (bb[3] - bb[1])
    d.rounded_rectangle((x + bb[0] - 34, y + bb[1] - 22, x + bb[2] + 34, y + bb[3] + 26),
                        radius=40, fill=(255, 255, 255, 215))
    d.text((x, y), text, font=f, fill=(150, 50, 90), direction="rtl")
    img.save(path)

def endcard(path):
    bg = Image.open(os.path.join(WORK, "kf", "hero.png")).convert("RGB").resize((W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle((0, 0, W, H), fill=(80, 20, 50, 110))
    for txt, fnt, y, col in [("خَدِيجَة", font(170, "Black"), 330, (255, 214, 102)),
                             ("حفظها الله وبارك فيها", font(66, "Bold"), 620, (255, 255, 255))]:
        bb = d.textbbox((0, 0), txt, font=fnt, direction="rtl")
        d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y), txt, font=fnt, fill=col, direction="rtl",
               stroke_width=5, stroke_fill=(80, 20, 50))
    Image.alpha_composite(bg.convert("RGBA"), ov).convert("RGB").save(path)

for i, (_, _, t) in enumerate(LYRICS):
    caption(t, os.path.join(SUB, f"s{i:02d}.png"))
endcard(os.path.join(WORK, "endcard.png"))

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
with open(os.path.join(WORK, "lyrics-ar.srt"), "w", encoding="utf-8") as fh:
    for i, (s, e, t) in enumerate(LYRICS, 1):
        fh.write(f"{i}\n{ts(s)} --> {ts(e)}\n{t}\n\n")

FLIP = {int(x) for x in os.environ.get("FLIP", "").split(",") if x}
norm = []
for n in range(1, N + 1):
    src = os.path.join(WORK, "clips", f"{n:02d}.mp4"); dst = os.path.join(WORK, "clips", f"n{n:02d}.mp4")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", src]).decode())
    vf = ("hflip," if n in FLIP else "") + f"setpts=PTS*{CLIP}/{dur},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, "-t", str(CLIP), "-an",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", dst], check=True)
    norm.append(dst)
ec = os.path.join(WORK, "clips", "nend.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", os.path.join(WORK, "endcard.png"), "-t", "4",
                "-vf", f"fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.6", "-c:v", "libx264", "-crf", "18",
                "-preset", "veryfast", ec], check=True)
norm.append(ec)
lst = os.path.join(WORK, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in norm))
base = os.path.join(WORK, "base.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base], check=True)

inputs = ["-i", base, "-i", os.path.join(WORK, "audio", "k0.mp3")]
fc, last = [], "[0:v]"
for i, (s, e, _) in enumerate(LYRICS):
    inputs += ["-i", os.path.join(SUB, f"s{i:02d}.png")]
    fc.append(f"{last}[{i+2}:v]overlay=0:0:enable='between(t,{s},{e})'[v{i}]"); last = f"[v{i}]"
fc.append(f"{last}fade=t=in:st=0:d=0.8,fade=t=out:st={TOTAL-1.2}:d=1.2[vout]")
fc.append("[1:a]afade=t=out:st=83:d=2,apad[aout]")
out = os.path.join(WORK, "khadija-nasheed.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                "-map", "[vout]", "-map", "[aout]", "-t", str(TOTAL), "-c:v", "libx264", "-crf", "20",
                "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", out], check=True)
print(out)
