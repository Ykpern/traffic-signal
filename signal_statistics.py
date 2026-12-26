"""Multi-seed paired experiment confidence and improvement metrics."""

from statistics import mean,stdev
from traffic_simulator import simulate

def analyze(data):
    pairs=[]
    for seed in data["seeds"]:
        fixed=simulate(data["ticks"],False,seed)
        adaptive=simulate(data["ticks"],True,seed)
        # Select a comparable numerical metric from simulator output.
        fields=[k for k in fixed if isinstance(fixed[k],(int,float)) and k in adaptive]
        pairs.append({"seed":seed,"differences":{k:adaptive[k]-fixed[k] for k in fields}})
    fields=pairs[0]["differences"] if pairs else {}
    stats={}
    for key in fields:
        values=[r["differences"][key] for r in pairs]
        stats[key]={"mean_delta":mean(values),"standard_error":stdev(values)/len(values)**.5 if len(values)>1 else 0}
    return {"paired_trials":pairs,"statistics":stats}
