"""Frame drawing for the MISBAR explainer. Pure functions of (ctx, t)."""
import json, math, pathlib, cairocffi as cairo

W, H, FPS = 1920, 1080, 30
BG       = (0.969, 0.973, 0.980)
INK      = (0.067, 0.094, 0.153)   # charcoal #111827
BLUE     = (0.114, 0.306, 0.847)   # royal blue #1D4ED8
BLUE_DIM = (0.80, 0.855, 0.976)
GREY     = (0.612, 0.639, 0.686)
GREY_LT  = (0.878, 0.890, 0.910)
RED      = (0.863, 0.149, 0.149)   # the hidden recipe
RED_DIM  = (0.988, 0.886, 0.886)
WHITE    = (1, 1, 1)
MATH     = "DejaVu Sans"   # Inter has no U+2229

TR = json.load(open("str(pathlib.Path(__file__).resolve().parent / "trace.json")"))
TRUTH, TRACE = set(TR["truth"]), TR["trace"]

def bg(ctx):
    ctx.set_source_rgb(*BG); ctx.paint()

def text(ctx, s, x, y, size, col=INK, bold=False, align="left",
         family="Inter", alpha=1.0, spacing=0.0):
    ctx.select_font_face(family, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    if spacing:
        total = sum(ctx.text_extents(c)[4] + spacing for c in s) - spacing
    else:
        total = ctx.text_extents(s)[4]
    if align == "center": x -= total / 2
    elif align == "right": x -= total
    ctx.set_source_rgba(*col, alpha)
    if spacing:
        cx = x
        for c in s:
            ctx.move_to(cx, y); ctx.show_text(c)
            cx += ctx.text_extents(c)[4] + spacing
    else:
        ctx.move_to(x, y); ctx.show_text(s)
    return total

def circle(ctx, x, y, r, col, alpha=1.0, fill=True, lw=3.0):
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*col, alpha)
    if fill: ctx.fill()
    else: ctx.set_line_width(lw); ctx.stroke()

def rrect(ctx, x, y, w, h, r, col, alpha=1.0, fill=True, lw=2.0):
    ctx.new_path()
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi/2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3*math.pi/2)
    ctx.close_path()
    ctx.set_source_rgba(*col, alpha)
    if fill: ctx.fill()
    else: ctx.set_line_width(lw); ctx.stroke()

