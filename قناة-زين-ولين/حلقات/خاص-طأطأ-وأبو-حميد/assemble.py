"""Assemble «طأطأ وأبو حميد» (voices only, ~3:16).
Usage: python3 assemble.py WORKDIR FONT  (WORKDIR: clips/NN.mp4, audio/s0.mp3, kf/24.png)
"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, CLIP = 1920, 1080, 30, 6.0
WORK, FONT = sys.argv[1], sys.argv[2]
SUB = os.path.join(WORK, "subs"); os.makedirs(SUB, exist_ok=True)

# 32 six-second slots: (clip number, mirrored?) — chorus clips 8-11 are reused for repeated choruses
SLOTS = [(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(7,0),(8,0),(9,0),(10,0),(11,0),(12,0),(13,0),(14,0),
         (8,1),(9,1),(10,1),
         (15,0),(16,0),(17,0),(18,0),(19,0),(20,0),(21,0),(22,0),
         (11,1),(8,0),(9,0),(10,0),
         (23,0),(24,0),(25,0)]
END = len(SLOTS) * CLIP
TOTAL = END + 4

C1 = "طَأْطَأْ وَأَبُو حْمِيدْ… يَدًا بِيَدٍ مِنْ جَدِيدْ"
C2 = "إِخْوَةٌ فِي حُبِّ اللهِ… وَالوُدُّ بَيْنَنَا يَزِيدْ"
C3 = "طَأْطَأْ وَأَبُو حْمِيدْ… فِي بَيْتِنَا فَرَحٌ وَعِيدْ"
LYRICS = [
    (0.3, 8.6, "فَاطِمَة وَأَحْمَد… طَأْطَأْ وَأَبُو حْمِيدْ!"),
    (8.6, 13.0, "أَنَا أَحْمَدُ… يُنَادُونِي أَبُو حْمِيدْ"),
    (13.0, 17.3, "أَخٌ كَبِيرٌ… وَقَلْبِي سَعِيدْ"),
    (17.3, 21.4, "أُخْتِي فَاطِمَة… وَرْدَةُ البَيْتْ"),
    (21.4, 25.9, "نُسَمِّيهَا طَأْطَأْ… بِالحُبِّ الأَكِيدْ"),
    (25.9, 30.4, "أَنَا فَاطِمَة… وَدَلَعِي طَأْطَأْ"),
    (30.4, 35.3, "أَضْحَكُ كَثِيرًا… وَعُيُونِي تَتَلَأْلَأْ"),
    (35.3, 39.8, "أَخِي أَحْمَد… سَنَدِي وَأَمَانِي"),
    (39.8, 44.1, "أَبُو حْمِيدْ… أَحْلَى إِخْوَانِي"),
    (44.1, 50.9, C1), (50.9, 57.8, C2), (57.8, 63.8, C3),
    (63.8, 68.9, "حَيَّ عَلَى الصَّلَاةْ… نَسْمَعُ النِّدَاءْ"),
    (68.9, 73.1, "نَتَوَضَّأُ مَعًا… وَنَقِفُ فِي صَفَاءْ"),
    (73.1, 78.5, "يَا رَبِّ احْفَظْ مَامَا… وَاحْفَظْ لَنَا بَابَا"),
    (78.5, 84.2, "وَاجْعَلْنَا لَهُمَا… قُرَّةَ عَيْنٍ وَأَحْبَابَا"),
    (84.2, 91.0, C1), (91.0, 97.6, C2), (97.6, 103.9, C3),
    (103.9, 109.1, "أَبُو حْمِيدْ يُذَاكِرُ… وَالكِتَابُ صَدِيقُهْ"),
    (109.1, 113.4, "وَطَأْطَأْ تَرْسُمُ قَلْبًا… وَتُهْدِيهِ لِرَفِيقِهْ"),
    (113.4, 117.4, "نُسَاعِدُ مَامَا… وَنُرَتِّبُ البَيْتْ"),
    (117.4, 121.7, "العِلْمُ نُورٌ… وَالخَيْرُ أَيْنَمَا مَشَيْتْ"),
    (121.7, 126.6, "إِذَا زَعِلَتْ طَأْطَأْ… أَبُو حْمِيدْ يُضْحِكُهَا"),
    (126.6, 131.4, "وَإِذَا تَعِبَ أَحْمَد… فَاطِمَة تُسَانِدُهُ"),
    (131.4, 135.8, "نَتَقَاسَمُ الحَلْوَى… وَنَتَسَامَحُ دَائِمًا"),
    (135.8, 137.8, "نُحِبُّ لِبَعْضِنَا… مَا نُحِبُّ لِأَنْفُسِنَا"),
    (137.8, 142.7, "فِي الحَدِيقَةِ نَلْعَبْ… كُرَةٌ وَضَحِكٌ وَسُرُورْ"),
    (142.7, 147.9, "نَرْكُضُ تَحْتَ الشَّمْسِ… وَنَقُولُ: الحَمْدُ لِلهِ الشَّكُورْ"),
    (147.9, 152.7, C1), (152.7, 157.2, C2), (157.2, 161.8, C3),
    (161.8, 171.0, C1), (171.0, 175.4, C2), (175.4, 179.9, C3),
    (179.9, 182.1, "طَأْطَأْ وَأَبُو حْمِيدْ"),
    (182.1, 184.7, "فَاطِمَة وَأَحْمَد"),
    (184.7, 189.8, "الحَمْدُ لِلهِ عَلَى نِعْمَةِ الأُخُوَّةْ"),
]

def font(size, var):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_name(var); return f

def caption(text, path):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    size = 72
    while True:
        f = font(size, "Black"); bb = d.textbbox((0, 0), text, font=f, direction="rtl")
        if bb[2] - bb[0] <= 1680 or size <= 48: break
        size -= 4
    x, y = (W - (bb[2] - bb[0])) // 2 - bb[0], H - 150 - (bb[3] - bb[1])
    d.rounded_rectangle((x + bb[0] - 34, y + bb[1] - 22, x + bb[2] + 34, y + bb[3] + 26),
                        radius=40, fill=(255, 255, 255, 215))
    d.text((x, y), text, font=f, fill=(25, 70, 140), direction="rtl")
    img.save(path)

def endcard(path):
    bg = Image.open(os.path.join(WORK, "kf", "24.png")).convert("RGB").resize((W, H))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for yy in range(H // 2, H):  # bottom gradient so the text never covers faces
        d.line((0, yy, W, yy), fill=(15, 35, 80, int(230 * (yy - H // 2) / (H // 2))))
    for txt, fnt, y, col in [("فَاطِمَة وَأَحْمَد", font(120, "Black"), 690, (255, 214, 102)),
                             ("طَأْطَأْ وَأَبُو حْمِيدْ", font(72, "Bold"), 860, (255, 255, 255)),
                             ("حفظهما الله وبارك فيهما", font(50, "Bold"), 970, (255, 255, 255))]:
        bb = d.textbbox((0, 0), txt, font=fnt, direction="rtl")
        d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y), txt, font=fnt, fill=col, direction="rtl",
               stroke_width=5, stroke_fill=(15, 35, 80))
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

norm = []
for k, (n, flip) in enumerate(SLOTS):
    src = os.path.join(WORK, "clips", f"{n:02d}.mp4"); dst = os.path.join(WORK, "clips", f"slot{k:02d}.mp4")
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", src]).decode())
    vf = ("hflip," if flip else "") + f"setpts=PTS*{CLIP}/{dur},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", vf, "-t", str(CLIP), "-an",
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", dst], check=True)
    norm.append(dst)
ec = os.path.join(WORK, "clips", "slotend.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", os.path.join(WORK, "endcard.png"), "-t", "4",
                "-vf", f"fps={FPS},format=yuv420p,fade=t=in:st=0:d=0.6", "-c:v", "libx264", "-crf", "18",
                "-preset", "veryfast", ec], check=True)
norm.append(ec)
lst = os.path.join(WORK, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in norm))
base = os.path.join(WORK, "base.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base], check=True)

inputs = ["-i", base, "-i", os.path.join(WORK, "audio", "s0.mp3")]
fc, last = [], "[0:v]"
for i, (s, e, _) in enumerate(LYRICS):
    inputs += ["-i", os.path.join(SUB, f"s{i:02d}.png")]
    fc.append(f"{last}[{i+2}:v]overlay=0:0:enable='between(t,{s},{e})'[v{i}]"); last = f"[v{i}]"
fc.append(f"{last}fade=t=in:st=0:d=0.8,fade=t=out:st={TOTAL-1.2}:d=1.2[vout]")
fc.append("[1:a]afade=t=out:st=189:d=1,apad[aout]")
out = os.path.join(WORK, "tata-abu-hmeed.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
                "-map", "[vout]", "-map", "[aout]", "-t", str(TOTAL), "-c:v", "libx264", "-crf", "20",
                "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", out], check=True)
print(out)
