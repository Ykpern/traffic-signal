from traffic_simulator import simulate
a = simulate(100, False)
b = simulate(100, True)
assert a['served'] + a['remaining'] == b['served'] + b['remaining']
assert a == simulate(100, False)
assert a['mean_queue'] >= 0
print('3 checks passed')
