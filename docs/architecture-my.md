# OneLife ဘယ်လို အလုပ်လုပ်သလဲ — Architecture

**NerdHook (Mizui) · 2026-12-31**

![Site anatomy](assets/site.svg)

Default 8 × 6 grid မှာ 48 sites ရှိတယ်။ Flat list ထဲမှာ coordinate (x,y) ကို y * width + x နဲ့ index ရှာတယ်။ Site တစ်ခုမှာ virtual 16-word tape၊ energy၊ PC (program counter)၊ pointer၊ accumulator၊ selected neighbor ရှိတယ်။ Word တစ်ခုက 0–255 integer ဖြစ်ပြီး virtual byte တစ်ခုကို ကိုယ်စားပြုတယ်။ Python object ရဲ့ တကယ်သုံးတဲ့ RAM က 16 bytes ထက် ပိုပါတယ်။

## Virtual processor

Instruction byte ကို အပေါ် 4 bits (opcode) နဲ့ အောက် 4 bits (operand) ခွဲပြီး ဖတ်တယ်။ ဥပမာ hexadecimal 0x42 မှာ opcode 4 (SELECT) နဲ့ operand 2 (east) ပါတယ်။ PC က နောက်လုပ်မယ့် instruction ကို ညွှန်းပြီး pointer က ဖတ်မယ့် သို့မဟုတ် ရေးမယ့် tape index ကို ညွှန်းတယ်။

- NOP — ဘာမှ မလုပ်ဘဲ instruction တစ်ကြိမ် ကျော်တယ်။
- MOVE — memory pointer ကို ရွှေ့တယ်။
- READ — ရွေးထားတဲ့ site ရဲ့ word ကို accumulator ထဲ ဖတ်တယ်။
- WRITE — accumulator ထဲက value ကို ရွေးထားတဲ့ site ရဲ့ tape မှာ ရေးတယ်။
- SELECT — မိမိ site သို့မဟုတ် အနီးက site ကို ရွေးတယ်။
- JZ — pointer သုညဖြစ်ရင် relative jump လုပ်တယ်။
- JMP — relative jump လုပ်တယ်။
- TRANSFER — အနီးက site ဆီက energy အများဆုံး 2 units ရယူတယ်။

## Copying without a REPRODUCE instruction

![Copy process](assets/copy.svg)

လူရေးထားတဲ့ seed က မိမိ tape ကို အဆုံးကနေ စဖတ်ပြီး အရှေ့ဘက် site ဆီ word တစ်ခုချင်း ရေးတယ်။ SELECT နဲ့ source/target ပြောင်းတယ်။ JZ နဲ့ JMP က loop ကို ထိန်းတယ်။ ပထမ word ကို နောက်ဆုံးမှ ရေးတာကြောင့် receiver ဟာ ပြည့်စုံတဲ့ copy ဖြစ်ပြီးမှ active ဖြစ်နိုင်တယ်။ Mutation သို့မဟုတ် အခြား writes တွေကြောင့် အတိအကျတူမယ်လို့ အာမမခံနိုင်ပါ။

## Energy and mutation

![Mutation](assets/mutation.svg)

Tick တစ်ခုမှာ default energy packets 24 ခု ထည့်တယ်။ Site တစ်ခုရဲ့ capacity က 32 units ပါ။ Active site တစ်ခုစီကို random order နဲ့ အများဆုံး instruction တစ်ကြိမ် ပေးတယ်။ Instruction တစ်ကြိမ်က energy 1 unit ကုန်တယ်။ Energy သုညဆိုရင် မလုပ်ဆောင်နိုင်ပေမဲ့ သေသွားတယ်လို့ မဆိုလိုဘူး။

Successful WRITE မှာ default 0.001 (0.1%) probability နဲ့ value ကို မူလနဲ့ မတူတဲ့ byte တစ်ခုနဲ့ ပြောင်းနိုင်တယ်။ Mutation အားလုံး အသုံးဝင်တာ မဟုတ်ပါ။

## What is built in?

Nonzero word zero ဆိုရင် site active ဖြစ်မယ်ဆိုတဲ့ rule၊ virtual processor၊ စွမ်းအင်စနစ်၊ mutation တို့ကို researcher က သတ်မှတ်ထားတယ်။ အသစ်ပေါ်လာနိုင်တဲ့အရာက instruction pattern နဲ့ အဲဒီ pattern ရဲ့ behavior ပါ။ Biological cell၊ DNA chemistry၊ ဉာဏ်ရည် စတာတွေကို ဒီ model က မတည်ဆောက်ရသေးပါ။

Code ကို ဖတ်ရန်: [universe.py](../genesis/universe.py) · [processor.py](../genesis/processor.py) · [Physics specification](physics.md).

Background: [Avida research on digital self-replicators](https://pmc.ncbi.nlm.nih.gov/articles/PMC5686406/).
