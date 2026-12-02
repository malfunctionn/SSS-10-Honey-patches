"""Command line (spec 10.3). Owner: D.

  python -m hpsim.cli run cases/fixed/attack.json [--mode all|unpatched|patched|honeypatched]
                                                [--redact on|off|nofreed] [--pool N] [--json]
  python -m hpsim.cli compare results/demo.txt other/demo.txt
  python -m hpsim.cli suite cases/extra [--out results/after]

  python -m hpsim.cli bench cases/fixed/attack.json [--n 30] [--step 2] [--out results/bench/attack.txt]

`suite` runs every *.json in a folder (spec 11.5) and writes <out>/suite.txt and
<out>/suite.json. `bench` (spec 12, E3) runs the scenario n times per mode, each
time on a fresh proxy, and reports the response time of one request step
(1-based, default 2 = attack.json's second request). It does not judge results.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Optional

from hpsim import report, runner

# A table line (header or row): 8 columns, then the ms column, then the body.
_TABLE_LINE = re.compile(r"^(?:step|\d+) +(?:mode|unpatched|patched|honeypatched) ")
_MS_COLUMN = re.compile(r"^((?:\S+ +){8})\S+ *")


def drop_ms(line: str) -> str:
    """Remove the ms column from a table line; other lines are returned unchanged."""
    line = line.rstrip("\r\n")
    if _TABLE_LINE.match(line):
        return _MS_COLUMN.sub(r"\1", line, count=1).rstrip()
    return line


def compare_files(a: Path, b: Path) -> List[int]:
    """Line numbers (1-based) that differ once the ms column is removed."""
    with open(a, "r", encoding="utf-8") as f:
        la = [drop_ms(x) for x in f.read().splitlines()]
    with open(b, "r", encoding="utf-8") as f:
        lb = [drop_ms(x) for x in f.read().splitlines()]
    diff = [i + 1 for i, (x, y) in enumerate(zip(la, lb)) if x != y]
    if len(la) != len(lb):
        diff.append(min(len(la), len(lb)) + 1)
    return diff


def cmd_compare(args) -> int:
    diff = compare_files(Path(args.a), Path(args.b))
    if not diff:
        print("SAME")
        return 0
    print("DIFF")
    print("differing lines: " + " ".join(str(n) for n in diff[:20]))
    return 1


def cmd_run(args) -> int:
    scenario = runner.load_scenario(args.scenario)
    modes = runner.MODES if args.mode == "all" else (args.mode,)
    result = runner.run_scenario(scenario, modes=modes, redact=args.redact, pool=args.pool)
    if args.json:
        out = {"name": result["name"], "ok": result["ok"], "passed": result["passed"],
               "total": result["total"], "errors": result["errors"],
               "rows": report.json_rows(result)}
        print(json.dumps(out, indent=2, ensure_ascii=True))
    else:
        report.print_lines(report.scenario_lines(result))
    return 0 if result["ok"] else 1


def cmd_suite(args) -> int:
    folder = runner.resolve_path(args.folder)
    files = sorted(folder.glob("*.json"))
    if not files:
        print("no scenario files in %s" % folder)
        return 2
    lines: List[str] = []
    data = []
    failed = []
    for path in files:
        scenario = runner.load_scenario(path)
        result = runner.run_scenario(scenario)
        block = report.scenario_lines(result)
        report.print_lines(block)
        print(flush=True)
        lines.extend(block)
        lines.append("")
        data.append(dict(result, file=path.name, id=scenario.get("id")))
        if not result["ok"]:
            failed.append(result["name"])
    final = report.final_line(failed)
    lines.append(final)
    print(final, flush=True)
    if args.out:
        out = runner.resolve_path(args.out) if not Path(args.out).is_absolute() else Path(args.out)
        report.write_text(out / "suite.txt", lines)
        report.write_json(out / "suite.json", {"scenarios": data, "result": final})
    return 0 if not failed else 1


def _median(xs: List[float]) -> float:
    s = sorted(xs)
    mid = len(s) // 2
    return s[mid] if len(s) % 2 else (s[mid - 1] + s[mid]) / 2.0


def _stdev(xs: List[float]) -> float:
    if len(xs) < 2:
        return 0.0
    mean = sum(xs) / len(xs)
    return (sum((x - mean) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5


def cmd_bench(args) -> int:
    scenario = runner.load_scenario(args.scenario)
    modes = runner.MODES if args.mode == "all" else (args.mode,)
    options = dict(scenario.get("options", {}))
    lines = ["== bench %s, request step %d, n=%d ==" % (scenario["name"], args.step, args.n),
             "mode          n    median_ms  stdev_ms  min_ms    max_ms"]
    data = {"scenario": scenario["name"], "step": args.step, "n": args.n, "modes": {}}
    for mode in modes:
        samples: List[float] = []
        for _ in range(args.n):
            out = runner.run_mode(scenario, mode, options)
            row = next((r for r in out["rows"] if r["step"] == args.step), None)
            if row is None or row["ms"] is None:
                raise SystemExit("step %d not found in %s" % (args.step, scenario["name"]))
            samples.append(row["ms"])
        data["modes"][mode] = samples
        lines.append("%-13s %-4d %-10.2f %-9.2f %-9.2f %.2f" % (
            mode, len(samples), _median(samples), _stdev(samples), min(samples), max(samples)))
        print(lines[-1] if len(lines) > 3 else "\n".join(lines), flush=True)
    if args.out:
        out = runner.resolve_path(args.out)
        report.write_text(out, lines)
        report.write_json(out.with_suffix(".json"), data)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m hpsim.cli")
    sub = p.add_subparsers(dest="command")
    sub.required = True

    run = sub.add_parser("run", help="run one scenario file")
    run.add_argument("scenario")
    run.add_argument("--mode", default="all", choices=["all"] + list(runner.MODES))
    run.add_argument("--redact", choices=["on", "off", "nofreed"])
    run.add_argument("--pool", type=int)
    run.add_argument("--json", action="store_true")
    run.set_defaults(func=cmd_run)

    cmp_ = sub.add_parser("compare", help="compare two demo.txt files without the ms column")
    cmp_.add_argument("a")
    cmp_.add_argument("b")
    cmp_.set_defaults(func=cmd_compare)

    suite = sub.add_parser("suite", help="run every scenario file in a folder")
    suite.add_argument("folder")
    suite.add_argument("--out", help="folder for suite.txt and suite.json, e.g. results/before")
    suite.set_defaults(func=cmd_suite)

    bench = sub.add_parser("bench", help="response time of one request, n runs per mode")
    bench.add_argument("scenario")
    bench.add_argument("--n", type=int, default=30)
    bench.add_argument("--step", type=int, default=2, help="1-based request step to time")
    bench.add_argument("--mode", default="all", choices=["all"] + list(runner.MODES))
    bench.add_argument("--out", help="text file for the table; raw samples go next to it as .json")
    bench.set_defaults(func=cmd_bench)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
