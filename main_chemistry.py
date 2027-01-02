"""Run the native Python OneLife v6 chemistry ecosystem."""
import argparse
import csv
from dataclasses import asdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import time

from genesis.ecosystem import EVENTS
from genesis.chemistry import Config, Chemistry as Ecosystem


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name, default in (("width",32),("height",32),("depth",32),("founders",1),
                          ("seed",1),("energy-input",32768),("food-cap",40),
                          ("initial-food",0),("max-words",256),("years",10000),("event-year",10000),
                          ("sample-every",100),("diffusion",512),("day-length",120),("season-length",1200),("temperature",24),("climate-amplitude",8)):
        p.add_argument("--"+name,type=int,default=default)
    p.add_argument("--mutation",type=float,default=.005)
    p.add_argument("--rate",type=float,default=1000,
                   help="target ticks per real second")
    p.add_argument("--event",choices=EVENTS,default="none")
    p.add_argument("--no-gravity",action="store_true")
    p.add_argument("--chemistry-only",action="store_true",help="no founder cells; chemistry continues")
    p.add_argument("--no-mating",action="store_true")
    p.add_argument("--no-pace",action="store_true")
    p.add_argument("--continue-empty",action="store_true",help="continue after total extinction")
    p.add_argument("--view",action="store_true",help="optional live Matplotlib 3D viewer")
    p.add_argument("--output-dir",type=Path,default=Path("results"))
    a = p.parse_args()
    if not 1 <= a.years <= 1000000 or a.sample_every < 1 or not math.isfinite(a.rate) or a.rate <= 0:
        p.error("years must be 1..1000000; rate and sample interval must be positive")
    if a.event != "none" and not 1 <= a.event_year <= a.years:
        p.error("event year must be inside the run")
    try:
        config = Config(width=a.width,height=a.height,depth=a.depth,founders=0 if a.chemistry_only else a.founders,
                        seed=a.seed,energy_input=a.energy_input,food_cap=a.food_cap,
                        initial_food=a.initial_food,mutation=a.mutation,mating=not a.no_mating,max_words=a.max_words,diffusion=a.diffusion,day_length=a.day_length,season_length=a.season_length,temperature=a.temperature,climate_amplitude=a.climate_amplitude,gravity=not a.no_gravity)
    except ValueError as exc:
        p.error(str(exc))
    u = Ecosystem(config)
    rows = [u.snapshot()]
    viewer = None
    if a.view:
        try:
            from genesis.chemistry_view import Viewer
            viewer = Viewer(u)
        except ImportError:
            p.error("install matplotlib in your Python environment to use --view")
    start = time.perf_counter()
    interrupted = False
    try:
        while u.year < a.years and not u.stopped and (u.cells or a.continue_empty or config.founders==0):
            u.step()
            if u.year == a.event_year and a.event != "none":
                u.event(a.event)
                rows.append(u.snapshot())
                print(f"EVENT {a.event} at tick {u.year}", flush=True)
            if u.year % a.sample_every == 0 or u.year == a.years or u.stopped:
                s = u.snapshot()
                if rows[-1]["year"] != u.year:
                    rows.append(s)
                print(f"tick {u.year}: cells={s['population']} births={s['births']} "
                      f"mating={s['sexual_births']} deaths={s['deaths']} "
                      f"genomes={s['distinct_genomes']} generation={s['max_generation']} "
                      f"predation={s['predation_deaths']} groups={s['groups']} "
                      f"largest={s['largest_group']} peak_group={s['peak_group']} "
                      f"solar={s['solar_harvest']} shared={s['energy_shared']} matter_error={s['matter_balance_error']} reactions={s['photo_reactions']+s['respiration_reactions']}",flush=True)
            if viewer:
                viewer.update(u)
            if not a.no_pace:
                remaining = start + u.year/a.rate - time.perf_counter()
                if remaining > 0:
                    time.sleep(remaining)
    except KeyboardInterrupt:
        interrupted = True
    if not u.cells and config.founders:
        print(f'Extinction at tick {u.extinction_year}; no spontaneous restart.',flush=True)
    elapsed = time.perf_counter()-start
    final = u.snapshot()
    if rows[-1]["year"] != u.year:
        rows.append(final)
    a.output_dir.mkdir(parents=True,exist_ok=True)
    stem = a.output_dir / ("chemistry_seed"+str(a.seed)+"_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    with stem.with_suffix(".csv").open("w",newline="",encoding="utf-8") as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    summary = {"model_version":"6-chemistry","prng":"xorshift32-v1",
               "configuration":asdict(config),"requested_years":a.years,
               "completed_years":u.year,"target_ticks_per_second":a.rate,
               "elapsed_real_seconds":elapsed,"interrupted":interrupted,
               "scheduled_event":{"kind":a.event,"year":a.event_year},
               "events":u.events,"extinction_tick":u.extinction_year,"final":final,"population":u.population(),"environment":u.environment(),
               "note":"One simulated year is one tick, not an Earth year."}
    with stem.with_suffix(".json").open("w",encoding="utf-8") as f:
        json.dump(summary,f,indent=2)
    print(f"Completed {u.year} ticks in {elapsed:.3f} real seconds; saved {stem}.csv and .json")
    if viewer:
        viewer.finish(u)


if __name__ == "__main__":
    main()
