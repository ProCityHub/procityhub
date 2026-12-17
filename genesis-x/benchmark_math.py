"""Synthetic arithmetic microbenchmark, not an intelligence benchmark."""
import json
import platform
import statistics
from time import perf_counter_ns
from brain import canonical_lattice_score, ALPHA, BETA


def benchmark():
    inputs = [(1.0, float(i), float(i+1)) for i in range(1, 1001)]
    functions = {"canonical_log": canonical_lattice_score,
                 "direct_power": lambda o,a,b: o*a**ALPHA*b**BETA}
    output = {}
    for name, fn in functions.items():
        durations = []
        for _ in range(7):
            start = perf_counter_ns()
            values = [fn(*v) for v in inputs]
            durations.append(perf_counter_ns()-start)
        output[name] = {"median_ns": statistics.median(durations),
                        "raw_ns": durations, "evaluations_per_trial": len(values)}
    output["max_absolute_difference"] = max(abs(functions["canonical_log"](*v) -
                                             functions["direct_power"](*v)) for v in inputs)
    return {"python": platform.python_version(), "platform": platform.platform(), "results": output}


if __name__ == "__main__":
    print(json.dumps(benchmark(), sort_keys=True))
