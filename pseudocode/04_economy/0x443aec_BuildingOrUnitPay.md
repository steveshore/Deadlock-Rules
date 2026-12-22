# 0x443aec BuildingOrUnitPay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443aec |
| Name | BuildingOrUnitPay |
| Range | 0x443aec-0x443b45 89 sha256:79a5d5e0da46eecb8eaf941c6f0e8d5c8f1b2d2695645185c94f8773b8e1b610 |
| System | 4 |
| File | 04_economy/0x443aec_BuildingOrUnitPay.md |
| Status | written |
| Build order | 11 |
| Tracker | 1447 |
| Rules | F22.1 |
| Arguments | stdcall ret 0x10; player:ptr@[ebp+8] (player record); territory:ptr@[ebp+0xc] (territory record); cost:ptr@[ebp+0x10] (cost record: + 4 i32 credits, + 4 + 4 x resource materials, + 0x30 technology); paid:ptr@[ebp+0x14] (the building's or queued unit's paid record: + 0 credits, + 4 x resource materials) |
| Returns | u32@eax result bits: 0x1000 technology not known, 0x1 too few credits (from 0x4437dc; then nothing is paid), or'ed with the shortage bits of 0x443935 (0x10 when metal is short, R1); 0 when all is paid |
| Reads | player + 0xc (i32 treasury); cost + 4 (i32 credit cost) |
| Writes | player + 0xc (i32 treasury); paid + 0 (i32 credits paid) |
| Random | none |
| Calls | 0x4437dc BuildingOrUnitPaymentCheck; 0x430287 DebugLogMessageWrite; 0x443935 RequiredMaterialsCollectAndPay |
| Called by | 0x429329 BuildingStart; 0x429696 UnitQueueAddUnit |
| Data | none |
| Tests |  |

## What it does

Pays for a building or unit (spec F22.1): when the check 0x4437dc finds the technology known and enough credits (no bit of 0xf001 set), it takes the credit cost from the treasury and records it as paid, then gathers the materials with 0x443935 and adds that routine's bits to the result. If the treasury is short at that moment it only writes "Not enough money in PayForItem" to DEBUG.TXT (0x430287): nothing is taken and the materials are still gathered.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x443aec-0x443af1
ptr cost = argument 3                                            ; 0x443af2
ptr player = argument 1                                          ; 0x443af5
u32 result = BuildingOrUnitPaymentCheck 0x4437dc(player, argument 2, cost)     # bit 0x1000 technology missing, bit 0x1 too few credits ; 0x443af8-0x443b02
if (result & 0xf001) == 0                                        ; 0x443b04-0x443b0a
    if i32[player + 0xc] >= i32[cost + 4] (signed)     # treasury against the credit cost ; 0x443b0c-0x443b12
        i32[player + 0xc] = i32[player + 0xc] - i32[cost + 4]    ; 0x443b14-0x443b17
        i32[argument 4 + 0] = i32[cost + 4]     # credits paid   ; 0x443b1a-0x443b22
    else
        DebugLogMessageWrite 0x430287("Not enough money in PayForItem" 0x480007)     # DEBUG.TXT line only ; 0x443b24-0x443b29
    end
    result = result | call 0x443935(argument 2, cost, argument 4)     # Collect Req. Res: gather the materials ; 0x443b2e-0x443b3a
end
return result                                                    ; 0x443b3c
frame pop edi, esi, ebx; pop ebp; ret 0x10                       ; 0x443b3e-0x443b42
```