def ease(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

def seg(t, a, b):
    """0 before a, eased 0->1 across [a,b], 1 after."""
    return 0.0 if t < a else (1.0 if t >= b else ease((t - a) / (b - a)))

def appear(t, a, d=0.45):
    return seg(t, a, a + d)

def lerp(c1, c2, u):
    return tuple(p + (q - p) * u for p, q in zip(c1, c2))

def header(ctx, s, alpha=1.0):
    text(ctx, s.upper(), 120, 128, 26, BLUE, bold=True, alpha=alpha, spacing=3.2)
    ctx.set_source_rgba(*GREY_LT, alpha)
    ctx.rectangle(120, 152, 1680, 2); ctx.fill()

def footer(ctx, s, alpha=0.65):
    text(ctx, s, 120, 1010, 22, GREY, alpha=alpha)

# 24 candidate factors, 8 x 3
GX, GY, GS = 420, 330, 128
def node_xy(i):
    return GX + (i % 8) * GS, GY + (i // 8) * GS

# ---------------------------------------------------------------- scenes

def s1_title(ctx, t):
    bg(ctx)
    a = appear(t, 0.2, 0.9)
    text(ctx, "Finding a four-factor recipe", W/2, 470, 86, INK, bold=True,
         align="center", family="Inter Display", alpha=a)
    b = appear(t, 0.9, 0.9)
    text(ctx, "Bayesian adaptive experimental design, in 90 seconds",
         W/2, 552, 38, GREY, align="center", alpha=b)
    c = appear(t, 1.7, 0.8)
    ctx.set_source_rgba(*BLUE, c); ctx.rectangle(W/2 - 60, 620, 120, 4); ctx.fill()
    text(ctx, "M. S. Alkhalifah  ·  KACST", W/2, 700, 26, GREY,
         align="center", alpha=c)

def s2_problem(ctx, t):
    bg(ctx); header(ctx, "The problem", appear(t, 0.1))
    text(ctx, "Twenty-four candidate factors.", 120, 232, 44, INK,
         bold=True, alpha=appear(t, 0.4))
    reveal = appear(t, 3.4, 1.0)
    for i in range(24):
        x, y = node_xy(i)
        app = appear(t, 0.9 + 0.045 * i, 0.4)
        if app <= 0: continue
        hit = i in TRUTH
        col = lerp(GREY_LT, RED_DIM, reveal) if hit else GREY_LT
        circle(ctx, x, y, 44 * app, col)
        circle(ctx, x, y, 44 * app, lerp(GREY, RED, reveal) if hit else GREY,
               fill=False, lw=3, alpha=app)
        text(ctx, str(i), x, y + 11, 28,
             lerp(GREY, RED, reveal) if hit else GREY,
             bold=hit and reveal > 0.5, align="center", alpha=app)
    if reveal > 0:
        text(ctx, "Four of them, together, reprogram the cell.",
             120, 700, 40, RED, bold=True, alpha=reveal)
        text(ctx, "Any three of them together give a tenth of the effect. Any two give nothing.",
             120, 756, 32, GREY, alpha=appear(t, 4.4))
    if t > 6.2:
        a = appear(t, 6.4, 0.8)
        text(ctx, "Which four?", 120, 868, 40, INK, bold=True, alpha=a)
        n = int(10626 * ease(min(1.0, (t - 6.9) / 2.0)))
        text(ctx, f"{n:,}", 560, 872, 64, BLUE, bold=True,
             family="Inter Display", alpha=appear(t, 6.9))
        text(ctx, "possible recipes  ·  C(24,4)", 800, 868, 32, GREY,
             alpha=appear(t, 7.4))
    footer(ctx, "The hidden recipe is drawn afresh for every replicate.",
           0.6 * appear(t, 10.0))

def _assay_panel(ctx, x, y, label, n_in, colonies, col, a, note):
    rrect(ctx, x, y, 480, 300, 18, WHITE, a)
    rrect(ctx, x, y, 480, 300, 18, GREY_LT, a, fill=False, lw=2)
    text(ctx, label, x + 32, y + 56, 30, INK, bold=True, alpha=a)
    for i in range(4):
        circle(ctx, x + 48 + i * 46, y + 104, 18,
               col if i < n_in else GREY_LT, a)
    text(ctx, note, x + 32, y + 168, 26, GREY, alpha=a)
    for i in range(colonies):
        ang = i * 2.399963
        rr = 46 * math.sqrt((i + 0.5) / max(1, colonies))
        circle(ctx, x + 240 + rr * math.cos(ang), y + 246 + rr * math.sin(ang),
               5.5, BLUE, 0.85 * a)
    if colonies == 0:
        text(ctx, "no colonies", x + 240, y + 254, 26, GREY,
             align="center", alpha=a)

def s3_assay(ctx, t):
    bg(ctx); header(ctx, "What one experiment returns", appear(t, 0.1))
    text(ctx, "Transduce a pool of factors. Count the colonies.",
         120, 232, 44, INK, bold=True, alpha=appear(t, 0.35))
    a = appear(t, 1.3, 0.9)
    base = "\u03bb(S)  =  B \u00b7 f(|S \u2229 R|) \u00b7 e"
    wbase = text(ctx, base, 120, 334, 46, INK, alpha=a, family=MATH)
    text(ctx, "\u2212\u03b4\u00b7max(0, |S|\u2212k)", 128 + wbase, 310, 26, INK,
         alpha=a, family=MATH)
    text(ctx, "f ( \u00b7 )   how much of the recipe the pool contains",
         150, 392, 26, BLUE, alpha=appear(t, 2.1), family=MATH)
    text(ctx, "e \u207b \u02e3   a penalty for pools larger than the recipe",
         150, 434, 26, BLUE, alpha=appear(t, 2.7), family=MATH)
    _assay_panel(ctx, 120, 470, "All four present", 4, 34, RED,
                 appear(t, 3.6), "full efficiency")
    _assay_panel(ctx, 720, 470, "One short", 3, 4, RED,
                 appear(t, 5.2), "\u03c1 = 0.10 of it")
    _assay_panel(ctx, 1320, 470, "Two or more short", 2, 0, RED,
                 appear(t, 6.8), "nothing")
    text(ctx, "Counts are Poisson draws, so repeating the same pool disagrees \u2014 "
              "exactly as bench replicates do.",
         120, 866, 30, GREY, alpha=appear(t, 8.6))
    text(ctx, "A zero is not a failed experiment. It rules out every recipe "
              "the pool contained.",
         120, 912, 30, INK, bold=True, alpha=appear(t, 10.6))
    footer(ctx, "Constants fitted to the figures of Takahashi & Yamanaka (2006).",
           0.6 * appear(t, 12.6))

def s4_historical(ctx, t):
    bg(ctx); header(ctx, "The 2006 protocol", appear(t, 0.1))
    text(ctx, "Every experiment chosen in advance.", 120, 232, 44, INK,
         bold=True, alpha=appear(t, 0.35))
    shown = int(min(61, max(0, (t - 1.0) * 14)))
    for i in range(shown):
        c, r = i % 16, i // 16
        rrect(ctx, 120 + c * 106, 320 + r * 92, 86, 68, 10, BLUE_DIM)
        text(ctx, str(i + 1), 163 + c * 106, 362 + r * 92, 24, BLUE,
             align="center")
    if t > 1.0:
        text(ctx, f"{shown}", 120, 790, 92, BLUE, bold=True,
             family="Inter Display")
        text(ctx, "experiments", 300, 782, 36, GREY)
    text(ctx, "2n + 13 = 61.  Twenty-four of them test a single factor, "
              "which can never succeed.",
         120, 880, 32, INK, alpha=appear(t, 5.6))
    footer(ctx, "Non-adaptive: nothing it sees changes what it does next.",
           0.6 * appear(t, 7.0))

def _cycle(ctx, cx, cy, r, phase, a):
    steps = [("posterior over 10,626", -90), ("score candidate pools", 0),
             ("run the best pool", 90), ("update", 180)]
    ctx.new_path(); ctx.set_source_rgba(*GREY_LT, a)
    ctx.set_line_width(3); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.stroke()
    ang = -math.pi/2 + phase * 2 * math.pi
    ctx.new_path(); ctx.set_source_rgba(*BLUE, a); ctx.set_line_width(6)
    ctx.arc(cx, cy, r, -math.pi/2, ang); ctx.stroke()
    for label, deg in steps:
        th = math.radians(deg)
        x, y = cx + r * math.cos(th), cy + r * math.sin(th)
        live = abs(((phase * 360 - 270 - deg + 180) % 360) - 180) < 46
        circle(ctx, x, y, 17, BLUE if live else GREY_LT, a)
        tx = "center" if deg in (-90, 90) else ("left" if deg == 0 else "right")
        ox = 0 if deg in (-90, 90) else (34 if deg == 0 else -34)
        oy = -34 if deg == -90 else (52 if deg == 90 else 8)
        text(ctx, label, x + ox, y + oy, 27, INK if live else GREY,
             bold=live, align=tx, alpha=a)

def s5_loop(ctx, t):
    bg(ctx); header(ctx, "Choosing the next experiment", appear(t, 0.1))
    text(ctx, "Each round, pick the pool that is expected to be most informative.",
         120, 232, 42, INK, bold=True, alpha=appear(t, 0.35))
    a = appear(t, 1.0, 0.8)
    _cycle(ctx, 480, 600, 200, (max(0.0, t - 1.2) / 2.6) % 1.0, a)
    k = max(0, min(len(TRACE), int((t - 2.0) / 1.55) + 1)) if t > 2.0 else 0
    b = appear(t, 2.0, 0.6)
    text(ctx, "A real run", 1010, 330, 32, INK, bold=True, alpha=b)
    for j in range(k):
        r = TRACE[j]
        yy = 380 + j * 52
        text(ctx, f"{r['round']:2d}", 1010, yy, 26, GREY)
        text(ctx, f"pool of {len(r['pool']):2d}", 1066, yy, 26, INK)
        zero = r["observed"] == 0
        text(ctx, f"{r['observed']:3d} colonies", 1250, yy, 26,
             RED if zero else BLUE, bold=zero)
        bw = 300 * r["max_post"]
        rrect(ctx, 1460, yy - 20, 300, 26, 6, GREY_LT)
        rrect(ctx, 1460, yy - 20, max(3, bw), 26, 6,
              BLUE if r["max_post"] < 0.95 else RED)
        text(ctx, f"{r['max_post']:.3f}", 1778, yy, 24, GREY)
    if k >= len(TRACE):
        c = appear(t, 2.0 + 1.55 * len(TRACE), 0.8)
        text(ctx, "belief in the leading recipe passes 0.95  \u2192  stop",
             1010, 380 + len(TRACE) * 52 + 26, 28, RED, bold=True, alpha=c)
        text(ctx, "Ten experiments. The recipe is correct.",
             1010, 380 + len(TRACE) * 52 + 74, 28, INK, alpha=c)
    footer(ctx, "Trace captured from this repository, run 4, hidden recipe "
                "{2, 7, 13, 19}.", 0.6 * appear(t, 18.0))

_POOL, _N, _K = 14, 24, 4
_CNT = [math.comb(_POOL, o) * math.comb(_N - _POOL, _K - o) for o in range(5)]
_TOT = sum(_CNT)
_NDOT = 700
_BINN = [max(1, round(_NDOT * c / _TOT)) for c in _CNT]
_COLS = [4, 11, 17, 16, 9]
_CX = [250, 560, 950, 1350, 1690]
_SP, _TOP = 15, 470

def _targets():
    out = []
    for g, (n, cols, cx) in enumerate(zip(_BINN, _COLS, _CX)):
        w = (cols - 1) * _SP
        for i in range(n):
            out.append((g, cx - w / 2 + (i % cols) * _SP,
                        _TOP + (i // cols) * _SP))
    return out

TARGETS = _targets()
START = [(155 + (i % 50) * 33, 300 + (i // 50) * 26) for i in range(len(TARGETS))]

def s6_collapse(ctx, t):
    bg(ctx); header(ctx, "Why this stays cheap", appear(t, 0.1))
    text(ctx, "Most of those 10,626 recipes are indistinguishable.",
         120, 232, 44, INK, bold=True, alpha=appear(t, 0.35))
    text(ctx, "Test one pool of 14 factors. Group every recipe by how many of "
              "its four the pool contains \u2014 the overlap |S \u2229 h|.",
         120, 300, 30, GREY, alpha=appear(t, 1.4), family=MATH)
    move = seg(t, 3.2, 6.6)
    for idx, (g, x1, y1) in enumerate(TARGETS):
        a0 = appear(t, 1.9 + 0.0012 * idx, 0.3)
        if a0 <= 0: continue
        x0, y0 = START[idx]
        x, y = x0 + (x1 - x0) * move, y0 + (y1 - y0) * move
        col = lerp(GREY_LT, (0.898, 0.455, 0.455) if g == 4
                   else (0.498, 0.624, 0.925), move)
        circle(ctx, x, y, 6, col, a0)
    if move > 0.2:
        for g, cx in enumerate(_CX):
            c = RED if g == 4 else BLUE
            text(ctx, str(g), cx, 404, 34, c, bold=True, align="center",
                 alpha=move, family=MATH)
            text(ctx, f"{100 * _CNT[g] / _TOT:.1f}%", cx, 438, 24, GREY,
                 align="center", alpha=move)
    d = appear(t, 7.4, 0.8)
    text(ctx, "Two recipes in the same group produce the same count "
              "distribution.", 120, 790, 32, GREY, alpha=d)
    text(ctx, "No experiment can tell them apart.", 120, 834, 32, GREY,
         alpha=appear(t, 8.4))
    e = appear(t, 10.4, 1.0)
    if e > 0:
        rrect(ctx, 120, 866, 1680, 134, 16, WHITE, e)
        rrect(ctx, 120, 866, 1680, 134, 16, BLUE, e, fill=False, lw=3)
        text(ctx, "So the whole calculation collapses to k + 1 = 5 classes.",
             160, 922, 34, INK, bold=True, alpha=e)
        text(ctx, "Choosing an experiment costs the same whether the posterior "
                  "spans ten hypotheses or ten thousand.",
             160, 970, 30, BLUE, alpha=appear(t, 11.6))

def s7_result(ctx, t):
    bg(ctx); header(ctx, "The result", appear(t, 0.1))
    text(ctx, "Wet-lab experiments to recover the recipe.", 120, 232, 44, INK,
         bold=True, alpha=appear(t, 0.35))
    g1 = seg(t, 1.0, 2.6); g2 = seg(t, 2.0, 3.6)
    base, top = 820, 330
    for val, gx, gg, col, lab in ((61, 420, g1, GREY, "2006 protocol"),
                                  (8, 1180, g2, BLUE, "adaptive design")):
        hgt = (base - top) * (val / 61) * gg
        rrect(ctx, gx - 150, base - hgt, 300, hgt, 10, col)
        text(ctx, lab, gx, base + 52, 32, INK, align="center", alpha=gg)
        if gg > 0.6:
            text(ctx, str(val), gx, base - hgt - 28, 56, col, bold=True,
                 align="center", family="Inter Display")
    text(ctx, "Median 6 to 10, over 300 independent replicates, "
              "95% bootstrap interval of a single experiment.",
         120, 930, 32, GREY, alpha=appear(t, 4.6))
    footer(ctx, "The saving comes from choosing each experiment, not from "
                "the inference alone: random pools with identical updating "
                "do far worse.", 0.6 * appear(t, 6.4))

def s8_caveat(ctx, t):
    bg(ctx)
    a = appear(t, 0.2, 0.9)
    text(ctx, "This is a methodological study on a simulator,",
         W/2, 450, 52, INK, bold=True, align="center", alpha=a,
         family="Inter Display")
    text(ctx, "not a biological result.", W/2, 520, 52, RED, bold=True,
         align="center", alpha=appear(t, 0.8), family="Inter Display")
    text(ctx, "The oracle is a calibrated model of a selection assay, "
              "not an assay.",
         W/2, 606, 32, GREY, align="center", alpha=appear(t, 1.6))
    b = appear(t, 2.6, 0.9)
    ctx.set_source_rgba(*BLUE, b); ctx.rectangle(W/2 - 60, 676, 120, 4); ctx.fill()
    text(ctx, "github.com/mashal-alkhalifah/yamanaka-replay",
         W/2, 744, 28, BLUE, align="center", alpha=b)
    text(ctx, "M. S. Alkhalifah  ·  KACST", W/2, 800, 24, GREY,
         align="center", alpha=b)

SCENES = [("s1_title", s1_title, 4.0), ("s2_problem", s2_problem, 13.0),
          ("s3_assay", s3_assay, 15.0), ("s4_historical", s4_historical, 9.0),
          ("s5_loop", s5_loop, 21.0), ("s6_collapse", s6_collapse, 19.0),
          ("s7_result", s7_result, 10.0), ("s8_caveat", s8_caveat, 7.0)]
