import argparse
import json
import random

def simulate(ticks, adaptive, seed=13):
    rng = random.Random(seed)
    queues = [0, 0]
    served = 0
    queue_sum = 0
    phase = 0
    for t in range(ticks):
        for d, p in enumerate((0.8, 0.3)):
            queues[d] += rng.random() < p
        if t % 10 == 0:
            phase = max(range(2), key=lambda d: queues[d]) if adaptive else t // 10 % 2
        departure = min(queues[phase], 1)
        queues[phase] -= departure
        served += departure
        queue_sum += sum(queues)
    return {'served': served, 'remaining': sum(queues), 'mean_queue': round(queue_sum / ticks, 2) if ticks else 0}
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--ticks', type=int, default=120)
    a = p.parse_args()
    print(json.dumps({'fixed': simulate(a.ticks, False), 'adaptive': simulate(a.ticks, True)}, indent=2))
