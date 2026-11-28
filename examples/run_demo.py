from simulator import Plant

print('case,actual_flow,measured_flow,head,power,calculated_efficiency_pct')
for label, kwargs in [('normal', {}), ('wear', {'wear': 0.8}), ('wear_and_bias', {'wear': 0.8, 'bias': 1.25})]:
    row = Plant().step(**kwargs)
    efficiency = 9.80665 * row['flow'] * row['head'] / 3600 / row['power'] * 100
    print(f"{label},{row['actual_flow']:.2f},{row['flow']:.2f},{row['head']:.2f},{row['power']:.2f},{efficiency:.2f}")
