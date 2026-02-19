import unittest
from rca_engine.src.preprocessing import Preprocessor
from datetime import datetime

class TestPreprocessor(unittest.TestCase):

    def setUp(self):
        self.processor = Preprocessor()

    def test_clean_text(self):
        raw_text = "  Hello   World  \n This is   a test. "
        expected = "hello world this is a test."
        self.assertEqual(self.processor.clean_text(raw_text), expected)

    def test_extract_dates_simple(self):
        text = "Meeting on 15/01/2026."
        dates = self.processor.extract_dates(text)
        self.assertEqual(len(dates), 1)
        self.assertEqual(dates[0], datetime(2026, 1, 15))

    def test_extract_dates_multiple(self):
        text = "Start: 01/01/2026, End: 05/01/2026"
        dates = self.processor.extract_dates(text)
        self.assertEqual(len(dates), 2)
        self.assertEqual(dates[0], datetime(2026, 1, 1))
        self.assertEqual(dates[1], datetime(2026, 1, 5))

    def test_get_latest_date(self):
        text = "Start: 01/01/2026, Check: 05/01/2026, Final: 03/01/2026"
        # 05/01 is the latest
        latest = self.processor.get_latest_date(text)
        self.assertEqual(latest, "05/01/2026")

    def test_get_latest_date_none(self):
        text = "No dates here."
        self.assertIsNone(self.processor.get_latest_date(text))

if __name__ == '__main__':
    unittest.main()
