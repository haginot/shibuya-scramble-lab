#!/usr/bin/env python3
"""science-sim-v7 builder (title: ハチ公口に向かってはいけない／改札を通るだけで2時間近く／引き返せるのは南だけ).
usage: v7_build.py WORKDIR OUT.mp4 RUNS_ROOT [--A path[,ss=0,use=3,flip=0,zoom=1.2]] [--B ...] [--C ...] [--slot 3.0]
WORKDIR must hold map frames m1/f%04d.png m2/... m3/... (map_v7.py parts 1-3).  The three crowd slots are inputs (default: SNS test clips);
each slot is SLOT seconds long: the clip is trimmed to `use` s from `ss`, stretched to the slot length, shaken/swayed, top blurred (signage)."""
import sys, subprocess, json, os, argparse
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent)); import rr_long as RL
from v3_build import font, text_c, W, H
ap = argparse.ArgumentParser(); ap.add_argument('wd'); ap.add_argument('out'); ap.add_argument('runs')
ap.add_argument('--A', default='/workspace/crowd-test-3.mp4,ss=0,use=3'); ap.add_argument('--B', default='/workspace/crowd-test-2.mp4,ss=0,use=2,zoom=1.25')
ap.add_argument('--C', default='/workspace/crowd-test-3.mp4,ss=0,use=3,flip=1,zoom=1.4'); ap.add_argument('--slot', type=float, default=3.0)
ap.add_argument('--hard', default='v7_x1_S2'); ap.add_argument('--soft', default='v7_x1_S1')
a = ap.parse_args(); wd = Path(a.wd); out = Path(a.out); ROOT = Path(a.runs); SLOT = a.slot
def grad(h, al=200, top=False):
    g = Image.new('L', (W, h), 0); d = ImageDraw.Draw(g)
    for i in range(h): d.line((0, i, W, i), fill=int(al * ((1 - i / h) if top else (i / h)) ** 1.3))
    return g
# ---------- measured numbers (all from the run files; X = 20 m around the gate point)
H_ = RL.analyze(str(ROOT / a.hard), X=(20,)); S_ = RL.analyze(str(ROOT / a.soft), X=(20,))
GA, BN, BS, OS = H_['routes']['GA'], H_['routes']['BKN'], H_['routes']['BKS'], H_['routes']['OUTS']
r_, _ = RL.load(str(ROOT / a.hard)); T = r_['tracks']
fin = sorted(RL.walker(T, 'GA', j, (20,))['done'] for j in range(24) if RL.walker(T, 'GA', j, (20,))['done'] is not None)
mn = lambda s: int(round(s / 60))
NUM = dict(tsim=H_['tsim'], ga_inside=GA['done'], ga_unfin=GA['unfinished'], ga_inside_min=[mn(x) for x in fin], ga_obs_min=mn(GA['unfinished_obs_min_s']),
           longest_med=mn(GA['longest_stop20_max_s']) , stuck20_med=mn(GA['stuck20_median_s']), stuck20_max=mn(GA['stuck20_max_s']),
           bkn_done=BN['done'], bks_done=BS['done'], bks_med=mn(BS['median_done_s']) if BS['median_done_s'] else None, bks_unfin=BS['unfinished'],
           soft_med=round(S_['routes']['GA']['median_done_s'] / 60, 1), soft_worst=round(S_['routes']['GA']['worst_done_s'] / 60, 1), soft_n=S_['routes']['GA']['done'])
