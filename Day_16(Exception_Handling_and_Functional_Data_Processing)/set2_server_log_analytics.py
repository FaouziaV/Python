from __future__ import annotations
from collections import defaultdict
from itertools import chain, groupby, islice
from functools import reduce
from pathlib import Path
from statistics import mean
import json
import time
import tracemalloc


def parsed_records(path: str | Path):
    """Lazy generator; malformed JSON/fields are yielded as error records."""
    with Path(path).open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            try:
                raw = json.loads(line)
                service = str(raw["service"])
                timestamp = str(raw["timestamp"])
                response_ms = float(raw["response_ms"])
                level = str(raw["level"]).upper()
                if response_ms < 0:
                    raise ValueError("negative response time")
                yield {
                    "line": line_number,
                    "service": service,
                    "timestamp": timestamp,
                    "hour": timestamp[:13],
                    "response_ms": response_ms,
                    "level": level,
                }
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                yield {"line": line_number, "parse_error": f"{type(exc).__name__}: {exc}"}


def analyse(path: str | Path):
    records = list(parsed_records(path))
    valid = [r for r in records if "parse_error" not in r]
    malformed = [r for r in records if "parse_error" in r]

    ordered = sorted(valid, key=lambda r: (r["service"], r["hour"]))
    errors_per_service_hour = {
        f"{service} | {hour}": sum(r["level"] == "ERROR" for r in group)
        for (service, hour), group in groupby(ordered, key=lambda r: (r["service"], r["hour"]))
    }

    error_streams = (
        (r for r in valid if r["level"] == "ERROR" and r["service"] == service)
        for service in sorted({r["service"] for r in valid})
    )
    first_ten_errors = list(islice(chain.from_iterable(error_streams), 10))

    response_times = defaultdict(list)
    for record in valid:
        response_times[record["service"]].append(record["response_ms"])
    average_response = {
        service: round(mean(values), 2)
        for service, values in response_times.items()
    }

    max_reduce = reduce(
        lambda current, record: max(current, record["response_ms"]),
        valid,
        0.0,
    )
    max_builtin = max((r["response_ms"] for r in valid), default=0.0)
    return valid, malformed, errors_per_service_hour, first_ten_errors, average_response, max_reduce, max_builtin


def compare_comprehension_and_loop():
    """Compare time and peak traced memory for 100,000 generated log lines."""
    lines = [f'{{"service":"api","response_ms":{i % 900 + 100}}}' for i in range(100_000)]

    tracemalloc.start()
    start = time.perf_counter()
    comprehension_values = [json.loads(line)["response_ms"] for line in lines]
    comprehension_time = time.perf_counter() - start
    _, comprehension_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    start = time.perf_counter()
    loop_values = []
    for line in lines:
        loop_values.append(json.loads(line)["response_ms"])
    loop_time = time.perf_counter() - start
    _, loop_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    assert comprehension_values == loop_values
    return (comprehension_time, comprehension_peak, loop_time, loop_peak)


def main():
    root = Path(__file__).resolve().parent
    result = analyse(root / "data" / "server.log")
    valid, malformed, grouped, first_errors, averages, max_reduce, max_builtin = result

    print("SERVER LOG ANALYTICS")
    print(f"Parsed records: {len(valid)} | malformed lines: {len(malformed)}")
    print("\nMalformed lines (pipeline continued):")
    for item in malformed:
        print(f"   line {item['line']}: {item['parse_error']}")

    print("\n1) Error counts per service and hour (itertools.groupby):")
    for key, count in grouped.items():
        print(f"   {key}: {count}")

    print("\n2) First 10 ERROR records (chain + islice pipeline):")
    for record in first_errors:
        print(f"   line {record['line']} {record['service']} {record['timestamp']} "
              f"{record['response_ms']}ms")

    print("\n3) Average response time per service (defaultdict + comprehension):")
    for service, avg in sorted(averages.items()):
        print(f"   {service}: {avg:.2f} ms")

    print("\n4) Maximum response time:")
    print(f"   reduce(): {max_reduce:.2f} ms | built-in max(): {max_builtin:.2f} ms")
    assert max_reduce == max_builtin

    print("\n5) Comprehension versus explicit loop on 100,000 lines:")
    ct, cm, lt, lm = compare_comprehension_and_loop()
    print(f"   Comprehension: {ct:.4f}s, peak traced memory {cm / 1024 / 1024:.2f} MiB")
    print(f"   Explicit loop: {lt:.4f}s, peak traced memory {lm / 1024 / 1024:.2f} MiB")
    print("   Both build a list, so their peak memory is similar; timing varies by machine.")
    print("   A generator expression would use less memory when values can be consumed lazily.")


if __name__ == "__main__":
    main()
