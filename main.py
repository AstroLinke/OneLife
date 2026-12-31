"""Run a small Genesis experiment. One tick is called one simulated year."""

import argparse
import csv
from dataclasses import asdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import time

from genesis.universe import Config, Universe


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("seeded", "random"), default="seeded")
    parser.add_argument("--years", type=int, help="simulated years; prompts if omitted")
    parser.add_argument("--max-years", type=int, default=1_000_000)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--width", type=int, default=8)
    parser.add_argument("--height", type=int, default=6)
    parser.add_argument("--tape-length", type=int, default=16)
    parser.add_argument("--energy-cap", type=int, default=32)
    parser.add_argument("--energy-input", type=int, default=24,
                        help="one-unit energy packets injected per tick")
    parser.add_argument("--mutation", type=float, default=0.001)
    parser.add_argument("--random-fill", type=float, default=0.08,
                        help="chance each random-start tape word is nonzero")
    parser.add_argument("--rate", type=float, default=1000.0,
                        help="target simulated years per real second")
    parser.add_argument("--sample-every", type=int, default=1000)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    parser.add_argument("--no-pace", action="store_true",
                        help="run as fast as the computer allows")
    return parser.parse_args()


def requested_years(args: argparse.Namespace) -> int:
    years = args.years
    if years is None:
        years = int(input("How many simulated years should this run? "))
    if not 1 <= args.max_years <= 1_000_000:
        raise ValueError("--max-years must be between 1 and 1000000")
    if not 1 <= years <= args.max_years:
        raise ValueError(f"years must be between 1 and {args.max_years}")
    return years


def run() -> None:
    args = arguments()
    years = requested_years(args)
    if not math.isfinite(args.rate) or args.rate <= 0 or args.sample_every <= 0:
        raise ValueError("rate and sample interval must be positive")
    config = Config(
        mode=args.mode, width=args.width, height=args.height,
        tape_length=args.tape_length, energy_cap=args.energy_cap,
        energy_input=args.energy_input, mutation=args.mutation,
        seed=args.seed, random_fill=args.random_fill,
    )
    universe = Universe(config)
    rows = [universe.snapshot()]
    print(f"Mode: {args.mode}; seed: {args.seed}; initial active sites: "
          f"{universe.initial_active}")
    print("Initial grid (# active, . inactive):")
    print(universe.display())

    start = time.perf_counter()
    interrupted = False
    try:
        for year in range(1, years + 1):
            universe.step()
            if year % args.sample_every == 0 or year == years:
                row = universe.snapshot()
                rows.append(row)
                print(f"year {year}: active={row['active_sites']}, "
                      f"full-write activations={row['full_write_activations']}, "
                      f"mutations={row['mutations']}")
            if not args.no_pace:
                remaining = start + year / args.rate - time.perf_counter()
                if remaining > 0:
                    time.sleep(remaining)
    except KeyboardInterrupt:
        interrupted = True
        if rows[-1]["year"] != universe.tick:
            rows.append(universe.snapshot())
        print("\nStopped by researcher.")
    elapsed = time.perf_counter() - start

    args.output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    stem = f"{args.mode}_seed{args.seed}_{timestamp}"
    csv_path = args.output_dir / f"{stem}.csv"
    json_path = args.output_dir / f"{stem}.json"
    with csv_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    summary = {
        "model_version": "1",
        "experiment": args.mode,
        "configuration": asdict(config),
        "requested_years": years,
        "completed_years": universe.tick,
        "target_years_per_real_second": args.rate,
        "pacing_enabled": not args.no_pace,
        "elapsed_real_seconds": elapsed,
        "interrupted": interrupted,
        "initial_active_sites": universe.initial_active,
        "final": universe.snapshot(),
        "note": "A simulated year is one tick, not an Earth year. "
                "Full-write activation is a candidate copy, not proof of evolution.",
    }
    with json_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)
        file.write("\n")
    print("Final grid:")
    print(universe.display())
    print(f"Saved {csv_path} and {json_path}")
    print(f"Completed {universe.tick} simulated years in {elapsed:.3f} real seconds.")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, EOFError) as error:
        raise SystemExit(f"Input error: {error}") from error
