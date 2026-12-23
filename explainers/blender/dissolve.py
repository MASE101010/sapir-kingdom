"""Blends the second pictures (x*.jpg) near every scene change into the frames (f*.jpg): python3 dissolve.py frames [half length]"""
import cv2, glob, os, sys
d, H = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5
xs = sorted(int(os.path.basename(p)[1:6]) for p in glob.glob(d + '/x*.jpg')); runs = []
for n in xs:
    if runs and n == runs[-1][-1] + 1 and len(runs[-1]) < 2 * H: runs[-1].append(n)
    else: runs.append([n])
for r in runs:
    for i, n in enumerate(r):
        k = (i + .5) / len(r); k = k * k * (3 - 2 * k); w = k if i < H else 1 - k; a, b = cv2.imread(f'{d}/f{n:05d}.jpg'), cv2.imread(f'{d}/x{n:05d}.jpg')
        cv2.imwrite(f'{d}/f{n:05d}.jpg', cv2.addWeighted(a, 1 - w, b, w, 0), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('dissolves', len(runs), 'frames', len(xs))
