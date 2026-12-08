import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, Polygon, Circle, Wedge, FancyArrowPatch, Arc
from matplotlib.path import Path
import matplotlib.patheffects as pe

plt.rcParams['font.family'] = 'Liberation Sans'
W, H = 159, 96                      # mm; Word text width = 15.9 cm
f = plt.figure(figsize=(W / 25.4, H / 25.4))
ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.axis('off')

NAVY, BLUE, BLUE_L, BLUE_XL = '#1d3557', '#2a78d6', '#d6e6fa', '#f1f6fd'
GREY, GREY_L, GREY_XL = '#6b6a66', '#d9d8d3', '#f6f6f4'
GREEN, GREEN_L, GREEN_XL = '#1d7a4f', '#cfe9dc', '#eef8f2'
ORANGE, RED = '#eb6834', '#d64541'
INK, MUTED = '#1b1b1b', '#55544f'

def card(x, y, w, h, fc, ec, lw=0.8, r=1.8, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, zorder=z))
def txt(x, y, s, size=6.5, color=INK, weight='normal', ha='left', va='center', z=5, **k):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, ha=ha, va=va, zorder=z, **k)
def arrow(p0, p1, color=GREY, lw=0.9, rad=0.0, z=2, ms=6):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=ms, color=color, lw=lw,
                                 connectionstyle=f'arc3,rad={rad}', zorder=z, shrinkA=0, shrinkB=0))

# ---------------- icons (cx, cy = centre, s = size in mm) ----------------
def ic_database(cx, cy, s, c):
    w, h = s * 0.9, s * 1.0; e = h * 0.22
    for k in range(3):
        yb = cy - h / 2 + k * h / 3
        ax.add_patch(Rectangle((cx - w / 2, yb + e / 2), w, h / 3 - e / 2 + 0.01, fc=c, ec='none', zorder=6))
        ax.add_patch(Ellipse((cx, yb + e / 2), w, e, fc=c, ec='white', lw=0.5, zorder=6))
    ax.add_patch(Ellipse((cx, cy + h / 2), w, e, fc=c, ec='white', lw=0.5, zorder=7))
def ic_funnel(cx, cy, s, c):
    ax.add_patch(Polygon([(cx - s * .5, cy + s * .42), (cx + s * .5, cy + s * .42), (cx + s * .1, cy - s * .02),
                          (cx + s * .1, cy - s * .45), (cx - s * .1, cy - s * .32), (cx - s * .1, cy - s * .02)], fc=c, ec='none', zorder=6))
def ic_lock(cx, cy, s, c, bg):
    ax.add_patch(Arc((cx, cy + s * .08), s * .52, s * .62, theta1=0, theta2=180, color=c, lw=1.6, zorder=6))
    ax.add_patch(FancyBboxPatch((cx - s * .4, cy - s * .45), s * .8, s * .55, boxstyle=f'round,pad=0,rounding_size={s*.08}', fc=c, ec='none', zorder=6))
    ax.add_patch(Circle((cx, cy - s * .15), s * .09, fc=bg, ec='none', zorder=7))
    ax.add_patch(Rectangle((cx - s * .035, cy - s * .33), s * .07, s * .17, fc=bg, ec='none', zorder=7))
def ic_translate(cx, cy, s, c, bg):
    card(cx - s * .5, cy - s * .05, s * .55, s * .5, c, 'none', r=s * .07, z=6)
    txt(cx - s * .225, cy + s * .2, 'ID', size=4.3, color=bg, weight='bold', ha='center', z=7)
    card(cx - s * .05, cy - s * .45, s * .55, s * .5, bg, c, lw=0.8, r=s * .07, z=6)
    txt(cx + s * .225, cy - s * .2, 'EN', size=4.3, color=c, weight='bold', ha='center', z=7)
