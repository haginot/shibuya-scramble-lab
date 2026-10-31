#!/usr/bin/env python3
"""crowd_handheld.py IN SS USE SLOT OUT [flip] [seed] [counter]
Stage 1 of a crowd slot: 1080x1920@30, NO monotonic zoom. Random handheld shake + slow random sway (up/down/left/right) + jolts, tiny roll.
`counter` = optional zoom-in (fraction over the slot) to cancel a source clip's own zoom-out. Signage blur is applied by the caller (ffmpeg)."""
import sys, subprocess, numpy as np
from PIL import Image
inp, ss, use, slot, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
flip = int(sys.argv[6]) if len(sys.argv) > 6 else 0; seed = int(sys.argv[7]) if len(sys.argv) > 7 else 1; counter = float(sys.argv[8]) if len(sys.argv) > 8 else 0.0
W, H, FPS = 1080, 1920, 30; N = int(round(slot * FPS)); rng = np.random.default_rng(seed)
vf = f"setpts={slot/use}*(PTS-STARTPTS),fps={FPS},{'hflip,' if flip else ''}scale={W}:{H}:flags=lanczos"
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(use), '-i', inp, '-an', '-vf', vf, '-frames:v', str(N), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], check=True, stdout=subprocess.PIPE).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); n_in = len(fr)
def smooth(sigma_frames, amp):          # gaussian-filtered noise, normalised to std=amp
    k = int(sigma_frames * 4) | 1; x = np.arange(k) - k // 2; g = np.exp(-x ** 2 / (2 * sigma_frames ** 2)); g /= g.sum()
    z = np.convolve(rng.normal(size=N + 2 * k), g, 'same')[k:k + N]; return z / (z.std() + 1e-9) * amp
shake_x, shake_y = smooth(1.2, 9), smooth(1.2, 12)          # fast handheld tremor (px)
sway_x, sway_y = smooth(9, 24), smooth(11, 30)               # slow random up/down/left/right drift (px)
roll = smooth(6, 0.35) + smooth(1.5, 0.15)                   # degrees
jx = np.zeros(N); jy = np.zeros(N); jr = np.zeros(N)
for t0 in sorted(rng.choice(np.arange(8, N - 8), 4, replace=False)):   # jolts: impulse + damped ring
    ang = rng.uniform(0, 2 * np.pi); a = rng.uniform(36, 60); tt = np.arange(N) - t0; m = tt >= 0
    env = np.exp(-tt[m] / 4.0) * np.cos(tt[m] * 0.9); jx[m] += a * np.cos(ang) * env; jy[m] += a * np.sin(ang) * env; jr[m] += rng.choice([-1, 1]) * 0.8 * env
BASE = 1.22; zjit = smooth(5, 0.006)                         # zoom only jitters around a constant (no monotonic change)
cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE); cx, cy = W / 2, H / 2
for i in range(N):
    s = BASE * (1 + counter * i / max(N - 1, 1)) * (1 + zjit[i]); r = np.deg2rad(roll[i] + jr[i]); c, sn = np.cos(r), np.sin(r)
    mx, my = 0.8 * W * (1 - 1 / s) / 2, 0.8 * H * (1 - 1 / s) / 2   # keep sampling inside the source (source px)
    dx = np.clip(shake_x[i] + sway_x[i] + jx[i], -mx, mx); dy = np.clip(shake_y[i] + sway_y[i] + jy[i], -my, my)
    # output (x,y) -> source: rotate+scale about centre, then shift
    a_, b_, d_, e_ = c / s, -sn / s, sn / s, c / s
    ca = cx - (a_ * cx + b_ * cy) - dx; cf = cy - (d_ * cx + e_ * cy) - dy
    im = Image.fromarray(fr[min(i, n_in - 1)]).transform((W, H), Image.AFFINE, (a_, b_, ca, d_, e_, cf), Image.BICUBIC)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print('ok', out, N, 'frames')
