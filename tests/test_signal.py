import unittest
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from trendlens.market_data import completed_sessions
from trendlens.signal import compute_signal


class SignalTests(unittest.TestCase):
    def prices(self, aapl_close, spy_close):
        dates = pd.bdate_range("2026-01-05", periods=len(aapl_close))
        return pd.DataFrame(
            {
                "AAPL_Open": aapl_close,
                "AAPL_Close": aapl_close,
                "SPY_Close": spy_close,
            },
            index=dates,
        )

    def test_buy_requires_both_filters(self):
        aapl = [100.0 + i * 0.1 for i in range(20)] + [120.0]
        spy = [100.0] * 21
        signal = compute_signal(self.prices(aapl, spy))
        self.assertTrue(signal.buy)
        self.assertTrue(signal.relative_strength_pass)
        self.assertTrue(signal.trend_filter_pass)
        self.assertEqual(signal.label, "UP / BUY")

    def test_equal_relative_return_is_not_a_buy(self):
        close = [100.0 + i for i in range(21)]
        signal = compute_signal(self.prices(close, close))
        self.assertFalse(signal.buy)
        self.assertFalse(signal.relative_strength_pass)
        self.assertTrue(signal.trend_filter_pass)

    def test_close_at_or_below_sma_fails_trend_filter(self):
        aapl = [100.0] * 20 + [90.0]
        signal = compute_signal(self.prices(aapl, [100.0] * 21))
        self.assertFalse(signal.buy)
        self.assertFalse(signal.trend_filter_pass)

    def test_requires_twenty_completed_sessions(self):
        data = self.prices([100.0] * 19, [100.0] * 19)
        with self.assertRaisesRegex(ValueError, "at least 20"):
            compute_signal(data)


class CompletedSessionTests(unittest.TestCase):
    def test_drops_current_day_before_close_buffer(self):
        today = datetime(2026, 12, 7, 12, 0, tzinfo=ZoneInfo("America/New_York"))
        index = pd.to_datetime(["2026-12-04", "2026-12-07"])
        prices = pd.DataFrame({"AAPL_Close": [100.0, 101.0]}, index=index)
        result = completed_sessions(prices, today)
        self.assertEqual(list(result.index.date), [pd.Timestamp("2026-12-04").date()])

    def test_keeps_current_day_after_close_buffer(self):
        after_close = datetime(2026, 12, 7, 16, 16, tzinfo=ZoneInfo("America/New_York"))
        index = pd.to_datetime(["2026-12-04", "2026-12-07"])
        prices = pd.DataFrame({"AAPL_Close": [100.0, 101.0]}, index=index)
        result = completed_sessions(prices, after_close)
        self.assertEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()
