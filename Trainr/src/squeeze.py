"""squeeze.py raw.mp4 start end out.mp4 poster.webp [hold] [final]: keep every frame with motion,
cap each still stretch at `hold` seconds, hold the last screen for `final` seconds. 24 fps, 660 px, x264 crf 27."""
import subprocess, sys
from PIL import Image, ImageChops, ImageStat
raw, start, end, out, poster = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
hold = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
final = float(sys.argv[7]) if len(sys.argv) > 7 else 1.6
W = 660
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", raw], capture_output=True, text=True).stdout.split(",")
H = int(round(int(probe[1]) * W / int(probe[0]) / 2) * 2)
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(round(end - start, 2)), "-i", raw, "-vf", f"fps=24,scale={W}:{H}:flags=lanczos",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
size = W * H * 3; prev = None; run = 0; kept = 0; dropped = 0; first = None; last = None
hold_f = int(hold * 24)
while True:
    buf = dec.stdout.read(size)
    if len(buf) < size: break
    small = Image.frombuffer("RGB", (W, H), buf).resize((W // 6, H // 6))
    still = prev is not None and sum(ImageStat.Stat(ImageChops.difference(small, prev)).mean) / 3 < 0.35
    prev = small
    run = run + 1 if still else 0
    if run > hold_f: dropped += 1; last = buf; continue
    enc.stdin.write(buf); kept += 1; last = buf
    if first is None: first = buf
for _ in range(max(0, int(final * 24) - min(run, hold_f))): enc.stdin.write(last); kept += 1
enc.stdin.close(); enc.wait(); dec.wait()
Image.frombuffer("RGB", (W, H), first).save(poster, quality=82)
print(f"{out.split('/')[-1]}: {kept/24:.1f}s kept, {dropped/24:.1f}s of stillness dropped")
