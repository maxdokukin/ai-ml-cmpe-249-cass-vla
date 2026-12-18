"""Render the closed-loop demo clip from record_demo.py output.

    ~/.local/share/cassvla-video/bin/python render_demo.py out/demo_video/ped_370_mid.json out/demo_video/cutin_133_mid.json OUT.mp4
"""
import json
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
TEXT = (31, 35, 40)
GRAY = (95, 102, 112)
MID = (154, 160, 166)
LIGHT = (196, 200, 206)
ROAD = (232, 233, 236)
FILL = (243, 243, 243)
ACCENT = (128, 0, 32)
TINT = (243, 230, 234)
WHITE = (255, 255, 255)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_f = {}
LAYOUT = dict(title=18, sub=66, calls=112, fs=64, badge=205)

LABEL = dict(none="No tools", signed="Learned selector (ours)", always_on="Always-on")
SUB = dict(none="never calls a perception tool", signed="calls one tool only when it predicts a gain",
           always_on="calls all 3 tools at every decision")
TOOLNAME = dict(roi="region check", depth="depth", collision="collision check")


def font(size, bold=False):
    if (size, bold) not in _f:
        _f[(size, bold)] = ImageFont.truetype(BOLD if bold else FONT, size)
    return _f[(size, bold)]


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Panel:
    def __init__(self, rec, box, y_lo, y_hi, x_span, follow, t_start):
        self.rec, self.box = rec, box
        self.frames = rec["frames"]
        self.ep = rec["episode"]
        self.decisions = self.ep["decisions"]
        self.label_w = 520
        self.ly = LAYOUT
        x0, y0, x1, y1 = box
        self.map = (x0 + self.label_w, y0, x1, y1)
        mw, mh = self.map[2] - self.map[0], self.map[3] - self.map[1]
        self.s = min(mw / x_span, mh / (y_hi - y_lo))
        self.y_hi, self.x_span, self.follow = y_hi, x_span, follow
        self.y_mid = (y_lo + y_hi) / 2
        self.t_start = t_start
        self.lanes = [np.array(l["left"] + l["right"][::-1]) for l in rec["lanes"]]
        self.lane_edges = [(np.array(l["left"]), np.array(l["right"])) for l in rec["lanes"]]

    def state(self, t):
        f = t / 0.1
        n = len(self.frames) - 1
        i = int(min(max(f, 0), n))
        j = min(i + 1, n)
        a = min(max(f - i, 0.0), 1.0) if i < n else 0.0
        A, B = self.frames[i], self.frames[j]
        ego = np.array(A["ego"]) * (1 - a) + np.array(B["ego"]) * a
        ego_xy = np.array(A["ego_xy"]) * (1 - a) + np.array(B["ego_xy"]) * a
        if len(A["actors"]) == len(B["actors"]):
            acts = [(x["kind"], np.array(x["poly"]) * (1 - a) + np.array(y["poly"]) * a) for x, y in zip(A["actors"], B["actors"])]
        else:
            acts = [(x["kind"], np.array(x["poly"])) for x in A["actors"]]
        speed = A["speed"] * (1 - a) + B["speed"] * a
        return ego, ego_xy, acts, speed, i >= n

    def xmin(self, t):
        if self.follow:
            _, ego_xy, _, _, _ = self.state(t)
            return ego_xy[0] - 0.25 * self.x_span
        return self.follow_fixed

    def to_px(self, xy, xmin):
        xy = np.asarray(xy, float).reshape(-1, 2)
        mx0, my0, mx1, my1 = self.map
        cy = (my0 + my1) / 2
        px = mx0 + (xy[:, 0] - xmin) * self.s
        py = cy - (xy[:, 1] - self.y_mid) * self.s
        return list(zip(px.tolist(), py.tolist()))

    def last_decision(self, t):
        d = None
        for x in self.decisions:
            if x["t"] <= t + 1e-6:
                d = x
        return d

    def calls_until(self, t):
        return sum(len(x["tools"]) for x in self.decisions if x["t"] <= t + 1e-6)

    def draw(self, c, t, alpha=1.0):
        d = ImageDraw.Draw(c, "RGBA")
        x0, y0, x1, y1 = self.box
        ep = self.ep
        t_end = ep["t_end"]
        tc = ep["t_collision"]
        tt = min(t, t_end)
        ego, ego_xy, acts, speed, ended = self.state(tt)
        xmin = (ego_xy[0] - 0.25 * self.x_span) if self.follow else self.fixed_xmin
        # map
        mx0, my0, mx1, my1 = self.map
        m = Image.new("RGB", (mx1 - mx0, my1 - my0), WHITE)
        md = ImageDraw.Draw(m, "RGBA")
        off = lambda pts: [(p[0] - mx0, p[1] - my0) for p in pts]
        for poly in self.lanes:
            md.polygon(off(self.to_px(poly, xmin)), fill=ROAD)
        for le, ri in self.lane_edges:
            for e in (le, ri):
                pts = off(self.to_px(e, xmin))
                md.line(pts, fill=LIGHT, width=2)
        dec = self.last_decision(tt)
        if dec is not None and not (tc is not None and t >= tc):
            for name, xy in dec["cands"].items():
                if name != dec["chosen"]:
                    md.line(off(self.to_px(np.array(xy)[::3], xmin)), fill=MID + (150,), width=3)
            md.line(off(self.to_px(np.array(dec["cands"][dec["chosen"]])[::3], xmin)), fill=ACCENT + (200,), width=6)
        for kind, poly in acts:
            if kind == "Pedestrian":
                cx, cy = np.mean(poly, 0)
                (px, py), = self.to_px([[cx, cy]], xmin)
                r = 0.55 * self.s
                md.ellipse((px - mx0 - r, py - my0 - r, px - mx0 + r, py - my0 + r), fill=TEXT)
            else:
                md.polygon(off(self.to_px(poly, xmin)), fill=GRAY if "Static" not in kind else MID)
        md.polygon(off(self.to_px(ego, xmin)), fill=ACCENT)
        (ex, ey), = self.to_px([ego_xy], xmin)
        ex, ey = ex - mx0, ey - my0
        # tool-call pulse
        if dec is not None and dec["tools"] and 0 <= t - dec["t"] < 0.9 and not (tc is not None and t >= tc):
            k = (t - dec["t"]) / 0.9
            r = 30 + 90 * k
            md.ellipse((ex - r, ey - r, ex + r, ey + r), outline=ACCENT + (int(255 * (1 - k)),), width=6)
        if tc is not None and t >= tc:
            k = ease((t - tc) / 0.4)
            r = 46
            md.ellipse((ex - r, ey - r, ex + r, ey + r), outline=ACCENT + (int(255 * k),), width=7)
            md.line((ex - 24, ey - 24, ex + 24, ey + 24), fill=ACCENT + (int(255 * k),), width=7)
            md.line((ex - 24, ey + 24, ex + 24, ey - 24), fill=ACCENT + (int(255 * k),), width=7)
        if alpha < 1:
            m = Image.blend(Image.new("RGB", m.size, WHITE), m, alpha)
        c.paste(m, (mx0, my0))
        d.rectangle(self.map, outline=LIGHT, width=2)
        # label column
        ours = self.rec["policy"] == "signed"
        tc_col = mix(WHITE, ACCENT if ours else TEXT, alpha)
        d.rectangle((x0, y0, x0 + 10, y1), fill=mix(WHITE, ACCENT if ours else LIGHT, alpha))
        d.text((x0 + 34, y0 + self.ly['title']), LABEL[self.rec["policy"]], font=font(33, True), fill=tc_col)
        d.text((x0 + 34, y0 + self.ly['sub']), SUB[self.rec["policy"]], font=font(21), fill=mix(WHITE, GRAY, alpha))
        calls = self.calls_until(tt)
        d.text((x0 + 34, y0 + self.ly['calls']), f"{calls}", font=font(self.ly['fs'], True), fill=mix(WHITE, ACCENT if ours else TEXT, alpha))
        nw = d.textlength(f"{calls}", font=font(self.ly['fs'], True))
        d.text((x0 + 44 + nw, y0 + self.ly['calls'] + self.ly['fs'] - 36), "tool calls so far", font=font(26), fill=mix(WHITE, GRAY, alpha))
        yb = y0 + self.ly['badge']
        if tc is not None and t >= tc:
            d.rounded_rectangle((x0 + 34, yb, x0 + 300, yb + 54), 10, fill=mix(WHITE, ACCENT, alpha))
            d.text((x0 + 52, yb + 10), "COLLISION", font=font(30, True), fill=WHITE)
        elif dec is not None and dec["tools"] and t - dec["t"] < 1.0:
            s = "calls " + " + ".join(TOOLNAME[x] for x in dec["tools"])
            if len(dec["tools"]) == 3:
                s = "calls all 3 tools"
            d.rounded_rectangle((x0 + 34, yb, x0 + 34 + d.textlength(s, font=font(26, True)) + 36, yb + 54), 10, fill=mix(WHITE, TINT if ours else FILL, alpha))
            d.text((x0 + 52, yb + 12), s, font=font(26, True), fill=mix(WHITE, ACCENT if ours else TEXT, alpha))
        elif ended and tc is None:
            d.rounded_rectangle((x0 + 34, yb, x0 + 200, yb + 54), 10, fill=mix(WHITE, FILL, alpha))
            d.text((x0 + 52, yb + 10), "no crash", font=font(30, True), fill=mix(WHITE, TEXT, alpha))
        elif dec is not None and self.rec["policy"] == "signed":
            d.text((x0 + 34, yb + 12), "skips the tool", font=font(26), fill=mix(WHITE, GRAY, alpha))
        d.text((mx0 + 14, my0 + 8), f"{speed * 3.6:.0f} km/h", font=font(24), fill=mix(WHITE, GRAY, alpha))


