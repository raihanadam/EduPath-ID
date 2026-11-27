"""Benchmark experiments: 2 ML (XGBoost, LightGBM), 2 DL (MLP, DNN), Stacking (LR meta), Soft Voting.
Task 1: University A undergraduate dropout (early features only).
Task 2: University A master's graduation from the first two semesters (cohorts 2015-2022)."""
import warnings, json, time
warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, torch, torch.nn as nn
from sklearn.model_selection import StratifiedKFold
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
SEED = 42; np.random.seed(SEED); torch.manual_seed(SEED); torch.set_num_threads(2)
# Reads the released CSV files (download them from Mendeley Data into the data/ folder)
D = 'data/'
A1 = pd.read_csv(D + 'EduPath-ID_ITS_S1_Undergraduate.csv'); A2 = pd.read_csv(D + 'EduPath-ID_ITS_S2_Master.csv')
B1 = pd.read_csv(D + 'EduPath-ID_UTM_S1_Undergraduate.csv'); B2 = pd.read_csv(D + 'EduPath-ID_UTM_S2_Master.csv')

# ---------------- task datasets ----------------
def task_ug():
    d = A1.copy()
    d['IncomeBand'] = d.ParentalIncome.str[:2].astype(float)
    cat = ['Faculty', 'DegreeType', 'Gender', 'AgeGroup', 'HighSchoolTrack', 'AdmissionPathway']
    num = ['CohortYear', 'IncomeBand', 'TPAScore', 'PrepGPA']
    for c in cat: d[c] = d[c].fillna('Not available').astype(str)
    y = (d.DropoutStatus == 'Dropout').astype(int).values
    return d, d[cat + num], y, cat, num, d.Fold.values.astype(int)
def task_ms():
    d = A2.copy()
    st = d.sort_values('SemesterNumber').groupby('StudentID')
    base = st.agg(CohortYear=('CohortYear', 'first'), Gender=('Gender', 'first'), AgeRange=('AgeRange', 'first'), MaritalStatus=('MaritalStatus', 'first'),
                  FundingScheme=('FundingScheme', 'first'), Programme=('Programme', 'first'), Final=('GraduationStatus', 'last'), Fold=('Fold', 'first'))
    base = base[base.CohortYear <= 2022]
    feats = ['SemesterGPA', 'CumulativeGPA', 'CoursesTaken', 'CoursesUngraded', 'GradeA', 'GradeAB', 'GradeB', 'GradeBC', 'GradeC', 'GradeD', 'GradeE']
    for s in (1, 2):
        sub = d[d.SemesterNumber == s].set_index('StudentID')
        for f in feats: base[f'S{s}_{f}'] = sub[f]
        base[f'S{s}_Status'] = sub['SemesterStatus']
    base = base.reset_index()
    base['S1_Status'] = base['S1_Status'].fillna('No record'); base['S2_Status'] = base['S2_Status'].fillna('No record')
    cat = ['Gender', 'AgeRange', 'MaritalStatus', 'FundingScheme', 'Programme', 'S1_Status', 'S2_Status']
    num = [f'S{s}_{f}' for s in (1, 2) for f in feats]
    for c in cat: base[c] = base[c].fillna('Not available').astype(str)
    y = (base.Final == 'Not graduated').astype(int).values  # positive = at-risk (not graduated)
    return base, base[cat + num], y, cat, num, base.Fold.values.astype(int)
def task_b(semgpa=False):
    d = pd.concat([B1.assign(Level='S1'), B2.assign(Level='S2')], ignore_index=True)
    d = d[d.Fold.notna()].copy()
    d['EntryYear'] = d.EntryPeriod.str[:4].astype(float); d['EntryTerm'] = d.EntryPeriod.str.split(' ').str[-1]
    cat = ['Level', 'Programme', 'EntryTerm', 'EnrolmentType', 'FundingScheme', 'Gender']
    num = ['EntryYear', 'CreditsEarned', 'GPA'] + (['SemesterGPA'] if semgpa else [])
    for c in cat: d[c] = d[c].fillna('Not available').astype(str)
    y = (d.StudentStatus == 'Non-active').astype(int).values
    return d, d[cat + num], y, cat, num, d.Fold.values.astype(int)

def prep(cat, num):
    return ColumnTransformer([('c', OneHotEncoder(handle_unknown='ignore', sparse_output=False), cat),
                              ('n', Pipeline([('i', SimpleImputer(strategy='median')), ('s', StandardScaler())]), num)])

