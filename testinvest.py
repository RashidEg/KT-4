import unittest

from invest import InvestmentOptimizer


class InvestmentOptimizerTests(unittest.TestCase):
    def setUp(self):
        self.opt = InvestmentOptimizer()
        self.stocks = [(100, 10), (200, 30), (150, 20)]

    def test_1d(self):
        self.assertEqual(self.opt.max_profit_1d(self.stocks, 300), (40, [(100, 10), (200, 30)]))

    def test_zero_budget(self):
        self.assertEqual(self.opt.max_profit_1d(self.stocks, 0), (0, []))

    def test_2d(self):
        self.assertEqual(self.opt.max_profit_2d(self.stocks, 0.05, 300, 0.5), (27.5, 150, 150))

    def test_2d_accepts_percentage_inputs(self):
        self.assertEqual(self.opt.max_profit_2d(self.stocks, 5, 300, 50), (27.5, 150, 150))

    def test_one_year_equals_2d(self):
        self.assertEqual(self.opt.max_profit_3d(self.stocks, 0.05, 300, 0.5, 1), (27.5, 150, 150))

    def test_five_years(self):
        self.assertEqual(self.opt.max_profit_3d(self.stocks, 0.05, 300, 0.5, 5), (171.91, 150, 150))

    def test_dp_beats_greedy(self):
        demo = [(10, 60), (20, 100), (30, 120)]
        self.assertEqual(self.opt.greedy_profit_1d(demo, 50)[0], 160)
        self.assertEqual(self.opt.max_profit_1d(demo, 50)[0], 220)

    def test_greedy_comparison(self):
        result = self.opt.compare_with_greedy(self.stocks, 5, 300, 50)
        self.assertEqual(result["one_dimensional"]["dynamic_programming"], 40)
        self.assertEqual(result["one_dimensional"]["greedy"], 40)
        self.assertEqual(result["two_dimensional"]["dynamic_programming"], 27.5)
        self.assertEqual(result["two_dimensional"]["greedy"], 27.5)


if __name__ == "__main__":
    unittest.main()