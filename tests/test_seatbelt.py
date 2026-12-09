"""Kiểm hồi quy TODO-6 bằng các ca hình học nhỏ, không phụ thuộc lô chấm."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import kiem_cabin as qc


def belt(ident, poly, part='diagonal', seat='S1'):
    return dict(id=ident, category_id=2, attributes=dict(part=part, seat=seat),
                segmentation=[poly])


class SeatbeltTest(unittest.TestCase):
    def scan(self, belts, pose=None):
        person = dict(id=1, category_id=1,
                      attributes=dict(seat='S1', belt='fastened'))
        lot = dict(coco={'images': [dict(id=1, width=30, height=30)]},
                   anh={1: [person] + belts}, ten_lop={1: 'person', 2: 'seatbelt'},
                   pose={1: pose or {}})
        with patch.object(qc, 'FLAGS', []):
            qc.todo6_bai2_mat_na(lot)
            return [f['quy_tac'] for f in qc.FLAGS]

    def test_lap_or_wrong_seat_does_not_replace_diagonal(self):
        poly = [0, 0, 9, 0, 9, 9, 0, 9]
        self.assertEqual(self.scan([belt(2, poly, part='lap')]), ['thieu_mat_na'])
        self.assertEqual(self.scan([belt(2, poly, seat='S2')]), ['thieu_mat_na'])
        self.assertEqual(self.scan([belt(2, poly)]), [])

    def test_only_visible_wrist_inside_polygon_is_flagged(self):
        b = belt(2, [0, 0, 9, 0, 0, 9])
        p = dict(x='2', y='2', occluded='0', outside='0')
        self.assertEqual(self.scan([b], {10: p}), ['mat_na_phu_tay'])
        for changed in (dict(occluded='1'), dict(outside='1'), dict(x='8', y='8')):
            self.assertEqual(self.scan([b], {10: {**p, **changed}}), [])

    def test_overlap_uses_smaller_mask_and_strict_thirty_percent(self):
        a = belt(2, [0, 0, 9, 0, 9, 9, 0, 9])
        # 10x10 masks: giao 3x10 = đúng 30%, chưa tạo cờ.
        b = belt(3, [7, 0, 16, 0, 16, 9, 7, 9])
        self.assertEqual(self.scan([a, b]), [])
        b['segmentation'] = [[6, 0, 15, 0, 15, 9, 6, 9]]
        self.assertEqual(self.scan([a, b]), ['mat_na_trung'])
        small = belt(4, [1, 1, 2, 1, 2, 2, 1, 2])
        self.assertEqual(self.scan([a, small]), ['mat_na_trung'])


if __name__ == '__main__':
    unittest.main()
