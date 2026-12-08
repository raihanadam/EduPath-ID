import pandas as pd, numpy as np
def sizes(d, qis):
    g = d[qis].astype(object).where(d[qis].notna(), '*').astype(str).agg('|'.join, axis=1)
    return g.map(g.value_counts()), g
def kanon(df, qis, order, k=5, fixed=None):
    """Released-table k-anonymity with local suppression (suppressed value = empty cell, counted as '*').
    fixed: QI that is never suppressed (e.g. cohort); records fully suppressed except `fixed` are pooled within it."""
    d = df.copy(); rep = {}; nulls0 = d[order].isna()
    sz, _ = sizes(d, qis); rep['before'] = int((sz < k).sum())
    for it in range(10):
        changed = False
        for col in order:
            sz, _ = sizes(d, qis); m = (sz < k) & d[col].notna()
            if m.any(): d.loc[m, col] = np.nan; changed = True
        if not changed: break
    extra = 0
    for rnd in range(10):
      sz, key = sizes(d, qis); bad = sz < k
      if not bad.any(): break
      for it in range(10):
        changed = False
        for col in order:
            sz, _ = sizes(d, qis); m = (sz < k) & d[col].notna()
            if m.any(): d.loc[m, col] = np.nan; changed = True
        if not changed: break
      sz, key = sizes(d, qis); bad = sz < k
      if bad.any() and fixed:
        for fv in d.loc[bad, fixed].unique():
            grp = d[(d[fixed] == fv)]; allsup = grp[order].isna().all(1)
            need = k - allsup.sum()
            if need > 0:
                cand = grp[~allsup].assign(_s=sz[grp.index][~allsup]).sort_values('_s').index[:need]
                d.loc[cand, order] = np.nan; extra += len(cand)
    sz, _ = sizes(d, qis)
    for col in order: rep[col] = int((d[col].isna() & ~nulls0[col]).sum())
    rep['records_fully_suppressed_extra'] = extra; rep['after'] = int((sz < k).sum()); rep['min_k'] = int(sz.min())
    return d, rep