def text_c(d, y, s, size, fill, bold=False):
    w = d.textlength(s, font=font(size, bold))
    d.text(((W - w) / 2, y), s, font=font(size, bold), fill=fill)


def legend(d, y, skip=()):
    x = 520
    items = [("car (ours)", ACCENT, "rect"), ("other car", GRAY, "rect"), ("parked car", MID, "rect"), ("pedestrian", TEXT, "dot"),
             ("chosen path", ACCENT, "line"), ("other options", MID, "line")]
    for name, col, kind in items:
        if name in skip:
            continue
        if kind == "rect":
            d.rectangle((x, y + 6, x + 34, y + 24), fill=col)
        elif kind == "dot":
            d.ellipse((x + 8, y + 4, x + 28, y + 24), fill=col)
        else:
            d.line((x, y + 15, x + 34, y + 15), fill=col, width=5)
        d.text((x + 44, y), name, font=font(22), fill=GRAY)
        x += 44 + d.textlength(name, font=font(22)) + 40


def segment_ped(data, writer, hold=2.0):
    recs = data
    t0, t1 = 0.0, 10.0
    tops = [150, 450, 750]
    panels = []
    for k, p in enumerate(("none", "signed", "always_on")):
        pn = Panel(recs[p], (40, tops[k], 1880, tops[k] + 280), -1.6, 8.4, 48, False, t0)
        pn.fixed_xmin = 0.0
        panels.append(pn)
    total = (t1 - t0) + hold
    for n in range(int(total * FPS)):
        tv = n / FPS
        t = min(t0 + tv, t1)
        c = Image.new("RGB", (W, H), WHITE)
        d = ImageDraw.Draw(c)
        a = ease(tv / 0.5)
        d.text((40, 30), "Demo: a pedestrian steps out from behind a parked car", font=font(44, True), fill=mix(WHITE, TEXT, a))
        d.text((40, 90), f"Same scene, three planners  ·  MetaDrive closed loop  ·  t = {t:4.1f} s", font=font(26), fill=mix(WHITE, GRAY, a))
        for pn in panels:
            pn.draw(c, t, a)
        legend(d, 1042)
        out = 1 - ease((tv - (total - 0.4)) / 0.4)
        if out < 1:
            c = Image.blend(Image.new("RGB", (W, H), WHITE), c, out)
        writer(c)


