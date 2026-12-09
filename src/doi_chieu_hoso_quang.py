"""Đối chiếu lại issue bằng bảng nguồn, không gọi các checker TODO-1/2."""
import csv
from collections import Counter
from pathlib import Path

def read(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

base = Path('lo/CAB-B01/hoso')
manifest = read(base / 'manifest.csv')
files = {r['file']: r for r in manifest}
forms = {r['consent_id']: r for r in read(base / 'phieu_dong_y.csv')}
people = {r['person_id']: r for r in read(base / 'nguoi_tham_gia.csv')}
splits = {r['file']: r['split'] for r in read(base / 'chia_tap.csv')}
coverage = Counter((people[r['person_id']]['phu_kien'], r['light']) for r in manifest if r['source']=='real')
import json
target = json.loads((base / 'muc_tieu.json').read_text(encoding='utf-8'))['muc_tieu_moi_o']
results = []
for issue in read('ket-qua/issue_quang.csv'):
    obj, rule = issue['doi_tuong'], issue['quy_tac_script']
    row = files.get(obj)
    details = ''
    valid = False
    if rule in ('thieu_phieu', 'phieu_khong_ton_tai', 'phieu_sai_nguoi', 'phieu_khong_hop_le'):
        form = forms.get(row['consent_id'])
        if rule == 'thieu_phieu':
            valid = row['source']=='real' and not row['consent_id']
            details = f"source={row['source']}; consent_id={row['consent_id'] or '(trống)'}"
        elif rule == 'phieu_khong_ton_tai':
            valid = row['source']=='real' and bool(row['consent_id']) and form is None
            details = 'consent_id=' + row['consent_id']
        elif rule == 'phieu_sai_nguoi':
            valid = row['source']=='real' and form is not None and form['person_id'] != row['person_id']
            details = f"manifest.person_id={row['person_id']}; phiếu.person_id={form['person_id']}"
        else:
            defects = [k+'='+form[k] for k in ('muc_dich','du_lieu','thoi_han','rut_lai','lien_he','don_vi') if form[k]!='1']
            if form['nguoi_tick']!='nguoi_tham_gia': defects.append('nguoi_tick='+form['nguoi_tick'])
            if form['trang_thai']=='da_rut': defects.append('trang_thai=da_rut')
            valid = row['source']=='real' and bool(defects)
            details = row['consent_id'] + ': ' + '; '.join(defects)
    elif rule == 'synth_trong_test':
        valid = row['source'] in ('synth','synthetic') and splits[obj]=='test'
        details = f"source={row['source']}; split={splits[obj]}"
    elif rule == 'ro_ri_nguoi':
        clips = [r for r in manifest if r['person_id']==obj]
        valid = {'train','test'}.issubset({splits[r['file']] for r in clips})
        details = '; '.join(r['file']+'='+splits[r['file']] for r in clips)
    elif rule == 'o_thieu':
        key = tuple(issue['vi_tri'].split('|'))
        valid = coverage[key] < target
        details = f"clip real={coverage[key]}; mục tiêu={target}"
    results.append(dict(ma_issue=issue['ma_issue'], doi_tuong=obj, vi_tri=issue['vi_tri'], quy_tac=rule,
                        ket_qua='khop_du_lieu_nguon' if valid else 'can_xem_lai', doi_chieu=details))
with open('ket-qua/doi_chieu_hoso_quang.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(results[0])); writer.writeheader(); writer.writerows(results)
print(f"Đối chiếu {len(results)} issue: {sum(r['ket_qua']=='khop_du_lieu_nguon' for r in results)} khớp bảng nguồn")
if not all(r['ket_qua']=='khop_du_lieu_nguon' for r in results): raise SystemExit(1)
