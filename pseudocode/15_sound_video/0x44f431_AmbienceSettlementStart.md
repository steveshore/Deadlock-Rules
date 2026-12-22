# 0x44f431 AmbienceSettlementStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f431 |
| Name | AmbienceSettlementStart |
| Range | 0x44f431-0x44f44a 25 sha256:feef5ad658bdc6f8fdd1400b99630067086d21fb105922142fe7fc04590ef5a3 |
| System | 15 |
| File | 15_sound_video/0x44f431_AmbienceSettlementStart.md |
| Status | written |
| Build order | 5 |
| Tracker | 1750 |
| Rules | UI U11.3 + F23.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record of the settlement shown: 0x4f241e + 0x6ce x territory number, or the shown territory 0x577f7c) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x44f3c6 AmbienceSlotsStop; 0x44efd4 AmbienceListChoose; 0x44f098 AmbienceSlotsRun |
| Called by | 0x441fd2 TerritoriesRefreshAtEndOfTurn; 0x44b0d5 SettlementViewSetUpAtWorldCell |
| Data | none |
| Tests |  |

## What it does

Starts the settlement ambience for a territory: ends the ambience slots still playing (0x44f3c6), chooses the ambience list for the territory's buildings (AmbienceListChoose 0x44efd4) and runs the slots once (AmbienceSlotsRun 0x44f098), so each slot draws its first entry at once.

## How it is used

Called when the settlement view is shown on a territory other than the one shown before (0x44b338, in 0x44b0d5) and by the territory refresh of turn step 7 when the settlement view is still open on the shown territory 0x577f7c (0x44213c, F23.4). Its draws are those of AmbienceSlotsRun 0x44f098 (first generator; 0x44f3c6 and AmbienceListChoose 0x44efd4 draw nothing).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44f431-0x44f432
AmbienceSlotsStop 0x44f3c6()     # ends each ambience slot's sample still playing and sets every slot to state 0 ; 0x44f434
AmbienceListChoose 0x44efd4(argument 1)     # territory record of the settlement shown: 3 slots, the list for its buildings ; 0x44f439-0x44f43c
AmbienceSlotsRun 0x44f098()     # the first pass at once: each slot draws its first entry ; 0x44f441
frame pop ebp; ret 4                                             ; 0x44f446-0x44f447
```
