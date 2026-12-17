"""Synthetic matched-validation benchmark; preserves earlier benchmark unchanged."""
import json
import math
import platform
import statistics
from time import perf_counter_ns
from brain import ALPHA, BETA
from logarithmic_rsi import positive, log_candidate


def direct(o,a,b):
    positive(o,a,b)
    return o*a**ALPHA*b**BETA


def logarithmic(o,a,b):
    positive(o,a,b)
    return math.exp(math.fsum((math.log(o),ALPHA*math.log(a),BETA*math.log(b))))


def benchmark():
    inputs = [(1.,float(i),float(i+1)) for i in range(1,1001)]
    report = {"python":platform.python_version(),"platform":platform.platform(),
              "arithmetic":{}, "recurrence":{}}
    for name,fn in (("direct",direct),("logarithmic",logarithmic)):
        times=[]
        for _ in range(7):
            start=perf_counter_ns()
            values=[fn(*v) for v in inputs]
            times.append(perf_counter_ns()-start)
        report["arithmetic"][name]={"raw_ns":times,"median_ns":statistics.median(times)}
    for n in (10,100,1000,10000):
        entry={}
        for mode in ("direct","logarithmic"):
            times=[]
            for _ in range(7):
                r=3. if mode=="direct" else math.log(3.)
                c=7. if mode=="direct" else math.log(7.)
                start=perf_counter_ns()
                for _ in range(n):
                    if mode=="direct":
                        positive(r,c)
                        r=r**BETA*c**ALPHA
                    else:
                        r=log_candidate(r,c)
                times.append(perf_counter_ns()-start)
            entry[mode]={"raw_ns":times,"median_ns":statistics.median(times),
                         "final":r if mode=="direct" else math.exp(r)}
        report["recurrence"][str(n)]=entry
    return report


if __name__=="__main__":
    print(json.dumps(benchmark(),sort_keys=True))
