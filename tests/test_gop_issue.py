import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from gop_issue import COT, gop, phan_chua_kiem


class MergeIssuesTest(unittest.TestCase):
    def setUp(self):
        self.issue = dict.fromkeys(COT, 'evidence')
        self.issue.update(phan='oms', doi_tuong='3', vi_tri='ann=18;15', quy_tac_script='trung_ghe', quyet_dinh='loi_that')
        self.report = [dict(phan='oms', doi_tuong='3', vi_tri='ann=15;18', quy_tac='trung_ghe', muc='cao')]

    def test_annotation_order_and_duplicate_do_not_change_count(self):
        rows, missing = gop([[self.issue], [dict(self.issue, ma_issue='other')]], self.report)
        self.assertEqual(len(rows), 1)
        self.assertEqual(missing, [])

    def test_missing_high_oms_is_returned_without_inventing_review(self):
        rows, missing = gop([], self.report)
        self.assertEqual(rows, [])
        self.assertEqual(missing, self.report)

    def test_twenty_metadata_issues_do_not_replace_dms_oms_samples(self):
        rows = [dict(phan='hoso') for _ in range(20)]
        report = [dict(phan=p) for p in ('hoso', 'dms', 'oms')]
        self.assertEqual(phan_chua_kiem(rows, report), ['dms', 'oms'])
        self.assertEqual(phan_chua_kiem(rows + [dict(phan='dms'), dict(phan='oms')], report), [])

    def test_conflicting_review_and_stale_issue_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Hai bản kiểm'):
            gop([[self.issue, dict(self.issue, quyet_dinh='hop_le')]], self.report)
        with self.assertRaisesRegex(ValueError, 'không có trong report'):
            gop([[dict(self.issue, doi_tuong='999')]], self.report)


if __name__ == '__main__':
    unittest.main()
