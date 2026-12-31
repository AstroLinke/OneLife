# OneLife စမ်းသပ်မှုများ — Reproduce the experiments

**NerdHook (Mizui) · 2026-12-31**

![Seeded vs random starting conditions](assets/modes.svg)

စမ်းသပ်မှု A မှာ လူရေးထားတဲ့ copier တစ်ခုကနေ စတယ်။ စမ်းသပ်မှု B မှာ ကြိုရေးထားတဲ့ copier မထည့်ဘဲ random tape words တွေနဲ့ စတယ်။ Active site ဖြစ်တာနဲ့ မျိုးပွားနိုင်တဲ့ program ဖြစ်တာ မတူပါ။

## Run locally

Python 3.10+ နဲ့ standard library လုံလောက်တယ်။ Repository ကို clone လုပ်ပြီး root မှာ run ပါ။

```sh
git clone https://github.com/AstroLinke/OneLife.git
cd OneLife
python3 -m unittest discover -s tests -v
python3 main.py --help
```

## Control — no mutation

```sh
python3 main.py --mode seeded --years 10000 --mutation 0 --seed 42 --no-pace
```

Hypothesis: အရှေ့ဘက်ကို tape ကူးနိုင်တဲ့ designed program က mutation မရှိဘဲ row တစ်ခုအတွင်း ပွားနိုင်မယ်။ Grid နယ်နိမိတ်နဲ့ စွမ်းအင်ကြောင့် ကန့်သတ်ခံရမယ်။

## Seeded — mutation

```sh
python3 main.py --mode seeded --years 10000 --mutation 0.01 --seed 42 --no-pace
```

Control နဲ့ mutation probability တစ်ခုပဲ ပြောင်းထားတယ်။ Tape diversity၊ full-write activation နဲ့ identical copies တွေကို နှိုင်းယှဉ်ပါ။ အခြား random seed တွေနဲ့လည်း ပြန်စမ်းပါ။

## Random start — search for replicators

```sh
python3 main.py --mode random --years 100000 --random-fill 0.5 --mutation 0.01 --seed 42 --no-pace
python3 main.py --mode random --years 100000 --random-fill 0.5 --mutation 0 --seed 42 --no-pace
```

Random start မှာ copying ဖြစ်နိုင်တဲ့ instruction sequence ရှိလာမလားဆိုတာ စစ်မယ်။ မတွေ့ရင်လည်း ရလဒ်တစ်ခုပါပဲ။ အစကတည်းက active site ရှိနိုင်တာကြောင့် active count တိုးရုံနဲ့ spontaneous replication လို့ မဆိုနိုင်ပါ။

## Read results

```sh
ls -lh results/
python3 -m json.tool "$(ls -t results/*.json | head -1)"
```

CSV မှာ sampled tick measurements၊ JSON မှာ configuration နဲ့ final snapshot ပါတယ်။ active_sites က လုပ်ဆောင်နိုင်တဲ့ site အရေအတွက်၊ distinct_active_tapes က active tape ကွဲပြားမှု၊ full_write_activations က source တစ်ခုက inactive receiver ရဲ့ words အားလုံး ရေးပြီး activate ဖြစ်တဲ့ candidate count၊ identical_full_copies က အဲဒီအချိန် source tape နဲ့ တူတဲ့ count ပါ။

One simulated year = one tick. Earth year မဟုတ်ပါ။ Default target 1000 ticks/second ဖြစ်ပြီး hardware ပေါ် မူတည်တယ်။ Ctrl+C နဲ့ ရပ်ပြီး partial results သိမ်းနိုင်တယ်။

## Evidence and limitations

အစောပိုင်း local report မှာ paced 1000-tick check နဲ့ six tests pass ဖြစ်တယ်လို့ ဖော်ပြထားတယ်။ သီးခြား independent rerun data မပါသေးပါ။ ဒီစာမျက်နှာမှာ numerical result အသစ် မဖန်တီးထားပါ။ Run တစ်ခုစီအတွက် seed၊ configuration၊ commit၊ actual CSV/JSON ကို ထိန်းသိမ်းပါ။

Lineage tracking မရှိသေးလို့ မျိုးဆက်တွေ ဆက်ပွားနိုင်ခြင်းနဲ့ adaptive evolution ကို သက်သေမပြနိုင်သေးပါ။ Random initialization မှာပင် virtual CPU နဲ့ activation rule ရှိပြီးသားပါ။

Read [Research plan](research.md) and [Avida-ED](https://avida-ed.github.io/) for experiment design.
