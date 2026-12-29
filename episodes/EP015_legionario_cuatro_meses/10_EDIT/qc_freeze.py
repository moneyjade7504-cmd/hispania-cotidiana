"""find still stretches: sample each shot every 0.4 s, report runs > 1.5 s where nothing changes"""
import sys; sys.argv = ['x', 'list']; sys.path.insert(0, '.')
from multiprocessing import Pool
import numpy as np
def job(i):
    from ep11 import SC, frame
    s = SC[i]; n = max(2, int(s['D'] / 0.4)); prev = None; run = 0; best = []; st = 0
    for k in range(n + 1):
        t = min(s['D'] - 0.04, k * 0.4); a = np.asarray(frame(s, t).resize((480, 270)), np.int16)
        if prev is not None and np.abs(a - prev).max() < 14: run += 1
        else:
            if run * 0.4 >= 1.5: best.append((round(st, 1), round(run * 0.4, 1)))
            run = 0; st = t
        prev = a
    if run * 0.4 >= 1.5: best.append((round(st, 1), round(run * 0.4, 1)))
    return s['id'], s['name'], round(s['start'], 1), round(s['D'], 1), best
if __name__ == '__main__':
    from ep11 import SC
    ids = [i for i, s in enumerate(SC) if s['look'][0] == 'paper']
    with Pool(11) as p:
        for r in p.imap(job, ids): 
            if r[4]: print(*r)
