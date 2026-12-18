import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figures"
OUT = HERE / "max_method_60s.mp4"

TEXT = (31, 35, 40)
GRAY = (95, 102, 112)
LIGHT = (243, 243, 243)
BORDER = (208, 212, 218)
ACCENT = (128, 0, 32)
WHITE = (255, 255, 255)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(BOLD if bold else FONT, size)
    return _fonts[key]


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def fit(img, max_w, max_h):
    s = min(max_w / img.width, max_h / img.height)
    return img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)


def load(name):
    return Image.open(FIG / name).convert("RGB")


def fade_paste(canvas, img, xy, alpha):
    if alpha <= 0:
        return
    if alpha >= 1:
        canvas.paste(img, xy)
        return
    region = canvas.crop((xy[0], xy[1], xy[0] + img.width, xy[1] + img.height))
    canvas.paste(Image.blend(region, img, alpha), xy)


def text_center(d, y, s, size, fill=TEXT, bold=False):
    f = font(size, bold)
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2, y), s, font=f, fill=fill)


def text_alpha(fill, a):
    return tuple(int(255 + (c - 255) * a) for c in fill)


def header(d, title, sub, t):
    a = ease(t / 0.6)
    d.rectangle((0, 0, 14, H), fill=ACCENT)
    d.text((90, 60), title, font=font(60, True), fill=text_alpha(TEXT, a))
    if sub:
        d.text((90, 140), sub, font=font(34), fill=text_alpha(GRAY, a))


def caption(d, s, t, start, y=960, size=38, color=TEXT):
    a = ease((t - start) / 0.6)
    if a > 0:
        text_center(d, y, s, size, text_alpha(color, a))


def counter(d, x, y, n_calls, label, t, start, accent=False):
    a = ease((t - start) / 0.5)
    if a <= 0:
        return
    col = ACCENT if accent else GRAY
    d.text((x, y), label, font=font(34, True), fill=text_alpha(col, a))
    for i in range(3):
        on = i < n_calls
        box = (x + i * 70, y + 60, x + i * 70 + 54, y + 114)
        d.rounded_rectangle(box, 10, fill=text_alpha(col, a) if on else WHITE,
                            outline=text_alpha(BORDER if not on else col, a), width=3)


SCENES = []
SYNC = dict(problem_y=260, always=3.5, goal=5.0, method_starts=[0.8, 2.6, 4.4, 6.4, 8.6], method_foot=10.0, method_cap=6.6)


def scene(dur):
    def deco(fn):
        SCENES.append((dur, fn))
        return fn
    return deco


@scene(6.0)
def title(c, d, t):
    d.rectangle((0, 0, W, H), fill=ACCENT)
    a = ease(t / 0.8)
    wa = lambda col: tuple(int(ACCENT[i] + (col[i] - ACCENT[i]) * a) for i in range(3))
    text_center(d, 340, "Which perception tool should", 76, wa(WHITE), True)
    text_center(d, 440, "a driving planner call, and when?", 76, wa(WHITE), True)
    b = ease((t - 1.5) / 0.8)
    wb = lambda col: tuple(int(ACCENT[i] + (col[i] - ACCENT[i]) * b) for i in range(3))
    text_center(d, 600, "A learned tool selector  ·  Max Dokukin", 40, wb(WHITE))
    text_center(d, 660, "CASS-VLA  ·  CMPE 249", 34, wb((230, 200, 208)))


SCENE_IMGS = None


@scene(10.0)
def problem(c, d, t):
    global SCENE_IMGS
    if SCENE_IMGS is None:
        SCENE_IMGS = [fit(load(f"joint_scene_{n}.png"), 560, 420)
                      for n in ("pedestrian", "light", "blockage")]
    header(d, "Ambiguous scenes need perception", "Three noisy tools: region of interest, depth, collision check", t)
    labels = ["Occluded pedestrian?", "Which light applies?", "Is the lane blocked?"]
    for i, img in enumerate(SCENE_IMGS):
        a = ease((t - 0.6 - 0.5 * i) / 0.6)
        x = 90 + i * 600
        y = SYNC['problem_y'] + int(40 * (1 - a))
        fade_paste(c, img, (x, y), a)
        if a > 0:
            d.text((x, y + img.height + 16), labels[i], font=font(32), fill=text_alpha(TEXT, a))
    counter(d, 360, SYNC["problem_y"] + 540, 3, "Always-on: 3 calls, every decision", t, SYNC["always"])
    counter(d, 1130, SYNC["problem_y"] + 540, 1 if (t * 2) % 5 < 1 else 0, "Goal: call one tool, only when it pays", t, SYNC["goal"], True)


METHOD = None


