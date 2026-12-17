"""Builds the anonymised tables of EduPath-ID from internally harmonised files, following the data-release permission of the universities."""
import pandas as pd, numpy as np, json
from anon import kanon
# Private settings (not released): the random seed and the location labels used for Domicile.
# {"seed": <int>, "home_city": "<city label in the source>", "province_keywords": ["<regency>", ...]}
CFG = json.load(open('private_config.json'))
rng = np.random.default_rng(CFG['seed'])
A1 = pd.read_excel('A_v5.xlsx', 'S1_Undergraduate'); A2 = pd.read_excel('A_v5.xlsx', 'S2_Master')
B1 = pd.read_excel('B_v5.xlsx', 'S1_Undergraduate'); B2 = pd.read_excel('B_v5.xlsx', 'S2_Master')
rep = {}

def band(x, lo, hi, step):
    if pd.isna(x): return np.nan
    if x < lo: return f'<{lo}'
    if x >= hi: return f'>={hi}'
    b = int((x - lo) // step) * step + lo
    return f'{b}-{b + step - 1}'

def random_ids(df, key='StudentID'):
    old = df[key].unique(); new = rng.permutation(len(old)) + 1
    m = dict(zip(old, new)); df[key] = df[key].map(m); return df

# ---------------- University A, undergraduate ----------------
A1 = A1.drop(columns=['ParentalIncome'])
PATH = {'National Achievement-Based Selection (SNMPTN/SNBP)': 'National achievement-based selection',
        'National Achievement-Based Selection with KIP-K Scholarship': 'National achievement-based selection',
        'National Test-Based Selection (SBMPTN)': 'National test-based selection',
        'National Test-Based Selection with KIP-K Scholarship': 'National test-based selection',
        'Independent Selection': 'Institutional selection', 'Independent Selection - Partnership': 'Institutional selection',
        'International Undergraduate Programme (IUP)': 'Institutional selection', 'Applied Bachelor - Regular': 'Institutional selection',
        'Applied Bachelor - Achievement': 'Institutional selection', 'Applied Bachelor - Bidikmisi Scholarship': 'Institutional selection',
        'Bachelor - Achievement': 'Institutional selection', 'Bachelor - Achievement with KIP-K Scholarship': 'Institutional selection',
        'Recognition of Prior Learning - Cross Pathway': 'Other', 'Recognition of Prior Learning - Degree Continuation': 'Other',
        'Bachelor - Institutional Cooperation': 'Other', 'Affirmative Admission (ADIK)': 'Other', 'Ministry of Religious Affairs Scholarship (PBSB)': 'Other'}
assert set(A1.AdmissionPathway.dropna()) <= set(PATH), set(A1.AdmissionPathway.dropna()) - set(PATH)
A1['AdmissionPathway'] = A1.AdmissionPathway.map(PATH)
A1['AgeGroup'] = pd.cut(A1.Age, [0, 20, 21, 22, 99], labels=['<=20', '21', '22', '>=23']).astype(object)
A1.loc[A1.Age.isna(), 'AgeGroup'] = np.nan
A1['TPAScoreRange'] = A1.TPAScore.map(lambda v: band(v, 400, 600, 50))
A1['PrepGPA'] = A1.PrepGPA.round(1); A1['GPA'] = A1.GPA.round(1)
A1 = A1.drop(columns=['Age', 'TPAScore'])
x, r = kanon(A1, ['CohortYear', 'Programme', 'Gender', 'AgeGroup'], ['AgeGroup', 'Gender', 'Programme'], fixed='CohortYear'); rep['A1'] = r; A1 = x
A1 = random_ids(A1).sort_values('StudentID')
A1 = A1[['StudentID', 'CohortYear', 'Faculty', 'DegreeType', 'Programme', 'Gender', 'AgeGroup', 'HighSchoolTrack', 'AdmissionPathway', 'TPAScoreRange',
         'PrepGPA', 'GPA', 'SemestersCompleted', 'LeaveCount', 'DropoutStatus', 'Fold']]

# ---------------- University A, master's ----------------
def dom(v):
    if pd.isna(v): return v
    if v == CFG['home_city']: return 'Same city'
    if any(k in v for k in CFG['province_keywords']): return 'Same province'
    return 'Different province or unknown'
A2['Domicile'] = A2.Domicile.map(dom)
A2 = A2.drop(columns=['MaritalStatus', 'ParentalIncome'])
A2['TOEFLScoreRange'] = A2.TOEFLScore.map(lambda v: band(v, 400, 600, 50))
A2 = A2.drop(columns=['TOEFLScore'])
A2['SemesterGPA'] = A2.SemesterGPA.round(1); A2['CumulativeGPA'] = A2.CumulativeGPA.round(1)
A2 = A2.sort_values(['StudentID', 'SemesterNumber'])
fmt = lambda p: f"{int(p)//10}/{int(p)//10+1} " + ('Odd' if int(p) % 10 == 1 else 'Even')
lastp = A2.groupby('StudentID').AcademicPeriod.last()
A2['GraduationPeriod'] = np.where(A2.GraduationDate.notna(), A2.StudentID.map(lastp).map(fmt), None)
A2 = A2.drop(columns=['GraduationDate'])
last = A2.groupby('StudentID').last()
LEFT = {'Withdrawn', 'Dropout', 'Transferred'}
last['FinalStatus'] = np.where(last.GraduationStatus == 'Graduated', 'Graduated', np.where(last.SemesterStatus.isin(LEFT), 'Left without degree', 'Still enrolled'))
A2['FinalStatus'] = A2.StudentID.map(last.FinalStatus)
# course codes -> random codes (one consistent code per course)
codes = sorted({c.strip() for s in A2.CourseList.dropna() for c in s.split(',') if c.strip()})
newc = [f'C{n:03d}' for n in rng.choice(np.arange(100, 1000), len(codes), replace=False)]
cmap = dict(zip(codes, newc)); cmap['UNDEFINED'] = 'UNDEFINED'
A2['CourseList'] = A2.CourseList.map(lambda s: s if pd.isna(s) else ', '.join(cmap[c.strip()] for c in s.split(',') if c.strip()))
st = last.reset_index()[['StudentID', 'Gender', 'AgeRange', 'Domicile', 'CohortYear']]
x, r = kanon(st, ['CohortYear', 'Gender', 'AgeRange', 'Domicile'], ['Domicile', 'AgeRange', 'Gender'], fixed='CohortYear'); rep['A2'] = r
x = x.set_index('StudentID')
for c in ['Gender', 'AgeRange', 'Domicile']: A2[c] = A2.StudentID.map(x[c])
A2 = random_ids(A2).sort_values(['StudentID', 'SemesterNumber'])
A2 = A2[['StudentID', 'AcademicPeriod', 'SemesterNumber', 'Faculty', 'Programme', 'Gender', 'AgeRange', 'Domicile', 'CohortYear', 'FundingScheme', 'TOEFLScoreRange',
         'SemesterGPA', 'CumulativeGPA', 'CoursesTaken', 'CoursesUngraded', 'GradeA', 'GradeAB', 'GradeB', 'GradeBC', 'GradeC', 'GradeD', 'GradeE', 'CourseList',
         'SemesterStatus', 'GraduationStatus', 'GraduationPeriod', 'FinalStatus', 'Fold']]
rep['A2_final'] = last.FinalStatus.value_counts().to_dict()

# ---------------- University B ----------------
out = {}
for nm, d in [('B1', B1), ('B2', B2)]:
    d = d.copy(); d['GPA'] = d.GPA.round(1); d['SemesterGPA'] = d.SemesterGPA.round(1)
    x, r = kanon(d, ['EntryPeriod', 'Programme', 'Gender', 'FundingScheme', 'EnrolmentType'], ['EnrolmentType', 'FundingScheme', 'Gender', 'Programme'], fixed='EntryPeriod'); rep[nm] = r
    out[nm] = random_ids(x).sort_values('StudentID')
B1, B2 = out['B1'], out['B2']
for k, d in dict(A1=A1, A2=A2, B1=B1, B2=B2).items(): d.reset_index(drop=True, inplace=True)
pd.to_pickle(dict(A1=A1, A2=A2, B1=B1, B2=B2), 'frames.pkl')
json.dump(rep, open('anon_report.json', 'w'), indent=1, default=str)
print(json.dumps(rep, indent=1, default=str))
