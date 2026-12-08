import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Polygon, Rectangle
plt.rcParams['font.family'] = 'Liberation Sans'
W, H = 159, 92
f = plt.figure(figsize=(W / 25.4, H / 25.4)); ax = f.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.axis('off')
NAVY = '#1d3557'; INK = '#1b1b1b'; MUTED = '#55544f'
GREY, GREY_L, GREY_XL = '#6b6a66', '#d9d8d3', '#f6f6f4'
BLUE, BLUE_L, BLUE_XL = '#2a78d6', '#cfe0f7', '#f1f6fd'
ORA, ORA_L, ORA_XL = '#d0632b', '#f6d2c0', '#fdf1ea'
GRN, GRN_L, GRN_XL = '#1d7a4f', '#cfe9dc', '#eef8f2'
PUR, PUR_L, PUR_XL = '#6a4fb3', '#ddd4f2', '#f5f2fc'
LINE = '#8a8984'

def card(x, y, w, h, fc, ec, lw=0.8, r=1.6, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, zorder=z))
def txt(x, y, s, size=6.0, color=INK, weight='normal', ha='center', va='center', **k):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, zorder=8, linespacing=1.25, **k)
def line(xs, ys, c=LINE, lw=0.9): ax.plot(xs, ys, color=c, lw=lw, zorder=(6.5 if c == 'white' else 3), solid_capstyle='round', solid_joinstyle='round')
def arrow(p0, p1, c=LINE, lw=0.9):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=6.5, color=c, lw=lw, zorder=3, shrinkA=0, shrinkB=0))
def badge(cx, cy, r, fc): ax.add_patch(Circle((cx, cy), r, fc=fc, ec='white', lw=0.9, zorder=5))

# ---- icons (white on coloured badge) ----
def ic_cap(cx, cy, s):
    ax.add_patch(Polygon([(cx - s*.55, cy + s*.12), (cx, cy + s*.38), (cx + s*.55, cy + s*.12), (cx, cy - s*.14)], fc='white', ec='none', zorder=6))
    ax.add_patch(Polygon([(cx - s*.32, cy + s*.0), (cx + s*.32, cy + s*.0), (cx + s*.32, cy - s*.30), (cx, cy - s*.42), (cx - s*.32, cy - s*.30)], fc='white', ec='none', zorder=6, alpha=0.85))
    line([cx + s*.45, cx + s*.45], [cy + s*.08, cy - s*.28], c='white', lw=0.7)
def ic_sliders(cx, cy, s):
    for k, pos in zip((-1, 0, 1), (-.2, .25, -.05)):
        yy = cy + k * s * .28; line([cx - s*.45, cx + s*.45], [yy, yy], c='white', lw=0.8)
        ax.add_patch(Circle((cx + pos * s, yy), s * .1, fc='white', ec='none', zorder=7))
def ic_tree(cx, cy, s):
    pts = [(cx, cy + s*.35), (cx - s*.3, cy), (cx + s*.3, cy), (cx - s*.45, cy - s*.35), (cx - s*.15, cy - s*.35), (cx + s*.3, cy - s*.35)]
    for a, b in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5)]: line([pts[a][0], pts[b][0]], [pts[a][1], pts[b][1]], c='white', lw=0.7)
    for p in pts: ax.add_patch(Circle(p, s * .09, fc='white', ec='none', zorder=7))
def ic_net(cx, cy, s):
    L = [[cy + s*.3, cy - s*.3], [cy + s*.38, cy, cy - s*.38], [cy]]; xs = [cx - s*.4, cx, cx + s*.4]
    for i in range(2):
        for ya in L[i]:
            for yb in L[i + 1]: line([xs[i], xs[i + 1]], [ya, yb], c='white', lw=0.45)
    for x, ys in zip(xs, L):
        for yy in ys: ax.add_patch(Circle((x, yy), s * .09, fc='white', ec='none', zorder=7))
def ic_avg(cx, cy, s):
    for k, h in zip((-1, 0, 1), (.45, .7, .55)):
        ax.add_patch(Rectangle((cx + k*s*.28 - s*.09, cy - s*.35), s*.18, s*h, fc='white', ec='none', zorder=6))
    line([cx - s*.5, cx + s*.5], [cy + s*.05, cy + s*.05], c='white', lw=0.8)
def ic_layers(cx, cy, s):
    for k in range(3):
        yy = cy - s*.3 + k * s*.28
        ax.add_patch(Polygon([(cx - s*.45, yy), (cx, yy + s*.16), (cx + s*.45, yy), (cx, yy - s*.16)], fc='white', ec=PUR, lw=0.4, zorder=6 + k))
def ic_chart(cx, cy, s):
    for k, h in zip((-1, 0, 1), (.35, .55, .75)):
        ax.add_patch(Rectangle((cx + k*s*.27 - s*.08, cy - s*.38), s*.16, s*h, fc='white', ec='none', zorder=6))
    line([cx - s*.48, cx + s*.48], [cy - s*.4, cy - s*.4], c='white', lw=0.7)

# ---- column headers ----
cols = [(2, 36, 'BENCHMARK TASKS'), (42, 68, 'PRE-PROCESSING'), (74, 112, 'BASE MODELS'), (118, 157, 'ENSEMBLES')]
for x0, x1, t in cols:
    txt((x0 + x1) / 2, H - 3.2, t, size=6.3, color=NAVY, weight='bold'); line([x0, x1], [H - 5.6] * 2, c=NAVY, lw=0.7)