def segment_cutin(data, writer):
    t0, t1, hold = 3.0, 11.5, 2.0
    tops = [190, 600]
    panels = [Panel(data[p], (40, tops[k], 1880, tops[k] + 360), -2.5, 10.5, 70, True, t0) for k, p in enumerate(("signed", "always_on"))]
    total = (t1 - t0) + hold
    for n in range(int(total * FPS)):
        tv = n / FPS
        t = min(t0 + tv, t1)
        c = Image.new("RGB", (W, H), WHITE)
        d = ImageDraw.Draw(c)
        a = ease(tv / 0.5)
        d.text((40, 30), "Where it still fails: the car ahead brakes and cuts in", font=font(44, True), fill=mix(WHITE, TEXT, a))
        d.text((40, 90), f"Our selector calls a tool too late here; always-on avoids the crash  ·  t = {t:4.1f} s", font=font(26), fill=mix(WHITE, GRAY, a))
        for pn in panels:
            pn.draw(c, t, a)
        legend(d, 1020, skip=("parked car", "pedestrian"))
        out = 1 - ease((tv - (total - 0.4)) / 0.4)
        if out < 1:
            c = Image.blend(Image.new("RGB", (W, H), WHITE), c, out)
        writer(c)


def segment_results(writer, dur=7.0):
    rows = [("No tools", 0.330, "0 calls", LIGHT), ("Learned selector (ours)", 0.129, "0.6 calls", ACCENT), ("Always-on", 0.048, "3 calls", GRAY)]
    for n in range(int(dur * FPS)):
        tv = n / FPS
        c = Image.new("RGB", (W, H), WHITE)
        d = ImageDraw.Draw(c)
        a = ease(tv / 0.5)
        d.text((120, 80), "Over all test runs", font=font(56, True), fill=mix(WHITE, TEXT, a))
        d.text((120, 160), "Collision rate, 200 unseen seeds per scenario type, 6 types, rules fixed before the run (mid noise)",
               font=font(26), fill=mix(WHITE, GRAY, a))
        for i, (name, v, calls, col) in enumerate(rows):
            y = 300 + i * 190
            k = ease((tv - 0.6 - 0.4 * i) / 1.2)
            d.text((120, y + 20), name, font=font(36, True), fill=mix(WHITE, ACCENT if i == 1 else TEXT, a))
            d.text((120, y + 72), calls + " per decision", font=font(26), fill=mix(WHITE, GRAY, a))
            bw = int(900 * v / 0.33 * k)
            d.rectangle((640, y + 20, 640 + max(bw, 2), y + 110), fill=mix(WHITE, col, a))
            if k > 0.05:
                d.text((660 + bw, y + 40), f"{v * 100:.0f}%", font=font(44, True), fill=mix(WHITE, TEXT, k))
        b = ease((tv - 3.5) / 0.6)
        text_c(d, 900, "A fifth of the tool calls removes most of the crashes, but not all of them.", 34, mix(WHITE, ACCENT, b), True)
        out = 1 - ease((tv - (dur - 0.4)) / 0.4)
        if out < 1:
            c = Image.blend(Image.new("RGB", (W, H), WHITE), c, out)
        writer(c)


def main():
    ped, cut, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3]
    stills = "--stills" in sys.argv
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    count = [0]
    snaps = {}

    def writer(img):
        p.stdin.write(img.tobytes())
        count[0] += 1
        if stills and count[0] % 75 == 0:
            snaps[count[0]] = img.resize((960, 540))

    segment_ped(ped, writer)
    segment_cutin(cut, writer)
    segment_results(writer)
    p.stdin.close()
    p.wait()
    print(out, count[0] / FPS, "s")
    for k, im in snaps.items():
        im.save(out.replace(".mp4", f"_still_{k:04d}.png"))


if __name__ == "__main__":
    main()
