class InvestmentOptimizer:
    """Оптимизация портфеля с процентными ставками в долях или процентах."""

    def check_data(self, stocks, budget):
        """Проверка входных данных."""
        if budget < 0:
            raise ValueError("Бюджет не может быть отрицательным")
        for cost, profit in stocks:
            if cost <= 0:
                raise ValueError("Цена акции должна быть больше нуля")

    def max_profit_1d(self, stocks, budget):
        """Рюкзак 0/1: dp[k] - максимальная прибыль при бюджете k."""
        self.check_data(stocks, budget)
        dp = [0] * (budget + 1)
        chosen = [[] for _ in range(budget + 1)]
        for cost, profit in stocks:
            # Идём справа налево, чтобы не купить одну акцию дважды
            for k in range(budget, cost - 1, -1):
                if dp[k - cost] + profit > dp[k]:
                    dp[k] = dp[k - cost] + profit
                    chosen[k] = chosen[k - cost] + [(cost, profit)]
        return dp[budget], chosen[budget]

    def _stock_table(self, stocks, limit, years):
        """dp[i][j] - прибыль первых i акций при вложении не более j."""
        dp = [[0] * (limit + 1) for _ in range(len(stocks) + 1)]
        for i, (cost, profit) in enumerate(stocks, start=1):
            # Прибыль акции за весь срок с реинвестированием
            gain = profit if years == 1 else cost * ((1 + profit / cost) ** years - 1)
            for j in range(limit + 1):
                dp[i][j] = dp[i - 1][j]
                if cost <= j:
                    dp[i][j] = max(dp[i][j], dp[i - 1][j - cost] + gain)
        return dp

    def _best_split(self, table, bond_rate, budget, years):
        """Выбирает сумму в акциях; остаток бюджета идёт в облигации."""
        bond_gain = (1 + bond_rate) ** years - 1

        def total(j):
            return table[-1][j] + (budget - j) * bond_gain

        j = max(range(len(table[-1])), key=total)
        return round(total(j), 2), j, budget - j

    def max_profit_2d(self, stocks, bonds, total_budget, risk_limit):
        self.check_data(stocks, total_budget)
        bond_rate = self._normalize_rate(bonds)
        risk_fraction = self._normalize_rate(risk_limit)
        if risk_fraction > 1:
            raise ValueError("Ограничение риска должно быть от 0 до 100%")
        limit = int(total_budget * risk_fraction)
        table = self._stock_table(stocks, limit, 1)
        return self._best_split(table, bond_rate, total_budget, 1)

    def max_profit_3d(self, stocks, bonds, total_budget, risk_limit, years):
        """Третье измерение - срок: dp[t][i][j]. Портфель держится весь срок t."""
        self.check_data(stocks, total_budget)
        if years < 1:
            raise ValueError("Срок должен быть не меньше 1 года")
        bond_rate = self._normalize_rate(bonds)
        risk_fraction = self._normalize_rate(risk_limit)
        if risk_fraction > 1:
            raise ValueError("Ограничение риска должно быть от 0 до 100%")
        limit = int(total_budget * risk_fraction)
        dp = [self._stock_table(stocks, limit, t) for t in range(1, years + 1)]
        return self._best_split(dp[years - 1], bond_rate, total_budget, years)

    def greedy_profit_1d(self, stocks, budget):
        """Жадный алгоритм: берём акции по убыванию отношения прибыль/цена."""
        self.check_data(stocks, budget)
        total, chosen = 0, []
        for cost, profit in sorted(stocks, key=lambda s: s[1] / s[0], reverse=True):
            if cost <= budget:
                budget -= cost
                total += profit
                chosen.append((cost, profit))
        return total, chosen

    def greedy_profit_2d(self, stocks, bonds, total_budget, risk_limit):
        """Жадный вариант: акции в пределах лимита, остаток в облигации."""
        self.check_data(stocks, total_budget)
        bond_rate = self._normalize_rate(bonds)
        risk_fraction = self._normalize_rate(risk_limit)
        if risk_fraction > 1:
            raise ValueError("Ограничение риска должно быть от 0 до 100%")
        limit = int(total_budget * risk_fraction)
        profit, chosen = self.greedy_profit_1d(stocks, limit)
        stocks_amount = sum(cost for cost, _ in chosen)
        bonds_amount = total_budget - stocks_amount
        total = profit + bonds_amount * bond_rate
        return round(total, 2), stocks_amount, bonds_amount

    def compare_with_greedy(self, stocks, bonds, total_budget, risk_limit):
        """Сравнивает прибыль динамического и жадного решений."""
        dp_1d = self.max_profit_1d(stocks, total_budget)[0]
        greedy_1d = self.greedy_profit_1d(stocks, total_budget)[0]
        dp_2d = self.max_profit_2d(
            stocks, bonds, total_budget, risk_limit
        )[0]
        greedy_2d = self.greedy_profit_2d(
            stocks, bonds, total_budget, risk_limit
        )[0]
        return {
            "one_dimensional": {
                "dynamic_programming": dp_1d,
                "greedy": greedy_1d,
                "difference": dp_1d - greedy_1d,
            },
            "two_dimensional": {
                "dynamic_programming": dp_2d,
                "greedy": greedy_2d,
                "difference": dp_2d - greedy_2d,
            },
        }

    def visualize(self, stocks, max_budget, path="profit_by_budget.png"):
        try:
            import matplotlib.pyplot as plt
        except ImportError as exc:
            raise RuntimeError(
                "Для построения графика установите matplotlib: "
                "python -m pip install matplotlib"
            ) from exc

        budgets = range(max_budget + 1)
        profits = [self.max_profit_1d(stocks, b)[0] for b in budgets]
        plt.plot(budgets, profits)
        plt.title("Зависимость прибыли от бюджета")
        plt.xlabel("Бюджет")
        plt.ylabel("Максимальная прибыль")
        plt.grid(True)
        plt.savefig(path)
        plt.close()

    @staticmethod
    def _normalize_rate(value):
        """Принимает ставку как долю или как процентное число."""
        value = float(value)
        if value < 0:
            raise ValueError("Ставка не может быть отрицательной")
        return value / 100 if value > 1 else value


