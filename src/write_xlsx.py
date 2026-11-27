import pandas as pd, numpy as np, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
F = pd.read_pickle('frames_v11.pkl'); R = json.load(open('anon_report.json'))
OUT = 'release'; os.makedirs(OUT + '/csv', exist_ok=True)
ddA = pd.read_excel('A_v5.xlsx', 'Data_Dictionary'); ddB = pd.read_excel('B_v5.xlsx', 'Data_Dictionary')
def fixdd(dd, frames):
    rows = []
    for _, r in dd.iterrows():
        rows.append(r.to_dict())
    out = []
    for r in rows:
        sh, v = r['Sheet'], r['Variable']
        if v == 'Age':
            r.update(Variable='AgeGroup', Type='Ordinal', Description='Age group in years at data extraction', **{'Values / range': '<=20; 21; 22; >=23'})
        if v == 'Domicile':
            r.update(Description='Region of domicile (generalised from regency or city)', **{'Values / range': 'Surabaya; Other East Java; Outside East Java or unknown'})
        if v == 'GraduationDate':
            r.update(Variable='GraduationPeriod', Type='Categorical', Description='Academic year and term of graduation (generalised from the exact date); blank if not graduated', **{'Values / range': '2016/2017 Odd to 2025/2026 Odd'})
        if v == 'Faculty':
            r['Description'] = 'Generic faculty code (F01-F07)'
        if v == 'TOEFLScore':
            r['Description'] = 'English proficiency test score; recorded only for graduated students (required for graduation)'
        out.append(r)
        if v == 'GraduationDate':
            out.append(dict(Sheet=sh, Variable='FinalStatus', Type='Categorical', Description="Student's final status at extraction, repeated on every row of the student",
                            **{'Values / range': 'Graduated; Left without degree; Still enrolled', 'Missing (n)': 0}))
    dd = pd.DataFrame(out)
    for i, r in dd.iterrows():
        f = frames[r['Sheet']]
        if r['Variable'] in f.columns: dd.loc[i, 'Missing (n)'] = int(f[r['Variable']].isna().sum())
        if r['Variable'] == 'StudentID': dd.loc[i, 'Description'] = 'Sequential identifier (auto ID) of the student within this sheet; not linked to the original student number'
    return dd
A = {'S1_Undergraduate': F['A1'], 'S2_Master': F['A2']}; B = {'S1_Undergraduate': F['B1'], 'S2_Master': F['B2']}
ddA = fixdd(ddA, A); ddB = fixdd(ddB, B)
a1, a2 = R['A1'], R['A2']; b1, b2 = R['B1'], R['B2']
readA = ["EduPath-ID - Institut Teknologi Sepuluh Nopember (ITS), Surabaya, Indonesia: undergraduate and master's student academic records", None, 'CONTENTS',
 "S1 = Sarjana (undergraduate or bachelor's level); S2 = Magister (master's level). GPA = grade point average (IPK) on a 0-4 scale; SKS = semester credit unit.",
 'S1_Undergraduate: one row per undergraduate student (13,552 students; cohorts 2019-2021; 62 programmes; 7 faculties).',
 "S2_Master: one row per master's student per semester (2,704 semester records of 684 students of the Master's Programme in Informatics; cohorts 2015-2025).",
 'Data_Dictionary: description, type, value range, and number of missing values of every variable.', None, 'OBSERVATION WINDOW (CENSORING)',
 'S1_Undergraduate was extracted at the end of the even term of 2022/2023, when most students of the 2019, 2020, and 2021 cohorts had completed 8, 6, and 4 semesters (SemestersCompleted). "Not dropout" therefore means "not dropped out within the observed semesters"; later dropout is not recorded.',
 'S2_Master covers academic periods up to 2025/2026 Odd. FinalStatus gives the status of each student at extraction: Graduated 400, Left without degree 61, Still enrolled 223.', None, 'TARGET LABELS',
 'S1_Undergraduate / DropoutStatus: Not dropout 13,264, Dropout 288.',
 'S2_Master / GraduationStatus: recorded per semester; a student is graduated when the last semester row shows Graduated (400 of 684 students).', None, 'ANONYMISATION AND CLEANING',
 'Student names were removed. Student numbers were replaced by sequential identifiers starting from 1 in each sheet; no table linking them to the original numbers was kept. Faculty names were replaced by codes F01-F07.',
 'Generalisation: exact age was replaced by AgeGroup (S1); domicile was grouped into three regions and the exact graduation date was replaced by the graduation term (S2).',
 f"Local suppression for 5-anonymity (empty cells): S1 quasi-identifiers CohortYear, Programme, Gender, AgeGroup - AgeGroup suppressed for {a1['AgeGroup']} students, Gender for {a1['Gender']}, Programme for {a1['Programme']}. "
 f"S2 quasi-identifiers CohortYear, Gender, AgeRange, MaritalStatus, Domicile - Domicile suppressed for {a2['Domicile']} students, MaritalStatus for {a2['MaritalStatus']}, AgeRange for {a2['AgeRange']}, Gender for {a2['Gender']}. Every combination of quasi-identifiers is shared by at least 5 students.",
 'Missing values were not imputed. Placeholders were converted to empty cells ("_" in ParentalIncome, a TOEFL score of 0 or of 495 for students who had not graduated).',
 'Zero values in GPA or course counts are retained as recorded and may indicate grades not yet released.', None, 'BENCHMARK FOLDS',
 'Fold (S1_Undergraduate): stratified 10-fold split of all students by DropoutStatus (random seed 42).',
 'Fold (S2_Master): stratified 10-fold split of the 410 students of the 2015-2022 cohorts by final GraduationStatus (random seed 42); all semester rows of a student share the same fold; empty for the 2023-2025 cohorts.',
 None, 'LICENCE: CC BY 4.0. CSV copies of the data sheets are provided in the same repository.']
