#!/usr/bin/env python3
"""Compare edited photos with the camera's own JPEGs and flag colour changes.
Usage: check_colours.py EDITED_FOLDER CAMERA_FOLDER OUT_FOLDER"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import csv, sys, glob
from multiprocessing import Pool
import cv2, numpy as np
cv2.setNumThreads(1)
CAMERA = []

def load(f):
    i = cv2.imread(f)
    if i is None: return None
    s = 640 / max(i.shape[:2]); return cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)

def features(f):
    i = load(f)
    if i is None: return f, None, None
    g = cv2.createCLAHE(3, (8, 8)).apply(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY))
    k, d = cv2.SIFT_create(700).detectAndCompute(g, None)
    if d is None or len(k) < 20: return f, None, None
    return f, np.float32([p.pt for p in k]), np.sqrt(d / (d.sum(1, keepdims=True) + 1e-6)).astype('f4')

def lab(i): return cv2.GaussianBlur(cv2.cvtColor(i.astype('f4') / 255, cv2.COLOR_BGR2LAB), (0, 0), 1.5)

def check(a):
    f, P, D = a; name = os.path.basename(f); e = load(f); row = dict(photo=name, result='LOOK', reason='no camera match')
    if e is None: row['reason'] = 'cannot open photo'; return row, None
    cands = []
    if P is not None:
        for r, Q, E in CAMERA:
            if Q is None: continue
            s = D @ E.T; n = np.arange(len(s)); j = s.argmax(1); b = s[n, j]; s[n, j] = -1
            g = np.where((2 - 2 * b) < .56 * (2 - 2 * s.max(1)))[0]
            if len(g) < 14: continue
            H, k = cv2.findHomography(Q[j[g]], P[g], cv2.RANSAC, 4)
            if H is not None and k.sum() >= 20: cands.append((int(k.sum()), r, H))
    best = None
    for n, r, H in cands:
        if n < .45 * max(c[0] for c in cands): continue
        w = cv2.warpPerspective(load(r), H, (e.shape[1], e.shape[0])); ok = w.sum(2) > 24
        if ok.mean() < .4: continue
        B = lab(w); q = abs(np.median(B[..., 0][ok]) - 62)   # best exposed bracket
        if best is None or q < best[0]: best = (q, r, w, B, ok)
    if best is None: return row, np.hstack([e * 0, e])
    _, r, w, B, ok = best; A = lab(e); ca, cb = np.hypot(A[..., 1], A[..., 2]), np.hypot(B[..., 1], B[..., 2])
    hue = np.degrees(np.arctan2(B[..., 2], B[..., 1])); usable = ok & (B[..., 0] > 18) & (B[..., 0] < 85)
    wood = usable & (B[..., 1] > 13) & (hue > 15) & (hue < 72) & (cb > 22); col = usable & (cb > 15)
    red = float(np.median(A[..., 1][wood] / B[..., 1][wood])) if wood.mean() > .012 else None
    keep = float(np.median(ca[col] / cb[col])) if col.mean() > .02 else None
    white = (A[..., 0] > 70) & (ca < 22); cast = float(np.median(A[..., 2][white])) if white.mean() > .02 else 0.
    burnt = float((A[..., 0] > 98.5).mean() * 100); crushed = float((ok & (A[..., 0] < 7)).mean() - (ok & (B[..., 0] < 7)).mean()) * 100
    bad, look = [], []
    if red is not None: (bad if red < .55 else look if red < .7 else []).append(f'wood/warm colour lost its red ({red:.0%} left)')
    if keep is not None: (bad if keep < .5 else look if keep < .7 else []).append(f'colour faded ({keep:.0%} left)')
    if burnt > 12: bad.append(f'burnt white area {burnt:.0f}%')
    if cast > 14 or cast < -8: look.append('yellow cast' if cast > 0 else 'blue cast')
    if crushed > 6: look.append(f'shadows crushed (+{crushed:.0f}%)')
    row.update(result='FAIL' if bad else 'LOOK' if look else 'OK', reason='; '.join(bad + look), camera=os.path.basename(r),
               red_left=red and round(red, 2), colour_left=keep and round(keep, 2), white_b=round(cast, 1), burnt=round(burnt, 1))
    return row, np.hstack([w, e])

def sheets(res, out):
    W, H = 640, 236; tiles = []; colour = dict(FAIL=(0, 0, 255), LOOK=(0, 200, 255), OK=(0, 220, 0))
    for row, p in res:
        t = np.full((H, W, 3), 28, 'u1')
        if p is not None:
            k = min((W - 4) / p.shape[1], (H - 24) / p.shape[0]); p = cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); t[22:22 + p.shape[0], :p.shape[1]] = p
        cv2.putText(t, f"{row['result']} {row['photo'][:44]}", (4, 16), 0, .48, colour[row['result']], 1, cv2.LINE_AA); tiles.append(t)
    for n in range(0, len(tiles), 24):
        c = tiles[n:n + 24]; c += [np.full((H, W, 3), 28, 'u1')] * (-len(c) % 3)
        cv2.imwrite(f'{out}/sheet_{n // 24 + 1:02}.jpg', np.vstack([np.hstack(c[i:i + 3]) for i in range(0, len(c), 3)]))

def files(d): return sorted(f for f in glob.glob(d + '/*') if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')))

def main():
    global CAMERA
    if len(sys.argv) != 4: sys.exit(__doc__)
    ed, cam, out = sys.argv[1:]; E, R = files(ed), files(cam)
    if not E or not R: sys.exit('No photos found in the edited or camera folder.')
    os.makedirs(out, exist_ok=True); n = min(4, os.cpu_count() or 1)
    with Pool(n) as p: CAMERA = p.map(features, R); E = p.map(features, E)
    with Pool(n) as p: res = p.map(check, E, chunksize=2)
    order = dict(FAIL=0, LOOK=1, OK=2); res.sort(key=lambda x: (order[x[0]['result']], x[0]['photo']))
    with open(out + '/report.csv', 'w', newline='') as h:
        w = csv.DictWriter(h, ['photo', 'result', 'reason', 'camera', 'red_left', 'colour_left', 'white_b', 'burnt']); w.writeheader(); w.writerows(r for r, _ in res)
    sheets(res, out); c = {k: sum(r['result'] == k for r, _ in res) for k in order}
    print(f"{len(res)} photos: {c['FAIL']} FAIL, {c['LOOK']} LOOK, {c['OK']} OK")
    for r, _ in res:
        if r['result'] == 'FAIL': print('  FAIL', r['photo'], '|', r['reason'])
    sys.exit(1 if c['FAIL'] else 0)

if __name__ == '__main__': main()