# median of the longest continuous stop (<0.1 m/s, within 20 m of the gate)
import statistics as st
lg = [RL.walker(T, 'GA', j, (20,))['longest'][20] for j in range(24)]; NUM['longest_med'] = mn(st.median(lg)); NUM['longest_max'] = mn(max(lg))
json.dump(NUM, open(wd / 'v7_numbers.json', 'w'), ensure_ascii=False, indent=1); print(NUM)
# ---------- layers
def layer_A():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); L.paste((0, 0, 0, 255), (0, 0), grad(980, 235, True))
    text_c(d, 90, 'ハチ公口に', font(110), (255, 255, 255, 255)); text_c(d, 225, '向かってはいけない', font(100), (255, 80, 70, 255))
    text_c(d, 390, '改札を通るだけで', font(76), (255, 255, 255, 255)); text_c(d, 490, '2時間近く', font(140), (255, 214, 64, 255))
    text_c(d, 690, '引き返せるのは南だけ', font(62), (255, 255, 255, 255))
    text_c(d, H - 250, '渋谷ハロウィンのヤバさを', font(44), (235, 238, 248, 255)); text_c(d, H - 190, '人流シミュレーションしてみた', font(44), (235, 238, 248, 255)); return L
def layer_B():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); L.paste((0, 0, 0, 255), (0, H - 800), grad(800, 235))
    text_c(d, H - 560, '改札を目前に', font(84), (255, 255, 255, 255)); text_c(d, H - 450, 'ラッシュ時の埼京線状態が', font(66), (255, 255, 255, 255))
    text_c(d, H - 340, '連続 約%d分以上' % NUM['longest_med'], font(120), (255, 214, 64, 255)); text_c(d, H - 190, '（24人の中央値）', font(38), (225, 228, 240, 255)); return L
def layer_C():
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); L.paste((0, 0, 0, 255), (0, H - 900), grad(900, 240))
    text_c(d, H - 640, '引き返せるのは南だけ', font(78), (255, 255, 255, 255)); text_c(d, H - 500, '進んだら', font(120), (255, 255, 255, 255)); text_c(d, H - 350, '最後', font(190), (255, 70, 70, 255)); return L
def layer_res():
    L = Image.new('RGBA', (W, H), (10, 10, 18, 255)); d = ImageDraw.Draw(L); n = NUM
    text_c(d, 90, 'シミュレーションの実測', font(62), (255, 255, 255, 255), shadow=False)
    text_c(d, 178, '人出×1＝48,000人・停止90%・改札規制を強めた条件', font(32), (200, 205, 220, 255), shadow=False)
    text_c(d, 224, '（ハチ公像から歩く24人。時間は出発から）', font(30), (170, 178, 196, 255), shadow=False)
    rows = [('ハチ公像 → ハチ公口', '直線 約84m', '約1分で改札の約20m手前へ', (255, 255, 255, 255)),
            ('改札の前で完全に止まる', '連続 約%d分以上' % n['longest_med'], '（中央値。最長 約%d分以上）' % n['longest_max'], (255, 214, 90, 255)),
            ('改札に入れたか', f"{n['ga_unfin']}/24人が入れず", f"{n['ga_obs_min']}分たっても。入れた{n['ga_inside']}人は{n['ga_inside_min'][0]}分・{n['ga_inside_min'][1]}分", (255, 90, 90, 255)),
            ('改札の前から引き返す', f"北 {n['bkn_done']}/24人　南 {n['bks_done']}/24人", f"南の中央値{n['bks_med']}分。ただし{n['bks_unfin']}人は1時間たっても出られず", (255, 150, 90, 255))]
    y = 300
    for k, (h1, big, sm, col) in enumerate(rows):
        d.rounded_rectangle([30, y, W - 30, y + 238], 22, fill=(22, 26, 40, 255) if k % 2 == 0 else (28, 32, 48, 255))
        d.text((60, y + 18), h1, font=font(36), fill=(190, 200, 220, 255)); d.text((60, y + 70), big, font=font(68), fill=col); d.text((60, y + 168), sm, font=font(32), fill=(205, 210, 224, 255)); y += 258
    d.rounded_rectangle([30, y + 10, W - 30, y + 210], 22, fill=(18, 40, 30, 255), outline=(110, 220, 150, 255), width=3)
    text_c(d, y + 34, '規制が弱い条件だと', font(38), (190, 235, 205, 255), shadow=False)
    text_c(d, y + 92, f"改札まで 中央値{n['soft_med']}分（最長{n['soft_worst']}分）", font(50), (110, 230, 150, 255), shadow=False)
    text_c(d, y + 152, '結果は条件で大きく変わります', font(32), (190, 235, 205, 255), shadow=False)
    text_c(d, H - 120, '密度7人/㎡超は「押しつぶされる危険な密度」', font(32), (255, 150, 200, 255), shadow=False); return L
