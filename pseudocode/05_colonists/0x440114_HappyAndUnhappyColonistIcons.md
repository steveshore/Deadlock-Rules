# 0x440114 HappyAndUnhappyColonistIcons
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440114 |
| Name | HappyAndUnhappyColonistIcons |
| Range | 0x440114-0x4401ae 154 sha256:669c6bd2823c25e2806762e1a801aa0a597b559508c50bbdb32eaafa7bcf7fb1 |
| System | 5 |
| File | 05_colonists/0x440114_HappyAndUnhappyColonistIcons.md |
| Status | written |
| Build order | 0 |
| Tracker | 1366 |
| Rules | Formulas 28; F28.3; P11 + P2 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record); happy_out:ptr@[ebp+0xc] (32-bit number that receives the happy icons); unhappy_out:ptr@[ebp+0x10] (32-bit number that receives the unhappy icons) |
| Returns | none (the two counts go through happy_out and unhappy_out) |
| Reads | territory + 0x27:i8 morale %; territory + 0x30:i16 population (colonists) |
| Writes | happy_out:i32 happy icons (at least 1 when the territory has colonists); unhappy_out:i32 unhappy icons, 0 or more |
| Random | none |
| Calls | none |
| Called by | 0x412f75 ComputerPlayerBuildingSiteScore; 0x413bae ComputerPlayerExtraDefensesPlace; 0x420567 ComputerPlayerSeenColonistStrengthsCount; 0x42455c PlayerHappyAndUnhappyColonistIconsTotal; 0x428168 AllWorkersHomeApply; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x42836a TerritoryWorkersRestaffAfterComputerMove; 0x4401ae RiotsAndDefectionsInTerritory; 0x441fd2 TerritoriesRefreshAtEndOfTurn; 0x44ac60 SettlementViewSpritesCreate; 0x4586fe StatisticsDialogListRowDraw |
| Data | none |
| Tests | T3-0x440114-01 |

## What it does

Splits a territory's colonists into happy and unhappy icons of 100 (spec P2, P11): the morale rounded up to the next 10 (q), plus a quarter of 100 - q (rounded toward zero), is the happy share in %; happy = population x share / 10000 (signed, rounds toward zero), at least 1 when there are colonists, and unhappy = population / 100 - happy, at least 0. The product is cut to its lower 32 bits before the division (the cdq drops the upper half); with a 16-bit population this never matters.

## How it is used

The same split serves the defection group size and the riot deaths (0x4401ae, F28.3, F28.2), the number of colonists put to work (only happy ones work, P2; for example command 27, 0x428168), the settlement view 0x44ac60, the toolbar counts 0x42455c and the Statistics list 0x4586fe (P11).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi ; 0x440114-0x44011b
ptr happy_out = argument 2     # where the happy icon count goes ; 0x44011c
ptr territory = argument 1                                   ; 0x44011f
i32 morale = sx8(i8[territory + 0x27])     # morale %        ; 0x440122
# morale rounded up to the next 10: (morale + 9) / 10 x 10, signed, quotient kept, rounds toward zero
i32 rounded = (morale + 9) / 10     # cdq; idiv             ; 0x440126-0x44012f
rounded = rounded + rounded                                  ; 0x440131
rounded = rounded + rounded * 4     # now x 10               ; 0x440133
i32 rest = 100 - rounded                                     ; 0x440136-0x44013b
if rest < 0 (signed)     # the sar below then rounds toward zero, as a signed divide by 4 ; 0x44013d-0x44013f
    rest = rest + 3                                          ; 0x440141
end
i32 happy_percent = (rest >> 2 (signed, rounds toward minus infinity)) + rounded     # rounded + a quarter of what is left to 100 ; 0x440144-0x440147
i32 population = sx16(i16[territory + 0x30])     # colonists ; 0x440149
i32 product = lower32(population * happy_percent)     # imul; the upper 32 bits are dropped by the cdq below ; 0x44014d
i32 happy = product / 10000     # cdq of the lower 32 bits; idiv, signed, quotient kept, rounds toward zero ; 0x44014f-0x440155
i32[happy_out] = happy                                       ; 0x440157
if u16[territory + 0x30] != 0     # any colonists: at least 1 happy icon ; 0x440159-0x44015e
    i32 one = 1     # local_0x4                              ; 0x440160
    if one > i32[happy_out] (signed)                         ; 0x440167-0x44016c
        ptr pick = address of one                            ; 0x44016e
    else                                                     ; 0x440171
        pick = happy_out                                     ; 0x440173
    end
    i32[happy_out] = i32[pick]     # happy = max(happy, 1)   ; 0x440175-0x440177
end
i32 icons = sx16(i16[territory + 0x30]) / 100     # cdq; idiv, signed, quotient kept, rounds toward zero ; 0x440179-0x440183
i32 unhappy = icons - i32[happy_out]     # local_0x8         ; 0x440185-0x440187
i32 zero = 0     # local_0xc                                 ; 0x44018a-0x44018c
if zero > unhappy (signed)                                   ; 0x44018f-0x440195
    ptr choice = address of zero                             ; 0x440197
else                                                         ; 0x44019a
    choice = address of unhappy                              ; 0x44019c
end
i32 unhappy_count = i32[choice]     # max(0, icons - happy)  ; 0x44019f
ptr unhappy_out = argument 3                                 ; 0x4401a1
i32[unhappy_out] = unhappy_count                             ; 0x4401a4
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc       ; 0x4401a6-0x4401ab
```