def ic_check(cx, cy, s, c, bg):
    ax.add_patch(Polygon([(cx, cy + s * .5), (cx + s * .45, cy + s * .3), (cx + s * .4, cy - s * .15), (cx, cy - s * .5),
                          (cx - s * .4, cy - s * .15), (cx - s * .45, cy + s * .3)], fc=c, ec='none', zorder=6))
    ax.plot([cx - s * .2, cx - s * .04, cx + s * .22], [cy, cy - s * .17, cy + s * .17], color=bg, lw=1.4, solid_capstyle='round', zorder=7)
def ic_sheet(cx, cy, s, c):
    w, h = s * 1.0, s * .9; x0, y0 = cx - w / 2, cy - h / 2
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f'round,pad=0,rounding_size={s*.08}', fc='white', ec=c, lw=0.8, zorder=6))
    ax.add_patch(Rectangle((x0, y0 + h * .72), w, h * .28, fc=c, ec='none', zorder=6))
    for i in range(1, 3): ax.plot([x0 + w * i / 3] * 2, [y0, y0 + h * .72], color=c, lw=0.4, zorder=7)
    for j in range(1, 3): ax.plot([x0, x0 + w], [y0 + h * .72 * j / 3] * 2, color=c, lw=0.4, zorder=7)
def badge(cx, cy, r, fc):
    ax.add_patch(Circle((cx, cy), r, fc=fc, ec='white', lw=1.0, zorder=5))

# ---------------- column headers ----------------
cols = [(2, 40, 'SOURCE EXTRACTS'), (49, 112, 'PROCESSING'), (119, 157, 'RELEASED DATASET')]
for x0, x1, t in cols:
    txt((x0 + x1) / 2, H - 4.2, t, size=6.6, color=NAVY, weight='bold', ha='center')
    ax.plot([x0, x1], [H - 7.0] * 2, color=NAVY, lw=0.7)

# ---------------- source cards ----------------
src = [('University A', 'Undergraduate extract', '13,552 rows · 16 columns', 'Cohorts 2019–2021'),
       ('University A', "Master's semester extract", '2,704 rows · 30 columns', 'Cohorts 2015–2025'),
       ('University B', 'Registration snapshot', '20,626 rows · 12 columns', 'Odd term 2026/2027')]
sy = [70, 46, 22]; sh = 19
for (u, k, n, c), y in zip(src, sy):
    card(2, y - sh / 2, 38, sh, GREY_XL, GREY_L)
    card(2, y - sh / 2, 2.2, sh, GREY, 'none', r=1.1)  # accent strip
    badge(10.5, y + 2.6, 4.2, GREY); ic_database(10.5, y + 2.6, 4.2, 'white')
    txt(16.5, y + 4.6, u, size=6.6, weight='bold')
    txt(16.5, y + 1.0, k, size=5.6, color=MUTED)
    txt(6.0, y - 4.4, n, size=5.8, color=INK)
    txt(6.0, y - 7.0, c, size=5.4, color=MUTED, style='italic')

# ---------------- processing steps ----------------
steps = [('1', 'Record selection', ['Keep undergraduate and master\'s levels', '−934 diploma, doctoral, professional rows', '−6 duplicated student records'], ic_funnel),
         ('2', 'Anonymisation', ['Names removed; IDs randomly renumbered', 'Income, marital status removed; scores grouped', '5-anonymity by local suppression'], ic_lock),
         ('3', 'Harmonisation', ['English variable names and labels', 'Placeholders converted to empty cells', 'No imputation; CSV copies added'], ic_translate),
         ('4', 'Technical validation', ['Uniqueness of identifiers', 'Value ranges (GPA 0–4)', 'Internal consistency checks'], ic_check)]
