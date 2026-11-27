import pandas as pd, numpy as np, json
from anon import kanon
A1 = pd.read_excel('A_v5.xlsx', 'S1_Undergraduate'); A2 = pd.read_excel('A_v5.xlsx', 'S2_Master')
B1 = pd.read_excel('B_v5.xlsx', 'S1_Undergraduate'); B2 = pd.read_excel('B_v5.xlsx', 'S2_Master')
rep = {}
# ---------- ITS undergraduate ----------
A1['AgeGroup'] = pd.cut(A1.Age, [0, 20, 21, 22, 99], labels=['<=20', '21', '22', '>=23']).astype(object)
A1.loc[A1.Age.isna(), 'AgeGroup'] = np.nan
A1 = A1.drop(columns='Age')
x, r = kanon(A1, ['CohortYear', 'Programme', 'Gender', 'AgeGroup'], ['AgeGroup', 'Gender', 'Programme'], fixed='CohortYear'); rep['A1'] = r; A1 = x
cols = list(A1.columns); cols.remove('AgeGroup'); cols.insert(cols.index('Gender') + 1, 'AgeGroup'); A1 = A1[cols]
# ---------- ITS master ----------
EJ = 'Sidoarjo Malang Gresik Ponorogo Jombang Kediri Tulungagung Bojonegoro Bangkalan Pamekasan Blitar Lamongan Jember Batu Tuban Sumenep Mojokerto Pasuruan Probolinggo Madiun Nganjuk'.split()
reg = lambda x: x if pd.isna(x) else ('Surabaya' if x == 'City of Surabaya' else ('Other East Java' if any(k in x for k in EJ) else 'Outside East Java or unknown'))
A2['Domicile'] = A2.Domicile.map(reg)
def term(d):
    if pd.isna(d): return np.nan
    d = pd.Timestamp(d); y = d.year if d.month >= 8 else d.year - 1
    return f'{y}/{y+1} ' + ('Odd' if d.month >= 8 or d.month == 1 else 'Even')
fmt = lambda p: f"{int(p)//10}/{int(p)//10+1} " + ('Odd' if int(p) % 10 == 1 else 'Even')
lastp = A2.sort_values('SemesterNumber').groupby('StudentID').AcademicPeriod.last()
A2['GraduationPeriod'] = np.where(A2.GraduationDate.notna(), A2.StudentID.map(lastp).map(fmt), None)
A2 = A2.drop(columns='GraduationDate')
A2 = A2.sort_values(['StudentID', 'SemesterNumber'])
last = A2.groupby('StudentID').last()
LEFT = {'Withdrawn', 'Dropout', 'Transferred'}
fs = np.where(last.GraduationStatus == 'Graduated', 'Graduated', np.where(last.SemesterStatus.isin(LEFT), 'Left without degree', 'Still enrolled'))
last['FinalStatus'] = fs
st = last.reset_index()[['StudentID', 'Gender', 'AgeRange', 'MaritalStatus', 'Domicile', 'CohortYear', 'GraduationPeriod']]
x, r = kanon(st, ['CohortYear', 'Gender', 'AgeRange', 'MaritalStatus', 'Domicile'], ['Domicile', 'MaritalStatus', 'AgeRange', 'Gender'], fixed='CohortYear'); rep['A2'] = r
x = x.set_index('StudentID')
for c in ['Gender', 'AgeRange', 'MaritalStatus', 'Domicile']: A2[c] = A2.StudentID.map(x[c])

A2['FinalStatus'] = A2.StudentID.map(last['FinalStatus'])
cols = list(A2.columns); cols.remove('FinalStatus'); cols.insert(cols.index('GraduationPeriod') + 1, 'FinalStatus'); cols.remove('Fold'); cols.append('Fold'); A2 = A2[cols]
rep['A2_final'] = last.FinalStatus.value_counts().to_dict()
t2 = last[last.CohortYear <= 2022]; rep['task2_final'] = pd.crosstab(t2.FinalStatus, t2.GraduationStatus).to_dict()
# ---------- UTM ----------
for nm in ['B1', 'B2']:
    d = B1 if nm == 'B1' else B2
    x, r = kanon(d, ['EntryPeriod', 'Programme', 'Gender', 'FundingScheme', 'EnrolmentType'], ['EnrolmentType', 'FundingScheme', 'Gender', 'Programme'], fixed='EntryPeriod'); rep[nm] = r
    if nm == 'B1': B1 = x
    else: B2 = x
pd.to_pickle(dict(A1=A1, A2=A2, B1=B1, B2=B2), 'frames_v11.pkl')
json.dump(rep, open('anon_report.json', 'w'), indent=1, default=str)
print(json.dumps(rep, indent=1, default=str))
