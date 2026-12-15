import unittest
from wastewater_qc_agent import evaluate_wastewater_qc


class WastewaterQCTests(unittest.TestCase):
    def test_pass(self):
        result = evaluate_wastewater_qc('test-pass', 90, 15, 20)
        self.assertEqual(result['status'], 'PASS')
        self.assertEqual(result['failures'], [])

    def test_fail_all(self):
        result = evaluate_wastewater_qc('test-fail', 72, 8, 45)
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(len(result['failures']), 3)

    def test_threshold_boundaries_pass(self):
        result = evaluate_wastewater_qc('test-border', 80, 10, 40)
        self.assertEqual(result['status'], 'PASS')

    def test_single_failure(self):
        result = evaluate_wastewater_qc('test-single', 79, 12, 30)
        self.assertEqual(result['status'], 'FAIL')
        self.assertEqual(len(result['failures']), 1)


if __name__ == '__main__':
    unittest.main()
