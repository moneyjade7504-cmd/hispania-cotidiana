"""render the first N seconds as a separate preview (current code), then mux voice + music + sfx"""
import os, sys, subprocess
N = float(os.environ.get("PREVIEW_N", "60"))
sys.argv = ["x", "list"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import ep10
from ep10 import SC, frame, FPS, W, H, EP
from ink import paper_grain_overlay
OUTD = os.path.join(ep10.HERE, "build_preview"); os.makedirs(OUTD, exist_ok=True)
sel = [s for s in SC if s["start"] < N]


def job(sid):
    s = next(x for x in SC if x["id"] == sid); n = min(s["f1"], int(N * FPS)) - s["f0"]; out = os.path.join(OUTD, sid + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(paper_grain_overlay(frame(s, i / FPS), 5, 0.03).tobytes())
    p.stdin.close(); p.wait(); return out


if __name__ == "__main__":
    with Pool(6) as pool: pool.map(job, [s["id"] for s in sorted(sel, key=lambda s: -(s["f1"] - s["f0"]))], chunksize=1)
    lst = os.path.join(OUTD, "list.txt"); open(lst, "w").write("".join(f"file '{s['id']}.mp4'\n" for s in sel))
    import audio9
    wav = os.path.join(OUTD, "mix.wav"); audio9.build(wav, SC, ep10.TOTAL)
    out = os.path.join(EP, "11_EXPORT", f"EP010_preview_{int(N)}s.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-t", str(N),
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    print("done", out)