def layer_ass():
    L = Image.new('RGBA', (W, H), (10, 10, 18, 255)); d = ImageDraw.Draw(L); y = 200
    text_c(d, y, '当日は警察・係員の指示に従ってください', font(46), (255, 255, 255, 255), shadow=False); y += 110
    text_c(d, y, '前提（すべて独自シミュレーション上の仮定）', font(40), (255, 214, 90, 255), shadow=False); y += 76
    rows = ['人出：48,000人（区の発表：2019年ピーク約4万人）', '立ち止まる人：90%／動く人は0.5倍速',
            '後ろから毎秒1人が駅へ向かって流入し続ける', 'ハチ公口の改札：毎秒0.3人まで・1200秒のうち900秒閉鎖',
            'ホーム満杯で入場停止：モデルに含むが今回は発動せず', '警察の規制：横断部の全停止120秒を600秒ごと',
            '電車の降車の波：150秒ごと（時刻表ではない）', '速度と密度：Weidmann(1993) 5.4人/㎡で速度ゼロ',
            '「完全に止まる」＝6秒で0.1m/s未満（改札20m以内）', '時間：最大4倍速と早送りで表示（実時間は約2時間）',
            '結果は大きくばらつく／実際の混雑・所要時間とは異なります', '地図：国土交通省 PLATEAU／© OpenStreetMap contributors',
            '地図は上が北。ハチ公像の位置はOSMのデータ']
    for r in rows: text_c(d, y, r, font(31), (214, 216, 226, 255), shadow=False); y += 86
    f = font(26); tw = d.textlength('AI生成イメージ', font=f); d.text((W - tw - 36, H - 64), 'AI生成イメージ', font=f, fill=(190, 190, 200, 255)); return L
layers = {'A': layer_A(), 'B': layer_B(), 'C': layer_C(), 'R': layer_res(), 'S': layer_ass()}
for k, v in layers.items(): v.save(wd / f'L_{k}.png')
def sh(cmd):
    o = cmd[-1]
    if not os.environ.get('FORCE') and o.endswith(('t_a.mp4', 't_b.mp4', 't_c.mp4', 'seg_m1.mp4', 'seg_m2.mp4', 'seg_m3.mp4', 'seg_r.mp4', 'seg_s.mp4')) and Path(o).exists(): return
    subprocess.run(cmd, check=True)
def slot(spec, out_name):
    parts = spec.split(','); path = parts[0]; kv = dict(p.split('=') for p in parts[1:]); ss = float(kv.get('ss', 0)); use = float(kv.get('use', SLOT)); flip = int(kv.get('flip', 0)); zoom = float(kv.get('zoom', 1.2))
    sw, shh = int(1080 * zoom) // 2 * 2, int(1920 * zoom) // 2 * 2; ox, oy = (sw - 1080) // 2, (shh - 1920) // 2; st_ = SLOT / use
    vf = (f"[0:v]setpts={st_}*(PTS-STARTPTS),fps=30,{'hflip,' if flip else ''}scale={sw}:{shh}:flags=lanczos,rotate='0.012*sin(2*PI*0.55*t)+0.004*sin(2*PI*2.3*t)':ow=iw:oh=ih:c=black@0,"
          f"crop=1080:1920:x='{ox}+{0.3 * ox:.0f}*sin(2*PI*0.7*t)+{0.08 * ox:.0f}*sin(2*PI*3.1*t)':y='{oy}+{0.24 * oy:.0f}*sin(2*PI*0.5*t+1)+{0.06 * oy:.0f}*sin(2*PI*3.7*t)',split[a][b];"
          "[b]gblur=sigma=14,format=yuva420p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*clip((0.16*H-Y)/(0.10*H),0,1)'[bb];[a]format=yuva420p[aa];[aa][bb]overlay=0:0,noise=alls=3:allf=t,format=yuv420p[v]")
    sh(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(ss), '-t', str(use), '-i', path, '-an', '-filter_complex', vf, '-map', '[v]', '-t', str(SLOT), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', str(wd / out_name)])
    return wd / out_name
def mp4(pat, name):
    dst = wd / name; sh(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', str(wd / pat), '-vf', 'noise=alls=2:allf=t', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', str(dst)]); return dst
