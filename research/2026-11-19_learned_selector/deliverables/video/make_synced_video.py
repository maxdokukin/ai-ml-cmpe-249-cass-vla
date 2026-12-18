"""Max's final video: the slides and demo timed to his recorded narration, his camera in the top-right corner.

    ~/.local/share/cassvla-video/bin/python make_synced_video.py PED.json CUTIN.json CAMERA.mp4 OUT.mp4

Segment boundaries and sync points are times in the camera recording, read off a word-level transcript (faster-whisper small.en).
"""
import json
import os
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

import make_video as mv
import render_demo as rd

W, H, FPS = 1920, 1080, 30
FF = imageio_ffmpeg.get_ffmpeg_exe()

T0, T1 = 1.6, 65.6                         # cut of the camera recording that is used
BOUNDS = [1.6, 9.6, 19.5, 30.4, 44.45, 55.0, 65.6]   # title | problem | method | pedestrian | cut-in | results

PIP_W, PIP_H, PIP_X, PIP_Y = 384, 288, 1516, 16
CROP = "crop=960:720:540:0"


def local(t_audio, seg):
    return t_audio - BOUNDS[seg]


def piecewise(xs, ys):
    return lambda x: float(np.interp(x, xs, ys))


def fade_out(c, tv, total):
    out = 1 - mv.ease((tv - (total - 0.4)) / 0.4)
    return c if out >= 1 else Image.blend(Image.new("RGB", (W, H), rd.WHITE), c, out)


def seg_intro(fn, dur, writer):
    for k in range(int(round(dur * FPS))):
        t = k / FPS
        c = Image.new("RGB", (W, H), mv.WHITE)
        fn(c, ImageDraw.Draw(c), t)
        writer(fade_out(c, t, dur))


def seg_ped(data, dur, writer):
    hit = local(36.82, 3)                   # "the car hits them"
    simt = piecewise([0.0, hit, hit + 2.0], [0.8, 8.0, 10.0])
    tops, h = [320, 562, 804], 230
    panels = []
    for k, p in enumerate(("none", "signed", "always_on")):
        pn = rd.Panel(data[p], (40, tops[k], 1880, tops[k] + h), -1.6, 8.4, 48, False, 0.0)
        pn.fixed_xmin = 0.0
        pn.ly = dict(title=10, sub=52, calls=82, fs=56, badge=166)
        panels.append(pn)
    for n in range(int(round(dur * FPS))):
        tv = n / FPS
        t = simt(tv)
        c = Image.new("RGB", (W, H), rd.WHITE)
        d = ImageDraw.Draw(c)
        a = mv.ease(tv / 0.5)
        d.text((40, 30), "Demo: a pedestrian steps out from behind a parked car", font=rd.font(44, True), fill=rd.mix(rd.WHITE, rd.TEXT, a))
        d.text((40, 90), "Same scene, three planners  ·  MetaDrive closed loop", font=rd.font(26), fill=rd.mix(rd.WHITE, rd.GRAY, a))
        d.text((40, 140), f"t = {t:4.1f} s", font=rd.font(30, True), fill=rd.mix(rd.WHITE, rd.GRAY, a))
        for pn in panels:
            pn.draw(c, t, a)
        rd.legend(d, 1046)
        writer(fade_out(c, tv, dur))


def seg_cutin(data, dur, writer):
    crash = local(52.48, 4)                 # "too late and crashes"
    simt = piecewise([0.0, crash, crash + 1.6], [3.0, 9.9, 11.5])
    tops, h = [330, 690], 330
    panels = [rd.Panel(data[p], (40, tops[k], 1880, tops[k] + h), -2.5, 10.5, 70, True, 0.0) for k, p in enumerate(("signed", "always_on"))]
    for n in range(int(round(dur * FPS))):
        tv = n / FPS
        t = simt(tv)
        c = Image.new("RGB", (W, H), rd.WHITE)
        d = ImageDraw.Draw(c)
        a = mv.ease(tv / 0.5)
        d.text((40, 30), "Where it still fails: the car ahead brakes and cuts in", font=rd.font(44, True), fill=rd.mix(rd.WHITE, rd.TEXT, a))
        d.text((40, 90), "Our selector calls a tool too late here; always-on avoids the crash", font=rd.font(26), fill=rd.mix(rd.WHITE, rd.GRAY, a))
        d.text((40, 140), f"t = {t:4.1f} s", font=rd.font(30, True), fill=rd.mix(rd.WHITE, rd.GRAY, a))
        for pn in panels:
            pn.draw(c, t, a)
        rd.legend(d, 1036, skip=("parked car", "pedestrian"))
        writer(fade_out(c, tv, dur))


