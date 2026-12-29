import sys; names = sys.argv[1].split(','); us = [float(x) for x in sys.argv[2].split(',')]; sys.argv = ['x', 'list']
from ep17 import SC, frame
from PIL import Image
sh = Image.new('RGB', (1920, 540 * ((len(names) + 1) // 2)))
for r, n in enumerate(names):
    s = next(s for s in SC if s['name'] == n)
    for c, u in enumerate(us): sh.paste(frame(s, s['D'] * u).resize((960, 540)), ((r % 2) * 960, r // 2 * 540))
sh.save('qc/one.jpg', quality=85)