sA, sB, sC = slot(a.A, 't_a.mp4'), slot(a.B, 't_b.mp4'), slot(a.C, 't_c.mp4')
m1, m2, m3 = mp4('m1/f%04d.png', 'seg_m1.mp4'), mp4('m2/f%04d.png', 'seg_m2.mp4'), mp4('m3/f%04d.png', 'seg_m3.mp4')
def still(layer, dur, name):
    dst = wd / name; sh(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', str(wd / layer), '-t', str(dur), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', str(dst)]); return dst
eR, eS = still('L_R.png', 6.4, 'seg_r.mp4'), still('L_S.png', 6.6, 'seg_s.mp4')
segs = [sA, m1, sB, m2, m3, sC, eR, eS]
dur = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(s)])) for s in segs]
XF = .3; inputs = sum([['-i', str(s)] for s in segs], [])
fc = ['[0:v][1:v][2:v][3:v][4:v][5:v]concat=n=6:v=1:a=0,fps=30,settb=1/15360[hc]']   # hard cuts: no map HUD bleeds into a crowd cut
st_ = [0.0]
for d_ in dur[:6]: st_.append(st_[-1] + d_)
t6 = st_[6]
fc.append(f'[hc][6:v]xfade=transition=fade:duration={XF}:offset={t6 - XF:.3f}[xr]'); fc.append(f'[xr][7:v]xfade=transition=fade:duration={XF}:offset={t6 + dur[6] - 2 * XF:.3f}[xs]')
total = t6 + dur[6] + dur[7] - 2 * XF; n = len(segs); fc.append('[xs]format=rgba[b]')
ov = [('A', st_[0] + 0.15, st_[1] - 0.1), ('B', st_[2] + 0.1, st_[3] - 0.1), ('C', st_[5] + 0.1, st_[6] - 0.1)]
for j, (k, s0, e0) in enumerate(ov):
    inputs += ['-loop', '1', '-i', str(wd / f'L_{k}.png')]
    fc.append(f'[{n+j}:v]format=rgba,fade=t=in:st={s0:.2f}:d=0.3:alpha=1,fade=t=out:st={e0-0.25:.2f}:d=0.25:alpha=1[l{k}]')
fc.append('[b][lA]overlay=0:0[o1]'); fc.append('[o1][lB]overlay=0:0[o2]'); fc.append('[o2][lC]overlay=0:0[o3]'); fc.append('[o3]format=yuv420p[v]')
audio = '/workspace/demos/halloween-escape-series/science-sim-v2/bed_s14.wav'
cmd = ['ffmpeg', '-y', '-loglevel', 'error'] + inputs + ['-stream_loop', '-1', '-i', audio, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', f'{n+3}:a', '-t', f'{total:.3f}',
       '-af', f'afade=t=in:st=0:d=0.5,afade=t=out:st={total-1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=7', '-r', '30', '-c:v', 'libx264', '-crf', '26', '-preset', 'medium', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', str(out)]
print('slot starts', [round(x, 2) for x in st_], 'total', round(total, 2)); sh(cmd)
