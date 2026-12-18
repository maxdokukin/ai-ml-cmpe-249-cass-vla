"""Max's 60 s video: intro, method, closed-loop demo, results. --subs burns the narration in as subtitles for recording.

    ~/.local/share/cassvla-video/bin/python make_full_video.py out/demo_video/ped_370_mid.json out/demo_video/cutin_133_mid.json OUT.mp4 [--subs]
"""
import json
import subprocess
import sys

import imageio_ffmpeg
from PIL import Image, ImageDraw

import make_video as mv
import render_demo as rd

W, H, FPS = 1920, 1080, 30

# (segment, seconds, narration)
SEGMENTS = [
    ("title", 6.0, "I am Max Dokukin, and my question is: which perception tool should a driving planner call, and when?"),
    ("problem", 10.0, "In unclear scenes, like a hidden pedestrian or an unclear light, tools help. "
                      "But always-on calls all three tools at every decision, and that is costly."),
    ("method", 11.0, "My learned selector looks at the candidate maneuvers, predicts how much each tool would help, "
                     "and calls the best tool only when that gain is above zero."),
    ("ped", 13.0, "Here it runs in the simulator. A pedestrian steps out from behind a parked car. "
                  "With no tools, the car hits them. Ours checks depth three times and stops in time. "
                  "Always-on is safe too, but needs twenty-seven calls."),
    ("cutin", 10.5, "It is not perfect. When the car ahead brakes and cuts in, our selector asks too late and crashes. "
                    "Always-on avoids it."),
    ("results", 9.5, "Over all test runs, a fifth of the tool calls cuts crashes from thirty-three to thirteen percent. "
                     "Always-on reaches five. Closing that gap is next."),
]


def chunks(text, max_words=11):
    out, cur = [], []
    for sent in text.replace(". ", ".|").replace("? ", "?|").split("|"):
        words = sent.split()
        while words:
            take = words[:max_words]
            if len(words) - max_words in (1, 2, 3):
                take = words[:(len(words) + 1) // 2]
            out.append(" ".join(take))
            words = words[len(take):]
    return out


def cues():
    res, t = [], 0.0
    for _, dur, text in SEGMENTS:
        parts = chunks(text)
        n = sum(len(p.split()) for p in parts)
        a, b = t + 0.2, t + dur - 0.2
        x = a
        for p in parts:
            y = x + (b - a) * len(p.split()) / n
            res.append((x, y, p))
            x = y
        t += dur
    return res


def srt_time(s):
    ms = int(round(s * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def draw_sub(img, text):
    d = ImageDraw.Draw(img, "RGBA")
    f = rd.font(42, True)
    w = d.textlength(text, font=f)
    x, y = (W - w) / 2, 975
    d.rounded_rectangle((x - 28, y - 16, x + w + 28, y + 62), 12, fill=(20, 20, 24, 215))
    d.text((x, y), text, font=f, fill=(255, 255, 255))


def intro_scene(fn, dur, writer):
    for k in range(int(round(dur * FPS))):
        t = k / FPS
        c = Image.new("RGB", (W, H), mv.WHITE)
        fn(c, ImageDraw.Draw(c), t)
        a = mv.ease((dur - t) / 0.4)
        if a < 1:
            c = Image.blend(Image.new("RGB", (W, H), mv.WHITE), c, a)
        writer(c)


def main():
    ped, cut, out = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), sys.argv[3]
    subs = "--subs" in sys.argv
    cue = cues()
    with open(out.rsplit(".", 1)[0] + ".srt", "w") as f:
        for i, (a, b, s) in enumerate(cue, 1):
            f.write(f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{s}\n\n")
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    p = subprocess.Popen([ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = [0]
    stills = "--stills" in sys.argv

    def writer(img):
        t = n[0] / FPS
        if subs:
            for a, b, s in cue:
                if a <= t < b:
                    draw_sub(img, s)
        p.stdin.write(img.tobytes())
        n[0] += 1
        if stills and n[0] % 150 == 0:
            img.resize((960, 540)).save(out.rsplit(".", 1)[0] + f"_still_{n[0]:04d}.png")

    dur = {k: d for k, d, _ in SEGMENTS}
    intro_scene(mv.title, dur["title"], writer)
    intro_scene(mv.problem, dur["problem"], writer)
    intro_scene(mv.method, dur["method"], writer)
    rd.segment_ped(ped, writer, hold=dur["ped"] - 10.0)
    rd.segment_cutin(cut, writer)
    rd.segment_results(writer, dur=dur["results"])
    p.stdin.close()
    p.wait()
    print(out, n[0] / FPS, "s")


if __name__ == "__main__":
    main()