def seg_results(dur, writer):
    starts = [0.6, local(59.74, 5) - 0.6, local(62.36, 5) - 0.6]      # bars land on "13%" and "5%"
    cap = local(63.10, 5)                                              # "and closing the gap is next"
    rows = [("No tools", 0.330, "0 calls", rd.LIGHT), ("Learned selector (ours)", 0.129, "0.6 calls", rd.ACCENT), ("Always-on", 0.048, "3 calls", rd.GRAY)]
    for n in range(int(round(dur * FPS))):
        tv = n / FPS
        c = Image.new("RGB", (W, H), rd.WHITE)
        d = ImageDraw.Draw(c)
        a = mv.ease(tv / 0.5)
        d.text((120, 80), "Over all test runs", font=rd.font(56, True), fill=rd.mix(rd.WHITE, rd.TEXT, a))
        d.text((120, 160), "Collision rate, 200 unseen seeds per scenario type, 6 types, rules fixed before the run (mid noise)",
               font=rd.font(26), fill=rd.mix(rd.WHITE, rd.GRAY, a))
        for i, (name, v, calls, col) in enumerate(rows):
            y = 340 + i * 180
            k = mv.ease((tv - starts[i]) / 1.0)
            d.text((120, y + 20), name, font=rd.font(36, True), fill=rd.mix(rd.WHITE, rd.ACCENT if i == 1 else rd.TEXT, a))
            d.text((120, y + 72), calls + " per decision", font=rd.font(26), fill=rd.mix(rd.WHITE, rd.GRAY, a))
            bw = int(900 * v / 0.33 * k)
            d.rectangle((640, y + 20, 640 + max(bw, 2), y + 110), fill=rd.mix(rd.WHITE, col, a))
            if k > 0.05:
                d.text((660 + bw, y + 40), f"{v * 100:.0f}%", font=rd.font(44, True), fill=rd.mix(rd.WHITE, rd.TEXT, k))
        b = mv.ease((tv - cap) / 0.6)
        rd.text_c(d, 920, "A fifth of the tool calls removes most of the crashes, but not all of them.", 34, rd.mix(rd.WHITE, rd.ACCENT, b), True)
        writer(fade_out(c, tv, dur))


def main():
    ped, cut = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
    cam, out = sys.argv[3], sys.argv[4]
    stills = "--stills" in sys.argv
    mv.SYNC.update(problem_y=330, always=local(14.46, 1), goal=local(17.64, 1),
                   method_starts=[0.4, local(21.5, 2), local(22.78, 2), local(25.58, 2), local(27.94, 2)],
                   method_foot=local(28.76, 2), method_cap=local(26.4, 2))
    face = subprocess.Popen([FF, "-loglevel", "error", "-ss", str(T0), "-t", str(T1 - T0), "-i", cam, "-vf", f"{CROP},scale={PIP_W}:{PIP_H},fps={FPS}",
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    silent = out.rsplit(".", 1)[0] + "_noaudio.mp4"
    enc = subprocess.Popen([FF, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", silent], stdin=subprocess.PIPE)
    n = [0]
    last = [None]

    def writer(img):
        buf = face.stdout.read(PIP_W * PIP_H * 3)
        if len(buf) == PIP_W * PIP_H * 3:
            last[0] = Image.frombytes("RGB", (PIP_W, PIP_H), buf)
        if last[0] is not None:
            d = ImageDraw.Draw(img, "RGBA")
            d.rectangle((PIP_X - 4, PIP_Y - 4, PIP_X + PIP_W + 3, PIP_Y + PIP_H + 3), fill=(255, 255, 255))
            img.paste(last[0], (PIP_X, PIP_Y))
        enc.stdin.write(img.tobytes())
        n[0] += 1
        if stills and n[0] % 120 == 0:
            img.resize((960, 540)).save(out.rsplit(".", 1)[0] + f"_still_{n[0]:04d}.png")

    durs = [b - a for a, b in zip(BOUNDS, BOUNDS[1:])]
    seg_intro(mv.title, durs[0], writer)
    seg_intro(mv.problem, durs[1], writer)
    seg_intro(mv.method, durs[2], writer)
    seg_ped(ped, durs[3], writer)
    seg_cutin(cut, durs[4], writer)
    seg_results(durs[5], writer)
    enc.stdin.close()
    enc.wait()
    face.stdout.close()
    face.wait()
    subprocess.run([FF, "-y", "-loglevel", "error", "-i", silent, "-ss", str(T0), "-t", str(T1 - T0), "-i", cam,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    os.remove(silent)
    print(out, n[0] / FPS, "s")


if __name__ == "__main__":
    main()