def main():
    optimizer = InvestmentOptimizer()
    stocks = [(100, 10), (200, 30), (150, 20)]  # (стоимость, прибыль)
    budget = 300
    bond_rate = 0.05  # доходность облигаций 5%
    risk_limit = 0.5  # не более 50% в акции

    print("\n Одномерное ДП")
    profit, chosen = optimizer.max_profit_1d(stocks, budget)
    print("Прибыль:", profit)
    print("Выбранные акции:", chosen)

    print("\n Двумерное ДП")
    profit, in_stocks, in_bonds = optimizer.max_profit_2d(stocks, bond_rate, budget, risk_limit)
    print(f"Акции: {in_stocks}, облигации: {in_bonds}, прибыль: {profit}")

    print("\n Временной горизонт")
    for years in range(1, 6):
        result = optimizer.max_profit_3d(stocks, bond_rate, budget, risk_limit, years)
        print(f"Лет: {years}, прибыль: {result[0]}")

    print("\n Сравнение с жадным алгоритмом")
    demo = [(10, 60), (20, 100), (30, 120)]
    print("1D жадный:", optimizer.greedy_profit_1d(demo, 50)[0])
    print("1D ДП:", optimizer.max_profit_1d(demo, 50)[0])
    print("2D жадный:", optimizer.greedy_profit_2d(stocks, bond_rate, budget, risk_limit)[0])
    print("2D ДП:", optimizer.max_profit_2d(stocks, bond_rate, budget, risk_limit)[0])

    optimizer.visualize(stocks, budget)
    print("\nГрафик сохранён: profit_by_budget.png")


if __name__ == "__main__":
    main()