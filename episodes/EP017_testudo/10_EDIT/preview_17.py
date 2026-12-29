"""render the first N seconds as a separate preview (current code), then mux voice + music + sfx"""
import os, sys, subprocess
N = float(os.environ.get("PREVIEW_N", "60"))
sys.argv = ["x", "list"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
import ep17
from ep17 import SC, frame, FPS, W, H, EP
from ink import paper_grain_overlay
OUTD = os.path.join(ep17.HERE, "build_preview"); os.makedirs(OUTD, exist_ok=True)
sel = [s for s in SC if s["start"] < N]


def job(sid): return ep17.render_scene(sid)   # straight into build/: the full render reuses these segments


if __name__ == "__main__":
    with Pool(11) as pool: pool.map(job, [s["id"] for s in sorted(sel, key=lambda s: -(s["f1"] - s["f0"]))], chunksize=1)
    lst = os.path.join(OUTD, "list.txt"); open(lst, "w").write("".join(f"file '{ep17.BUILD.replace(chr(92), '/')}/{s['id']}.mp4'\n" for s in sel))
    import audio17
    wav = os.path.join(OUTD, "mix.wav"); audio17.build(wav, SC, ep17.TOTAL)
    out = os.path.join(EP, "11_EXPORT", f"EP017_preview_{int(N)}s.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-t", str(N),
                    "-af", "acompressor=threshold=0.25:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.8:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
    print("done", out)