px, pw, ph = 49, 63, 17.2
py = [74.5, 55.5, 36.5, 17.5]
for (n, t, lines, icon), y in zip(steps, py):
    card(px, y - ph / 2, pw, ph, BLUE_XL, BLUE_L, lw=0.9)
    badge(px + 8.2, y, 5.6, BLUE)
    if icon in (ic_lock, ic_translate, ic_check): icon(px + 8.2, y, 5.4, 'white', BLUE)
    else: icon(px + 8.2, y, 5.4, 'white')
    # step number chip
    ax.add_patch(Circle((px + 12.6, y + 4.4), 2.0, fc=NAVY, ec='white', lw=0.8, zorder=8))
    txt(px + 12.6, y + 4.35, n, size=5.6, color='white', weight='bold', ha='center', z=9)
    txt(px + 16.5, y + 5.0, t, size=7.0, weight='bold', color=NAVY)
    for i, l in enumerate(lines):
        ax.add_patch(Circle((px + 17.3, y + 1.2 - i * 3.3), 0.45, fc=BLUE, ec='none', zorder=6))
        txt(px + 18.6, y + 1.2 - i * 3.3, l, size=5.6, color=INK)
for a, b in zip(py[:-1], py[1:]):
    arrow((px + pw / 2, a - ph / 2 - 0.2), (px + pw / 2, b + ph / 2 + 0.2), color=BLUE, lw=1.0)

# sources -> step 1 (merge bracket)
bx = 44.5
for y in sy: ax.plot([40, bx], [y, y], color=GREY, lw=0.9, zorder=2, solid_capstyle='round')
ax.plot([bx, bx], [sy[-1], sy[0]], color=GREY, lw=0.9, zorder=2)
ax.plot([bx, bx], [sy[0], py[0]], color=GREY, lw=0.9, zorder=2)
arrow((bx, py[0]), (px - 0.2, py[0]), color=GREY, lw=0.9)

# ---------------- outputs ----------------
outs = [('EduPath-ID_UniversityA.xlsx', [('S1_Undergraduate', '13,552 students'), ('S2_Master', "2,704 rows · 684 students")], 62),
        ('EduPath-ID_UniversityB.xlsx', [('S1_Undergraduate', '19,366 students'), ('S2_Master', '320 students')], 30)]
oh = 27
for name, rows, y in outs:
    card(119, y - oh / 2, 38, oh, GREEN_XL, GREEN_L, lw=0.9)
    card(119, y + oh / 2 - 7.6, 38, 7.6, GREEN, 'none', r=1.8)
    ax.add_patch(Rectangle((119, y + oh / 2 - 7.6), 38, 2.0, fc=GREEN, ec='none', zorder=1.5))
    ic_sheet(123.6, y + oh / 2 - 3.8, 4.6, GREEN)
    # redraw sheet icon on green: white fill with green grid
    txt(127.4, y + oh / 2 - 3.8, name, size=5.6, color='white', weight='bold')
    for i, (s, c) in enumerate(rows):
        yy = y + 2.4 - i * 7.0
        card(121.5, yy - 2.9, 33, 5.8, 'white', GREEN_L, lw=0.6, r=1.0, z=3)
        txt(123.3, yy + 0.95, s, size=5.8, color=GREEN, weight='bold', z=6)
        txt(123.3, yy - 1.45, c, size=5.4, color=INK, z=6)
    txt(121.5, y - oh / 2 + 2.4, '+ README  + Data_Dictionary', size=5.2, color=MUTED, style='italic')

# step 4 -> outputs
sx = 115.5
ax.plot([px + pw, sx], [py[-1], py[-1]], color=GREEN, lw=1.0, zorder=2)
ax.plot([sx, sx], [py[-1], outs[0][2]], color=GREEN, lw=1.0, zorder=2)
for _, _, y in outs: arrow((sx, y), (118.8, y), color=GREEN, lw=1.0)

# footer: totals
card(119, 3.0, 38, 6.2, 'white', GREY_L, lw=0.6, r=1.2)
txt(138, 6.1, 'Total: 35,942 rows · 33,922 students', size=5.6, color=NAVY, weight='bold', ha='center')
txt(49, 4.5, 'Repository: Mendeley Data (CC BY 4.0)', size=5.4, color=MUTED, style='italic')

for ext in ['png', 'tiff', 'pdf']:
    kw = dict(dpi=600) if ext != 'pdf' else {}
    if ext == 'tiff': kw['pil_kwargs'] = {'compression': 'tiff_lzw'}
    f.savefig(f'figures/W_workflow.{ext}', facecolor='white', **kw)
print('ok')
