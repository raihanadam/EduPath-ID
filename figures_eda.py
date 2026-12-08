"""v8 multi-panel figures with fixed, aligned panel geometry (all 15 cm wide)."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
plt.rcParams.update({'font.family': 'Liberation Sans', 'font.size': 7, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#8a8984', 'xtick.color': '#52514e', 'ytick.color': '#52514e', 'axes.grid': True, 'grid.color': '#e6e5e0',
                     'grid.linewidth': 0.5, 'axes.axisbelow': True, 'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
                     'xtick.labelsize': 6.2, 'ytick.labelsize': 6.2, 'xtick.major.size': 2, 'ytick.major.size': 2, 'xtick.major.pad': 1.5, 'ytick.major.pad': 1.5})
BLUE, ORANGE, AQUA, YEL, INK = '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#1b1b1b'
O = 'figures/'
F = pd.read_pickle('frames.pkl'); A1, A2, B1, B2 = F['A1'], F['A2'], F['B1'], F['B2']
W = 15.0 / 2.54
TS, LS, VS = 7.0, 6.5, 5.9          # title, axis-label, value-label sizes
thou = FuncFormatter(lambda v, _: f'{int(v):,}')

def fig(h): return plt.figure(figsize=(W, h))
def axat(f, x, y, w, h):            # position in inches from bottom-left
    fw, fh = f.get_size_inches(); return f.add_axes([x / fw, y / fh, w / fw, h / fh])
def title(ax, t): ax.set_title(t, fontsize=TS, loc='left', color=INK, pad=4)
def save(f, n): f.savefig(O + n, dpi=600, facecolor='white'); plt.close(f)
s2 = A2.sort_values('SemesterNumber').groupby('StudentID').agg(Final=('GraduationStatus', 'last'), FS=('FinalStatus', 'first'), Cohort=('CohortYear', 'first'))

# ---------- G1: label distribution (2 x 2, equal bar thickness) ----------
panels = [('(a) Univ. A S1: DropoutStatus', A1.DropoutStatus.value_counts().reindex(['Not dropout', 'Dropout']), [BLUE, ORANGE]),
          ("(b) Univ. A S2: FinalStatus", s2.FS.value_counts().reindex(['Graduated', 'Still enrolled', 'Left without degree']), [BLUE, AQUA, ORANGE]),
          ('(c) Univ. B S1: StudentStatus', B1.StudentStatus.value_counts().reindex(['Active', 'Non-active', 'Off-campus learning (MBKM)', 'On leave']), [BLUE, ORANGE, AQUA, YEL]),
          ("(d) Univ. B S2: StudentStatus", B2.StudentStatus.value_counts().reindex(['Active', 'Non-active', 'On leave']), [BLUE, ORANGE, YEL])]
slot = 0.27; LAB = 0.98; PW = (W - 2 * LAB - 0.35 - 0.08) / 2
rows = [(3, 1.86 + 0.27), (4, 0.30)]       # (slots, bottom y of axes)
f = fig(1.86 + 3 * slot + 0.27 + 0.22)
for k, (t, v, c) in enumerate(panels):
    nslot, y0 = rows[k // 2]; x0 = LAB + (k % 2) * (PW + LAB + 0.35)
    ax = axat(f, x0, y0, PW, nslot * slot)
    labs = [l.replace('Off-campus learning (MBKM)', 'Off-campus (MBKM)') for l in v.index][::-1]
    vals = v.values[::-1]; cols = c[::-1]; n = len(vals); pad = (nslot - n) / 2
    ax.barh(range(n), vals, color=cols, height=0.62, edgecolor='white', linewidth=0.6)
    tot = v.sum()
    for i, val in enumerate(vals): ax.text(val + v.max() * 0.025, i, f'{val:,} ({val / tot * 100:.1f}%)', va='center', fontsize=VS, color=INK)
    ax.set_yticks(range(n), labs); ax.set_ylim(-0.5 - pad, n - 0.5 + pad); ax.set_xlim(0, v.max() * 1.5)
    ax.xaxis.set_major_formatter(thou); ax.grid(axis='y', visible=False); title(ax, t)
    if k >= 2: ax.set_xlabel('Number of students', fontsize=LS, labelpad=1.5)
save(f, 'G1.png')

# ---------- E1: cohorts (2 x 2) ----------
per = lambda d: d.EntryPeriod.str[:4].astype(int).value_counts().sort_index()
data = [('(a) Univ. A S1: students by cohort', A1.CohortYear.value_counts().sort_index(), 'Cohort year'),
        ("(b) Univ. A S2: students by cohort", s2.Cohort.value_counts().sort_index(), "Cohort year ('15 = 2015)"),
        ('(c) Univ. B S1: students by entry year', per(B1), "Entry year ('20 = 2020/2021)"),
        ("(d) Univ. B S2: students by entry year", per(B2), 'Entry year (2022 = 2022/2023)')]
YL = 0.42; PW = (W - 2 * YL - 0.30 - 0.05) / 2; PH = 1.15
f = fig(2 * PH + 2 * 0.52 + 0.05)
for k, (t, v, xl) in enumerate(data):
    x0 = YL + (k % 2) * (PW + YL + 0.30); y0 = 0.30 + (1 - k // 2) * (PH + 0.52)
    ax = axat(f, x0, y0, PW, PH)
    labs = [str(i)[2:] if len(v) > 6 else str(i) for i in v.index]
    b = ax.bar(labs, v.values, color=BLUE, width=0.62, edgecolor='white', linewidth=0.5)
    for bb, vv in zip(b, v.values): ax.text(bb.get_x() + bb.get_width() / 2, vv + v.max() * 0.02, f'{vv:,}', ha='center', va='bottom', fontsize=VS - 0.4)
    ax.set_ylim(0, v.max() * 1.2); ax.yaxis.set_major_formatter(thou); ax.grid(axis='x', visible=False)
    ax.set_xlabel(xl, fontsize=LS, labelpad=1.5); ax.set_ylabel('Students', fontsize=LS, labelpad=2); title(ax, t)
save(f, 'E1_cohorts.png')


# ---------- E_summary: 3 x 2 ----------
d = A1.copy(); d['DO'] = (d.DropoutStatus == 'Dropout').astype(int)
st = A2.merge(s2[['Final', 'FS']].reset_index(), on='StudentID')
f = fig(6.35); YL = 0.42; RH = 1.42; GAP = 0.62
ys = [0.55 + 2 * (RH + GAP), 0.55 + (RH + GAP), 0.55]
# (a) PrepGPA
ax = axat(f, YL, ys[0], 2.25, RH); bins = np.arange(0, 4.01, 0.2)
ax.hist(d[d.DO == 0].PrepGPA, bins=bins, color=BLUE, alpha=0.9, density=True, label='Not dropout', edgecolor='white', linewidth=0.5)
ax.hist(d[d.DO == 1].PrepGPA, bins=bins, color=ORANGE, alpha=0.8, density=True, label='Dropout', edgecolor='white', linewidth=0.5)
ax.axvline(2.0, color=INK, lw=0.8, ls='--'); ax.text(2.06, ax.get_ylim()[1] * 0.80, 'probation\nthreshold\n(PrepGPA 2.00)', ha='left', va='top', fontsize=5.6, color=INK)
title(ax, '(a) Univ. A S1: PrepGPA by DropoutStatus'); ax.set_xlabel('PrepGPA (0–4 scale)', fontsize=LS, labelpad=1.5); ax.set_ylabel('Density', fontsize=LS, labelpad=2)
ax.legend(frameon=False, fontsize=6, loc='upper left'); ax.set_xlim(0, 4)
# (b) pathway
ap = d.groupby('AdmissionPathway').agg(r=('DO', 'mean'), n=('DO', 'size')).query('n>=100').sort_values('r')
short = lambda s: s.replace('National Achievement-Based Selection', 'National achievement sel.').replace('National Test-Based Selection', 'National test sel.').replace(' with KIP-K Scholarship', ' + KIP-K').replace('Independent Selection', 'Independent sel.').replace('International Undergraduate Programme', 'International class').replace('Applied Bachelor', 'Applied bachelor').replace(' Scholarship', '')
bx = 4.55; bw = W - bx - 0.08
ax = axat(f, bx, ys[0], bw, RH)
ax.barh([short(i) for i in ap.index], ap.r * 100, color=[ORANGE if v > 0.1 else BLUE for v in ap.r], height=0.62, edgecolor='white')
for i, (rv, nv) in enumerate(zip(ap.r * 100, ap.n)): ax.text(rv + 0.4, i, f'{rv:.1f}%', va='center', fontsize=VS - 0.4)
ax.set_xlim(0, ap.r.max() * 100 * 1.3); ax.grid(axis='y', visible=False); ax.tick_params(axis='y', labelsize=5.6)
ax.set_xlabel('Dropout rate (%)', fontsize=LS, labelpad=1.5); ax.set_title('(b) Univ. A S1: dropout rate by admission pathway (n ≥ 100)', fontsize=TS, loc='right', color=INK, pad=4)
# (c) master's records per semester by final status
PW = (W - 2 * YL - 0.30 - 0.14) / 2
ax = axat(f, YL, ys[1], PW, RH)
ct = pd.crosstab(st.SemesterNumber, st.FS).reindex(columns=['Graduated', 'Still enrolled', 'Left without degree']).fillna(0); xs = np.arange(len(ct)); bot = np.zeros(len(ct))
for c_, col in zip(ct.columns, [BLUE, AQUA, ORANGE]):
    ax.bar(xs, ct[c_], bottom=bot, color=col, width=0.66, edgecolor='white', linewidth=0.5, label=c_); bot += ct[c_].values
ax.set_xticks(xs, ct.index); ax.set_xlabel('Semester number', fontsize=LS, labelpad=1.5); ax.set_ylabel('Students with a record', fontsize=LS, labelpad=2)
ax.grid(axis='x', visible=False); ax.set_ylim(0, bot.max() * 1.12); ax.legend(frameon=False, fontsize=5.8); title(ax, "(c) Univ. A S2: records per semester by FinalStatus")
# (d) CGPA trajectory
ax = axat(f, 2 * YL + PW + 0.30, ys[1], PW, RH)
for lbl, c, off in [('Graduated', BLUE, -0.06), ('Not graduated', ORANGE, 0.06)]:
    g = st[(st.Final == lbl) & (st.SemesterNumber <= 6)].groupby('SemesterNumber').CumulativeGPA
    m, se = g.mean(), g.std() / np.sqrt(g.count())
    ax.errorbar(m.index + off, m, yerr=1.96 * se, color=c, lw=1.3, marker='o', ms=2.8, capsize=2, elinewidth=0.8, label=lbl)
ax.set_xlabel('Semester number', fontsize=LS, labelpad=1.5); ax.set_ylabel('Cumulative GPA (mean ± 95% CI)', fontsize=LS, labelpad=2); ax.set_ylim(3.0, 4.0)
ax.legend(frameon=False, fontsize=5.8, loc='lower left'); title(ax, '(d) Univ. A S2: cumulative GPA, semesters 1–6')
# (e)(f) B
order = ['Active', 'Non-active', 'Off-campus learning (MBKM)', 'On leave']; cols = [BLUE, ORANGE, AQUA, YEL]
B1y = B1.assign(Y=B1.EntryPeriod.str[:4]); L2 = 1.0; PW2 = (W - YL - L2 - 0.30 - 0.08) / 2
for k, (t, grp) in enumerate([('(e) Univ. B S1: status by entry year', B1y.groupby('Y')), ('(f) Univ. B S1: status by funding scheme', B1.groupby('FundingScheme'))]):
    x0 = YL if k == 0 else YL + PW2 + 0.30 + L2
    ax = axat(f, x0, ys[2], PW2, RH)
    sh = grp.StudentStatus.value_counts(normalize=True).unstack().reindex(columns=order).fillna(0) * 100
    left = np.zeros(len(sh))
    for o_, c_ in zip(order, cols):
        ax.barh(sh.index, sh[o_], left=left, color=c_, height=0.62 if k == 0 else 0.5, edgecolor='white', linewidth=0.5, label=o_.replace(' (MBKM)', '')); left += sh[o_].values
    for i, v in enumerate(sh['Non-active']):
        if v >= 4: ax.text(sh['Active'].iloc[i] + v / 2, i, f'{v:.0f}%', ha='center', va='center', fontsize=VS - 0.4, color='white', fontweight='bold')
    ax.set_xlim(0, 100); ax.set_xlabel('Share of students (%)', fontsize=LS, labelpad=1.5); ax.grid(axis='y', visible=False); title(ax, t)
    if k == 1: ax.title.set_position((-L2 / PW2, 1))
h, l = ax.get_legend_handles_labels(); f.legend(h, l, frameon=False, fontsize=6.1, loc='lower center', ncol=4, bbox_to_anchor=(0.5, 0.0), handlelength=1.2, columnspacing=1.4)
save(f, 'E_summary.png')
print('ok')
