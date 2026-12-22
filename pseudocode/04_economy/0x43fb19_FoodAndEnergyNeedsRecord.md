# 0x43fb19 FoodAndEnergyNeedsRecord
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fb19 |
| Name | FoodAndEnergyNeedsRecord |
| Range | 0x43fb19-0x43fb62 73 sha256:29b546730b6abad426d7954ea55736a6b14f4617a05e4bd0bdb2eb366307d1be |
| System | 4 |
| File | 04_economy/0x43fb19_FoodAndEnergyNeedsRecord.md |
| Status | written |
| Build order | 1 |
| Tracker | 1356;226 |
| Rules | Formulas 5; F23.5 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x47fb68:i16 territory count |
| Writes | territory + 0x674 (i32 food need), + 0x678 (i32 energy need), for territory records 0 to the count |
| Random | none |
| Calls | 0x43fb03 FoodNeedOfTerritory; 0x43fa9a EnergyNeedOfTerritory |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | none |
| Tests |  |

## What it does

Records each territory's food need and energy need, economy call 6 "L-5" (spec F23.5, Formulas 5). For every territory record from record 0 (the first in the array, not a map territory) through the territory count, in order, it stores the food need from 0x43fb03 (population / 100) at + 0x674 and the energy need from 0x43fa9a (the energy upkeep of the finished, switched-on buildings) at + 0x678. Each result is kept to its low 16 bits and sign-extended to 32 bits before it is stored. Every record is done, owned or not.

## How it is used

Its only caller is the economy step 0x4404a9, at 0x440569 (call 6 of the economy pass, F23.5). The automatic shipping L-6 (0x44427c, called at 0x440577) and Collect Material 0x4440a0 then read the two needs as the territory's wanted levels of food and energy (+ 0x670 + 4 x resource, resources 1 and 2; 0x44429f, 0x444100). Economy call 9, 0x43fc2b, does not read + 0x678: it works the energy need out again (0x43fc3e).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x43fb19-0x43fb1c
ptr territory = 0x4f241e     # territory record 0                ; 0x43fb1d
go to test                                                       ; 0x43fb22
loop: i32 food = call 0x43fb03(territory)     # population / 100 ; 0x43fb24-0x43fb25
i32[territory + 0x674] = sx16(trunc16(food))     # food need     ; 0x43fb2a-0x43fb2d
i32 energy = call 0x43fa9a(territory)     # EnergyNeedOfTerritory ; 0x43fb33-0x43fb34
i32[territory + 0x678] = sx16(trunc16(energy))     # energy need ; 0x43fb39-0x43fb3c
territory = territory + 0x6ce                                    ; 0x43fb42
test: if territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to loop     # through the last territory ; 0x43fb48-0x43fb5d
frame pop ebx; pop ebp; ret                                      ; 0x43fb5f-0x43fb61
```
