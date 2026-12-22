# 0x441f8e TerritoryOwnerChange
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441f8e |
| Name | TerritoryOwnerChange |
| Range | 0x441f8e-0x441fd2 68 sha256:a0ea0ec1522f8a14d8442fa11f27bd166c82c04d67810199f6c7c0990c98df1f |
| System | 2 |
| File | 02_turn_flow/0x441f8e_TerritoryOwnerChange.md |
| Status | written |
| Build order | 0 |
| Tracker | 1403 |
| Rules | F23.4 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); owner:i32@[ebp+0xc] (player number, -1 for none) |
| Returns | none |
| Reads | 0x4ed50c+0x2:i8 race, player records of 0x25e bytes; 0x4b8726:u16 race-table row 21 (riot threshold), one per race |
| Writes | territory + 0x29 (u8 starvation) = 0, + 0x30 (u16 population) = 0, + 0x26 (u8 tax adjustment) = 0, + 0x20 (u8 owner), + 0x27 (u8 morale) = 80 or 100 when the owner is not -1 |
| Random | none |
| Calls | none |
| Called by | 0x4232da TerritoryCleanUpAfterBattle; 0x441fd2 TerritoriesRefreshAtEndOfTurn; 0x451365 MissionPassResultsApply |
| Data | races.csv |
| Tests | T3-0x441f8e-01 |

## What it does

Gives a territory a new owner (spec F23.4 .200254, F27.6 .435527). It sets the territory's starvation byte (+ 0x29), population (16-bit, + 0x30) and tax adjustment (+ 0x26) to 0 and stores the new owner (+ 0x20, a byte). When the new owner is not -1 it also sets the morale byte (+ 0x27) to 80, or to 100 when the owner's race has a nonzero value in race-table row 21 (16-bit, 0x4b8726 + 2 x race; the riot threshold row, 0 only for the Cyth). The race is the signed byte player record + 2 (player records of 0x25e bytes from 0x4ed50c). With owner -1 the morale is left as it was.

## How it is used

Called by TerritoryCleanUpAfterBattle 0x4232da when an invader takes the territory, by TerritoriesRefreshAtEndOfTurn 0x441fd2 with owner -1 for a territory with no colonists and no defenders, and by 0x451365 (the Settle order, F27.6).

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x441f8e-0x441f8f
i32 owner = argument 2                                          ; 0x441f91
ptr territory = argument 1                                      ; 0x441f94
u8[territory + 0x29] starvation = 0                             ; 0x441f97
u16[territory + 0x30] population = 0                            ; 0x441f9b
u8[territory + 0x26] tax_adjustment = 0                         ; 0x441fa1
u8[territory + 0x20] owner = low byte of owner                  ; 0x441fa5
if owner == -1, go to done                                      ; 0x441fa8-0x441fab
u8 morale = 80                                                  ; 0x441fad
i32 race = sx8(i8[0x4ed50c + owner * 0x25e + 2])                ; 0x441faf-0x441fb5
if u16[0x4b8726 + race * 2] riot_threshold != 0, morale = morale + 20 ; 0x441fbd-0x441fc8
u8[territory + 0x27] morale = morale                            ; 0x441fcb
done: pop ebp; ret 8                                            ; 0x441fce-0x441fcf
```