@scene(12.0)
def method(c, d, t):
    global METHOD
    if METHOD is None:
        METHOD = fit(load("joint_method.png"), 1760, 600)
    header(d, "Method: the signed selector", "Predict each tool's gain; call the best one only if its gain is above zero", t)
    img = METHOD
    x0, y0 = (W - img.width) // 2, 300
    cuts = [0, 0.222, 0.401, 0.584, 0.767, 1.0]
    starts = SYNC['method_starts']
    for i in range(5):
        a = ease((t - starts[i]) / 0.7)
        if a <= 0:
            continue
        l, r = int(cuts[i] * img.width), int(cuts[i + 1] * img.width)
        part = img.crop((l, 0, r, int(img.height * 0.86)))
        fade_paste(c, part, (x0 + l, y0), a)
    a = ease((t - SYNC['method_foot']) / 0.7)
    if a > 0:
        foot = img.crop((0, int(img.height * 0.86), img.width, img.height))
        fade_paste(c, foot, (x0, y0 + int(img.height * 0.86)), a)
    caption(d, "Trained on signed gains, so it learns when a tool would hurt", t, SYNC['method_cap'], y=900)


OPEN = None


@scene(12.0)
def open_loop(c, d, t):
    global OPEN
    if OPEN is None:
        OPEN = fit(load("joint_open_loop.png"), 1760, 540)
    header(d, "Open loop: accuracy at a fifth of the calls", "Top-1 maneuver accuracy vs calls per decision, three tool-noise levels", t)
    img = OPEN
    x0, y0 = (W - img.width) // 2, 230
    a = ease((t - 0.6) / 4.0)
    if a > 0:
        w = max(1, int(img.width * a))
        c.paste(img.crop((0, 0, w, img.height)), (x0, y0))
    caption(d, "0.6 calls per decision vs 3: within 0.01 accuracy at every noise level", t, 5.5, y=820)
    caption(d, "4 of 4 pre-registered hypotheses pass on fresh seeds", t, 8.0, y=890, color=ACCENT)


CLOSED = None


@scene(12.0)
def closed_loop(c, d, t):
    global CLOSED
    if CLOSED is None:
        CLOSED = fit(load("joint_closed_loop.png"), 1760, 540)
    header(d, "Closed loop: fewer crashes, one weak spot", "Collision rate in MetaDrive, signed selector vs no tools vs always-on", t)
    img = CLOSED
    x0, y0 = (W - img.width) // 2, 230
    plot_bottom = int(img.height * 0.80)
    a = ease((t - 0.6) / 3.0)
    if a > 0:
        c.paste(img.crop((0, plot_bottom, img.width, img.height)), (x0, y0 + plot_bottom))
        top = int(plot_bottom * (1 - a))
        c.paste(img.crop((0, top, img.width, plot_bottom)), (x0, y0 + top))
    caption(d, "vs no tools: collisions down 0.18 to 0.24", t, 4.0, y=820)
    caption(d, "vs always-on: 5 to 8 points more, mostly in lead-brake cut-ins", t, 6.5, y=890, color=ACCENT)


@scene(8.0)
def takeaway(c, d, t):
    header(d, "Takeaway", None, t)
    lines = [
        ("A fifth of the tool calls keeps open-loop accuracy.", TEXT, True),
        ("In closed loop it removes most crashes, not all.", TEXT, True),
        ("Next: fix lead-brake cut-ins.", ACCENT, True),
        ("Simulated tools, one simulator (MetaDrive).", GRAY, False),
    ]
    for i, (s, col, b) in enumerate(lines):
        a = ease((t - 0.5 - 1.2 * i) / 0.6)
        if a > 0:
            d.text((90, 280 + i * 120), s, font=font(52 if b else 40, b), fill=text_alpha(col, a))


def main():
    total = sum(dur for dur, _ in SCENES)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
           "-movflags", "+faststart", str(OUT)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    fade = 0.4
    for dur, fn in SCENES:
        n = int(round(dur * FPS))
        for k in range(n):
            t = k / FPS
            c = Image.new("RGB", (W, H), WHITE)
            fn(c, ImageDraw.Draw(c), t)
            out_a = ease((dur - t) / fade)
            if out_a < 1:
                c = Image.blend(Image.new("RGB", (W, H), WHITE), c, out_a)
            p.stdin.write(c.tobytes())
    p.stdin.close()
    p.wait()
    print(f"{OUT} {total:.1f}s")
    if "--stills" in sys.argv:
        t_acc = 0
        for i, (dur, fn) in enumerate(SCENES):
            c = Image.new("RGB", (W, H), WHITE)
            fn(c, ImageDraw.Draw(c), dur - 0.5)
            c.resize((960, 540)).save(HERE / f"still_{i}.png")


if __name__ == "__main__":
    main()
