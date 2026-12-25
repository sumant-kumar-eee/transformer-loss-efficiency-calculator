# Transformer Loss & Efficiency Calculator

A small, dependency-free Python tool for distribution/power transformer
loss and efficiency calculations.

## What it calculates
- Copper loss at any load fraction: `P_cu(x) = x^2 * P_cu_full_load`
- Efficiency at any load and power factor:
  `eta = (x * S_rated * pf) / (x * S_rated * pf + P_iron + x^2 * P_cu_fl)`
- Load fraction for maximum efficiency (iron loss = copper loss):
  `x_max = sqrt(P_iron / P_cu_full_load)`
- All-day (energy) efficiency from a 24-hour load schedule

## Run the example
```bash
python transformer_efficiency.py
```
The example uses a 500 kVA transformer with 1.1 kW iron loss and
5.5 kW full-load copper loss, and prints efficiency at 25/50/75/100%
load, the maximum-efficiency load, and all-day efficiency for a
sample daily schedule.

## Use in your own code
```python
from transformer_efficiency import Transformer

tx = Transformer(rated_kva=500, iron_loss_kw=1.1,
                 copper_loss_full_load_kw=5.5)
print(tx.efficiency_percent(0.75, power_factor=0.9))
print(tx.max_efficiency_load_fraction())
```

## Notes
Iron (core) loss is treated as constant at constant voltage and
frequency; copper loss scales with the square of load current.
Loss values should be taken from the transformer test certificate
(no-load loss and load loss at rated current).