# ---- tasks ----
tasks = [('Task 1', 'University A · S1', 'Dropout from first-year data', '13,552 students'),
         ('Task 2', 'University A · S2', 'Graduation from semesters 1–2', '410 students'),
         ('Task 3', 'University B · S1 + S2', 'Non-active registration status', '15,123 students')]
ty = [74, 55, 36]; th = 15
for (t, s, d, n), y in zip(tasks, ty):
    card(2, y - th/2, 34, th, GREY_XL, GREY_L)
    badge(8, y + 2.4, 3.6, NAVY); ic_cap(8, y + 2.4, 4.6)
    txt(13.2, y + 4.2, t, size=6.5, weight='bold', ha='left'); txt(13.2, y + 0.8, s, size=5.4, color=MUTED, ha='left')
    txt(4.3, y - 3.0, d, size=5.4, ha='left'); txt(4.3, y - 5.6, n, size=5.2, color=MUTED, ha='left', style='italic')
# merge bus -> preprocessing
bx = 39
for y in ty: line([36, bx], [y, y])
line([bx, bx], [ty[-1], ty[0]]); arrow((bx, 55), (41.8, 55))

# ---- preprocessing ----
card(42, 28.5, 26, 53, BLUE_XL, BLUE_L, lw=0.9)
badge(55, 75.5, 3.6, BLUE); ic_sliders(55, 75.5, 4.6)
steps = ['Stratified\n10-fold split', 'One-hot\nencoding', 'Median\nimputation', 'Standard\nscaling']
for i, s_ in enumerate(steps):
    y = 66 - i * 9.6
    card(44.5, y - 3.7, 21, 7.4, 'white', BLUE_L, lw=0.6, r=1.0, z=2)
    ax.add_patch(Circle((47.6, y), 1.8, fc=BLUE, ec='none', zorder=6)); txt(47.6, y, str(i + 1), size=5.2, color='white', weight='bold')
    txt(50.4, y, s_, size=5.3, ha='left')
txt(55, 31.2, 'fitted on training folds only', size=4.8, color=MUTED, style='italic')
arrow((68.2, 55), (73.8, 55))

# ---- base models ----
card(74, 28.5, 38, 53, '#fbfbfa', GREY_L, lw=0.8)
groups = [('Machine learning', BLUE, BLUE_XL, BLUE_L, [('XGBoost', 'gradient-boosted trees'), ('LightGBM', 'leaf-wise boosted trees')], ic_tree, 66),
          ('Deep learning', ORA, ORA_XL, ORA_L, [('MLP', '1 hidden layer (64)'), ('DNN', '3 hidden layers (128-64-32)')], ic_net, 42.5)]
for gname, c, fc, ec, items, icon, gy in groups:
    txt(76.5, gy + 11.0, gname, size=5.6, color=c, weight='bold', ha='left')
    for k, (nm, ds) in enumerate(items):
        y = gy + 4.2 - k * 9.0
        card(76.5, y - 3.8, 33, 7.6, fc, ec, lw=0.7, r=1.2, z=2)
        badge(80.6, y, 2.9, c); icon(80.6, y, 3.6)
        txt(84.6, y + 1.4, nm, size=6.0, weight='bold', ha='left'); txt(84.6, y - 1.7, ds, size=4.9, color=MUTED, ha='left')
txt(93, 31.2, 'class-weighted training', size=4.8, color=MUTED, style='italic')

# ---- ensembles ----
ex = 115
line([112.2, ex], [55, 55]); line([ex, ex], [44, 68])
arrow((ex, 68), (117.8, 68)); arrow((ex, 44), (117.8, 44))
ens = [('Soft voting', 'average of the four\npredicted probabilities', ic_avg, GRN, GRN_XL, GRN_L, 68),
       ('Stacking', 'logistic regression trained\non out-of-fold probabilities', ic_layers, PUR, PUR_XL, PUR_L, 44)]
for nm, ds, icon, c, fc, ec, y in ens:
    card(118, y - 8.5, 39, 17, fc, ec, lw=0.9)
    badge(124, y + 2.8, 3.6, c); icon(124, y + 2.8, 4.6)
    txt(129.5, y + 3.0, nm, size=6.6, weight='bold', color=c, ha='left'); txt(120.5, y - 4.0, ds, size=5.2, color=MUTED, ha='left')

# ---- evaluation band ----
card(42, 3, 115, 17, 'white', NAVY, lw=0.9, r=1.8)
badge(50, 11.5, 4.0, NAVY); ic_chart(50, 11.5, 5.0)
txt(57, 14.8, 'Evaluation on each test fold', size=6.6, weight='bold', color=NAVY, ha='left')
txt(57, 9.2, 'Accuracy · macro precision · macro recall · macro F1-score · ROC-AUC\nreported as mean ± standard deviation over the 10 folds', size=5.3, color=MUTED, ha='left')
for x in (93, 137.5):
    yb = 28.5 if x == 93 else 35.5
    arrow((x, yb - 0.2), (x, 20.2), c=NAVY, lw=0.9)
txt(19, 22.5, 'Folds are stored in the\nFold column of each sheet', size=4.9, color=MUTED, style='italic')

for ext, kw in [('png', dict(dpi=600)), ('tiff', dict(dpi=600, pil_kwargs={'compression': 'tiff_lzw'}))]:
    f.savefig(f'figures/M_models.{ext}', facecolor='white', **kw)
print('ok')