# ---------------- deep models ----------------
class TorchNet:
    def __init__(self, kind, epochs=60, lr=1e-3, bs=128, seed=SEED):
        self.kind, self.epochs, self.lr, self.bs, self.seed = kind, epochs, lr, bs, seed
    def _net(self, d):
        if self.kind == 'mlp':
            return nn.Sequential(nn.Linear(d, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 1))
        return nn.Sequential(nn.Linear(d, 128), nn.BatchNorm1d(128), nn.ReLU(), nn.Dropout(0.3),
                             nn.Linear(128, 64), nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.3),
                             nn.Linear(64, 32), nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(0.3), nn.Linear(32, 1))
    def fit(self, X, y):
        torch.manual_seed(self.seed); X = torch.tensor(X, dtype=torch.float32); yt = torch.tensor(y, dtype=torch.float32)
        self.m = self._net(X.shape[1]); pw = torch.tensor([(len(y) - y.sum()) / max(y.sum(), 1)], dtype=torch.float32)
        opt = torch.optim.Adam(self.m.parameters(), lr=self.lr, weight_decay=1e-4); lossf = nn.BCEWithLogitsLoss(pos_weight=pw)
        g = torch.Generator().manual_seed(self.seed); n = len(y)
        for ep in range(self.epochs):
            self.m.train(); perm = torch.randperm(n, generator=g)
            for i in range(0, n, self.bs):
                idx = perm[i:i + self.bs]
                if len(idx) < 2: continue
                opt.zero_grad(); l = lossf(self.m(X[idx]).squeeze(1), yt[idx]); l.backward(); opt.step()
        return self
    def predict_proba(self, X):
        self.m.eval()
        with torch.no_grad(): p = torch.sigmoid(self.m(torch.tensor(X, dtype=torch.float32)).squeeze(1)).numpy()
        return np.c_[1 - p, p]

def base_models(y, n):
    spw = (len(y) - y.sum()) / max(y.sum(), 1)
    ep = 40 if n > 5000 else 150
    return {'XGBoost': lambda: XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.9, colsample_bytree=0.9,
                                             scale_pos_weight=spw, eval_metric='logloss', random_state=SEED, n_jobs=2),
            'LightGBM': lambda: LGBMClassifier(n_estimators=300, num_leaves=15, learning_rate=0.05, subsample=0.9, subsample_freq=1,
                                               colsample_bytree=0.9, class_weight='balanced', random_state=SEED, verbose=-1, n_jobs=2),
            'MLP': lambda: TorchNet('mlp', epochs=ep), 'DNN': lambda: TorchNet('dnn', epochs=ep)}

def metrics(y, p):
    yh = (p >= 0.5).astype(int)
    return dict(Accuracy=accuracy_score(y, yh), Precision=precision_score(y, yh, average='macro', zero_division=0),
                Recall=recall_score(y, yh, average='macro'), F1=f1_score(y, yh, average='macro'), AUC=roc_auc_score(y, p))

def run(name, X, y, cat, num, folds, k=10, only_trees=False):
    res = {m: [] for m in ['XGBoost', 'LightGBM', 'MLP', 'DNN', 'Stacking (LR)', 'Soft Voting']}
    for fi in range(1, k + 1):
        tr, te = np.where(folds != fi)[0], np.where(folds == fi)[0]; t0 = time.time()
        pp = prep(cat, num).fit(X.iloc[tr]); Xtr, Xte = pp.transform(X.iloc[tr]), pp.transform(X.iloc[te])
        bm = base_models(y[tr], len(tr))
        if only_trees: bm = {m: bm[m] for m in ['XGBoost', 'LightGBM']}
        test_p = {}; oof = np.zeros((len(tr), len(bm)))
        inner = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
        for j, (a, b) in enumerate(inner.split(Xtr, y[tr])):
            for c, (mn, mk) in enumerate(bm.items()):
                oof[b, c] = mk().fit(Xtr[a], y[tr][a]).predict_proba(Xtr[b])[:, 1]
        for c, (mn, mk) in enumerate(bm.items()):
            test_p[mn] = mk().fit(Xtr, y[tr]).predict_proba(Xte)[:, 1]
            res[mn].append(metrics(y[te], test_p[mn]))
        meta = LogisticRegression(class_weight='balanced', max_iter=1000).fit(oof, y[tr])
        res['Stacking (LR)'].append(metrics(y[te], meta.predict_proba(np.c_[[test_p[m] for m in bm]].T)[:, 1]))
        res['Soft Voting'].append(metrics(y[te], np.mean([test_p[m] for m in bm], axis=0)))
        print(name, 'fold', fi, f'{time.time()-t0:.0f}s', {m: round(res[m][-1]['F1'], 3) for m in res if res[m]}, flush=True)
    summ = {m: {k2: (float(np.mean([r[k2] for r in v])), float(np.std([r[k2] for r in v]))) for k2 in v[0]} for m, v in res.items() if v}
    return summ

import sys, os
os.makedirs('results', exist_ok=True)
out = {}
jobs = [('ug', task_ug, {}), ('ms', task_ms, {}), ('b', lambda: task_b(False), {}), ('b_semgpa', lambda: task_b(True), {'only_trees': True})]
for nm, fn, kw in jobs:
    d, X, y, cat, num, folds = fn()
    summ = run(nm, X, y, cat, num, folds, **kw)
    out[nm] = dict(summary=summ, n=int(len(y)), pos=int(y.sum()), features=cat + num)
    json.dump(out, open('results/benchmark_results.json', 'w'), indent=1)
# PrepGPA-only AUC for Task 1
d, X, y, *_ = task_ug(); out['ug_prepgpa_auc'] = float(roc_auc_score(y, -X.PrepGPA.values))
json.dump(out, open('results/benchmark_results.json', 'w'), indent=1)
print('done')
