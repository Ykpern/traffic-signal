"""Compare fixed and adaptive traffic controls across several reproducible seeds, calculate mean queue and throughput, and rank policies against a defined experiment setup."""
from traffic_simulator import simulate
from statistics import mean

def base_run(data):
    reports = {}
    for name, adaptive in [('fixed', False), ('adaptive', True)]:
        trials = [simulate(data['ticks'], adaptive, seed) for seed in data['seeds']]
        if not trials:
            raise ValueError('Seeds required')
        reports[name] = {'trials': trials, 'mean_served': round(mean((r['served'] for r in trials)), 2), 'mean_queue': round(mean((r['mean_queue'] for r in trials)), 2), 'mean_remaining': round(mean((r['remaining'] for r in trials)), 2)}
    return {'policies': reports, 'best_queue_policy': min(reports, key=lambda k: reports[k]['mean_queue']), 'conservation': all((a['served'] + a['remaining'] == b['served'] + b['remaining'] for a, b in zip(reports['fixed']['trials'], reports['adaptive']['trials'])))}


from signal_statistics import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
