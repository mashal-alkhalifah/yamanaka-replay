import sys, os, subprocess, pathlib, numpy as np, cairocffi as cairo
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import draw as D

OUT = pathlib.Path(__file__).resolve().parent / "out"; OUT.mkdir(exist_ok=True)

def surface():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, D.W, D.H)
    return s, cairo.Context(s)

def rgb24(surf):
    a = np.ndarray(shape=(D.H, D.W, 4), dtype=np.uint8,
                   buffer=surf.get_data())
    return np.ascontiguousarray(a[:, :, [2, 1, 0]]).tobytes()

def still(name, fn, t, path):
    s, c = surface(); fn(c, t); s.write_to_png(path)

def scene(name, fn, dur):
    tmp = OUT / f".{name}.mp4"
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", f"{D.W}x{D.H}", "-framerate", str(D.FPS),
         "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
         "-pix_fmt", "yuv420p", "-g", "60", str(tmp)], stdin=subprocess.PIPE)
    s, c = surface()
    for i in range(int(dur * D.FPS)):
        fn(c, i / D.FPS)
        p.stdin.write(rgb24(s))
    p.stdin.close()
    if p.wait() != 0: raise SystemExit(f"{name} failed")
    tmp.rename(OUT / f"{name}.mp4")
    print(f"  {name}  {dur:.0f}s")

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for spec in sys.argv[2:]:
            nm, tt = spec.split(":")
            fn = dict((n, f) for n, f, _ in D.SCENES)[nm]
            still(nm, fn, float(tt), str(OUT / f"{nm}_{tt}.png"))
            print(f"  wrote {nm}_{tt}.png")
    else:
        want = sys.argv[2:] or None
        for n, f, d in D.SCENES:
            if want is None or n in want: scene(n, f, d)
