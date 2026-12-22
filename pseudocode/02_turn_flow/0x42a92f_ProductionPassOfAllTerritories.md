# 0x42a92f ProductionPassOfAllTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42a92f |
| Name | ProductionPassOfAllTerritories |
| Range | 0x42a92f-0x42a96e 63 sha256:1f94fa95eeeaa3a5d22e25ea32b6f9a05d7b0be5c5a3b130692eb69988afff83 |
| System | 2 |
| File | 02_turn_flow/0x42a92f_ProductionPassOfAllTerritories.md |
| Status | written |
| Build order | 15 |
| Tracker | 947;225;230 |
| Rules | Formulas 23 step 3; F23.5 |
| Arguments | stdcall ret 8; pass:u32@[ebp+8] (1 = L-4, 2 = L-9; passed on as the third argument of 0x42a312); apply:u32@[ebp+0xc] (passed on as the second argument of 0x42a312; both calls pass 1) |
| Returns | none (eax is left from the last call) |
| Reads | 0x47fb68:i16 territory count; 0x4f2aec:territory record 1, the loop start (the address is used as a number); territory+0x20:i8 owner (-1 none) |
| Writes | none |
| Random | none |
| Calls | 0x42a312 TerritoryProductionBarsApply |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | none |
| Tests |  |

## What it does

Runs one production pass (0x42a312 with the pass number and the apply flag) for every owned territory, from territory 1 up to the territory count; a territory whose owner is -1 is skipped.

## How it is used

The economy step 0x4404a9 calls it twice: pass 1 as L-4 and pass 2 as L-9, with the apply flag 1 both times. The routine draws no random number itself; any draws (the art rolls) are made inside 0x42a312, territory by territory from 1 up, and this note covers that order only.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x42a92f-0x42a934
u32 pass = argument 1     # 1 = L-4 (resources, trade, research, construction), 2 = L-9 (steel and triidium bars) ; 0x42a935
i32 number = 1                                                     ; 0x42a938
ptr territory = 0x4f2aec     # territory record 1                  ; 0x42a93d
while number <= sx16(i16[0x47fb68]) (signed)     # territory count; territories 1 to the count; tested before the first pass (jmp 0x42a942) ; 0x42a942, 0x42a95c-0x42a965
    if sx8(i8[territory + 0x20]) + 1 != 0     # owner is not -1 (none) ; 0x42a944-0x42a949
        TerritoryProductionBarsApply 0x42a312(territory, argument 2, pass)     # production bars of the territory: apply flag (both callers pass 1), pass ; 0x42a94b-0x42a950
    end
    number = number + 1                                            ; 0x42a955
    territory = territory + 0x6ce                                  ; 0x42a956
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                    ; 0x42a967-0x42a96b
```
