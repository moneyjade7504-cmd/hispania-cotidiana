"""contact sheets of every shot (12 processes). argv: names... or nothing = all; each tile shows line time + year"""
import sys, os; ARG = os.environ.get("QC_NAMES", ""); FR = float(os.environ.get("QC_AT", "0.72")); sys.argv = ["x", "list"]; sys.path.insert(0, ".")
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
def job(i):
    from ep17 import SC, frame
    import traceback
    try: im = frame(SC[i], SC[i]["D"] * FR).resize((480, 270))
    except Exception: im = Image.new("RGB", (480, 270), (200, 0, 0)); print("ERR", SC[i]["name"], traceback.format_exc()[-600:], flush=True)
    return i, im
if __name__ == "__main__":
    from ep17 import SC, YEARS
    Y = {n: y for n, y, _ in YEARS}; want = [i for i, s in enumerate(SC) if not ARG or s["name"] in ARG.split(",")]
    with Pool(11) as p: R = dict(p.imap_unordered(job, want, chunksize=3))
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17); out = os.environ.get("QC_OUT", "all")
    for b in range(0, len(want), 24):
        W_ = want[b:b + 24]; sh = Image.new("RGB", (1920, 270 * ((len(W_) + 3) // 4))); d = ImageDraw.Draw(sh)
        for k, i in enumerate(W_): x, y = (k % 4) * 480, (k // 4) * 270; sh.paste(R[i], (x, y)); d.rectangle((x, y + 250, x + 250, y + 270), fill=(0, 0, 0)); d.text((x + 4, y + 251), f"{SC[i]['id']} {SC[i]['name']} [{Y.get(SC[i]['name'])}]", font=f, fill=(255, 230, 80))
        sh.save(f"qc/{out}_{b // 24:02d}.jpg", quality=84)
    print("sheets", (len(want) + 23) // 24)
