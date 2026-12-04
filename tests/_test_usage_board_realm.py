"""`/usage/board` 的 realm 维度：范围必须一路传到 analytics / 序列 / 矩阵 / 环比。"""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import wb_proxy as P


class UsageBoardRealmTests(unittest.TestCase):
    def _build(self, realm):
        seen = {}
        def fake_analytics(realm=None, since=None, until=None):
            seen["analytics"] = realm
            return {"models": []}
        def fake_series(lo, hi, step, r=None):
            seen["series"] = r
            return {"series": []}
        def fake_perf(realm="all", **kw):
            seen["perf"] = realm
            return {"by_model": {}}
        def fake_heat(now, r=None):
            seen["heat"] = r
            return {"series": []}
        def fake_prev(period, start, now, step, r=None):
            seen["previous"] = r
            return None
        with mock.patch.object(P, "_warm_usage_board", lambda stop, progress: None), \
             mock.patch.object(P, "_usage_board_window", lambda p, s, u, now: (0, 1)), \
             mock.patch.object(P, "_compute_usage_analytics_uncached", fake_analytics), \
             mock.patch.object(P, "_board_series", fake_series), \
             mock.patch.object(P, "perf_stats", fake_perf), \
             mock.patch.object(P, "_board_heat", fake_heat), \
             mock.patch.object(P, "_board_previous", fake_prev):
            core, matrix = P._build_usage_board(("today", None, None, realm), True,
                                                mock.Mock(is_set=lambda: False), lambda a, b: None)
        return seen

    def test_realm_is_passed_through(self):
        seen = self._build("cn")
        self.assertEqual(seen["analytics"], "cn")
        self.assertEqual(seen["series"], "cn")
        self.assertEqual(seen["perf"], "cn")
        self.assertEqual(seen["heat"], "cn")
        self.assertEqual(seen["previous"], "cn")

    def test_all_maps_to_unfiltered_analytics(self):
        seen = self._build("all")
        self.assertIsNone(seen["analytics"])
        self.assertEqual(seen["perf"], "all")
        self.assertEqual(seen["series"], "all")


if __name__ == "__main__":
    unittest.main(verbosity=2)
