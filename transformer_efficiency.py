"""Transformer loss and efficiency calculator.

Iron (core) loss is constant at constant voltage/frequency.
Copper loss varies with the square of the load fraction:
    P_cu(x) = x^2 * P_cu_full_load
Efficiency at load fraction x and power factor pf:
    eta = (x * S_rated * pf) / (x * S_rated * pf + P_iron + x^2 * P_cu_fl)
Maximum efficiency occurs when P_iron = x^2 * P_cu_fl.
"""
import math
from dataclasses import dataclass


@dataclass
class Transformer:
    rated_kva: float
    iron_loss_kw: float
    copper_loss_full_load_kw: float

    def __post_init__(self):
        if min(self.rated_kva, self.iron_loss_kw,
               self.copper_loss_full_load_kw) <= 0:
            raise ValueError('Rating and losses must be positive.')

    def copper_loss_kw(self, load_fraction):
        return load_fraction ** 2 * self.copper_loss_full_load_kw

    def efficiency_percent(self, load_fraction, power_factor=0.9):
        if not 0 < power_factor <= 1:
            raise ValueError('Power factor must be in (0, 1].')
        output_kw = load_fraction * self.rated_kva * power_factor
        total_loss = self.iron_loss_kw + self.copper_loss_kw(load_fraction)
        return 100 * output_kw / (output_kw + total_loss)

    def max_efficiency_load_fraction(self):
        return math.sqrt(self.iron_loss_kw / self.copper_loss_full_load_kw)

    def all_day_efficiency_percent(self, schedule):
        """schedule: list of (hours, load_fraction, power_factor), total 24 h."""
        if abs(sum(h for h, _, _ in schedule) - 24) > 1e-9:
            raise ValueError('Schedule must total 24 hours.')
        energy_out = sum(h * x * self.rated_kva * pf for h, x, pf in schedule)
        energy_loss = sum(
            h * (self.iron_loss_kw + self.copper_loss_kw(x))
            for h, x, _ in schedule)
        return 100 * energy_out / (energy_out + energy_loss)


if __name__ == '__main__':
    # Example: 500 kVA distribution transformer
    tx = Transformer(rated_kva=500, iron_loss_kw=1.1,
                     copper_loss_full_load_kw=5.5)
    for x in (0.25, 0.5, 0.75, 1.0):
        print(f'{x:5.0%} load, pf 0.90: '
              f'{tx.efficiency_percent(x):.2f}% efficient, '
              f'copper loss {tx.copper_loss_kw(x):.3f} kW')
    x_max = tx.max_efficiency_load_fraction()
    print(f'Maximum efficiency at {x_max:.1%} load: '
          f'{tx.efficiency_percent(x_max):.2f}%')
    day = [(6, 0.3, 0.85), (10, 0.7, 0.92), (8, 0.45, 0.88)]
    print(f'All-day efficiency: {tx.all_day_efficiency_percent(day):.2f}%')