readB = ["EduPath-ID - Universitas Trunojoyo Madura (UTM), Bangkalan, Indonesia: undergraduate and master's student registration records", None, 'CONTENTS',
 "S1 = Sarjana (undergraduate or bachelor's level); S2 = Magister (master's level). GPA = grade point average (IPK) on a 0-4 scale; SKS = semester credit unit.",
 'S1_Undergraduate: one row per undergraduate student (19,366 students; 28 programmes; entry periods 2020/2021 Odd to 2026/2027 Odd).',
 "S2_Master: one row per master's student (320 students; 13 programmes; entry periods 2022/2023 Odd to 2026/2027 Odd).",
 'Data_Dictionary: description, type, value range, and number of missing values of every variable.', None, 'STATUS LABEL',
 'The data are a registration snapshot taken in the first term (Odd) of 2026/2027 and contain only students registered at that time. Students who had already graduated or left are not included.',
 'StudentStatus is a registration status, not a dropout decision: Non-active means that the student did not register (no payment and no approved study plan) in the snapshot term.',
 'StudentStatus (S1): Active 15,906, Non-active 2,306, Off-campus learning (MBKM) 1,113, On leave 41. StudentStatus (S2): Active 261, Non-active 56, On leave 3.', None, 'ANONYMISATION AND CLEANING',
 'Student numbers were replaced by sequential identifiers starting from 1 in each sheet; no table linking them to the original numbers was kept.',
 'Diploma, doctoral, and professional programme records were excluded (934 records). 6 duplicated records were removed. Variable names and category labels were translated into English.',
 f"Local suppression for 5-anonymity (empty cells) on the quasi-identifiers EntryPeriod, Programme, Gender, FundingScheme, EnrolmentType: S1 - EnrolmentType {b1['EnrolmentType']}, FundingScheme {b1['FundingScheme']}, Gender {b1['Gender']}, Programme {b1['Programme']} students; "
 f"S2 - EnrolmentType {b2['EnrolmentType']}, FundingScheme {b2['FundingScheme']}, Gender {b2['Gender']}, Programme {b2['Programme']} students. Every combination of quasi-identifiers is shared by at least 5 students.",
 'Students of the 2026/2027 entry period have zero CreditsEarned and GPA because no semester had been completed at extraction. SemesterGPA is zero when grades for the latest semester had not been released.', None, 'BENCHMARK FOLDS',
 'Fold: stratified 10-fold split by Non-active status (random seed 42) of all students who had completed at least one semester, S1 and S2 together; empty for the 2026/2027 entry period.',
 None, 'LICENCE: CC BY 4.0. CSV copies of the data sheets are provided in the same repository.']
HF = Font(bold=True, color='FFFFFF'); HFILL = PatternFill('solid', fgColor='1F4E79')
def write(path, readme, sheets, dd, tag):
    wb = Workbook(); ws = wb.active; ws.title = 'README'
    for i, line in enumerate(readme, 1):
        c = ws.cell(i, 1, line)
        if line and (line.isupper() or i == 1 or line.startswith('LICENCE')): c.font = Font(bold=True, size=12 if i == 1 else 11)
        c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.column_dimensions['A'].width = 150
    for name, df in list(sheets.items()) + [('Data_Dictionary', dd)]:
        w = wb.create_sheet(name); cols = list(df.columns)
        for j, c in enumerate(cols, 1):
            x = w.cell(1, j, c); x.font = HF; x.fill = HFILL
        for i, row in enumerate(df.itertuples(index=False), 2):
            for j, v in enumerate(row, 1):
                if v is None or (isinstance(v, float) and np.isnan(v)) or v is pd.NA: continue
                if isinstance(v, (np.integer,)): v = int(v)
                if isinstance(v, (np.floating,)): v = float(v)
                if c := None: pass
                w.cell(i, j, v)
        for j, c in enumerate(cols, 1):
            w.column_dimensions[get_column_letter(j)].width = min(max(len(str(c)) + 2, 10), 60 if name == 'Data_Dictionary' else 28)
        w.freeze_panes = 'A2'
        if name != 'Data_Dictionary':
            out = df.copy()
            if 'Fold' in out: out['Fold'] = out['Fold'].astype('Int64')
            out.to_csv(f'{OUT}/csv/EduPath-ID_{tag}_{name}.csv', index=False)
    wb.save(path)
for d in (A, B):
    for k, v in d.items():
        if 'Fold' in v: v['Fold'] = v['Fold'].astype('Int64')
write(f'{OUT}/EduPath-ID_ITS.xlsx', readA, A, ddA, 'ITS'); write(f'{OUT}/EduPath-ID_UTM.xlsx', readB, B, ddB, 'UTM')
ddA.to_pickle('ddA.pkl'); ddB.to_pickle('ddB.pkl')
print(os.listdir(OUT), os.listdir(OUT + '/csv'))
