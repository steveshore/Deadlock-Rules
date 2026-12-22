# 0x443896 MetalValueOfTerritoryStock
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443896 |
| Name | MetalValueOfTerritoryStock |
| Range | 0x443896-0x4438bd 39 sha256:6114c27d0c7ef4f433326bd4a6bbcc423c350b19f9f538d3ca7ffccdab490608 |
| System | 2 |
| File | 02_turn_flow/0x443896_MetalValueOfTerritoryStock.md |
| Status | written |
| Build order | 0 |
| Tracker | 1444 |
| Rules | F23.5; R1 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record; stock of resource k at + 0x3a + 4 x k) |
| Returns | i32@eax the metal value of the territory's stock: iron x 1 + steel x 5 + endurium x 5 + triidium x 10 (32-bit, wraps) |
| Reads | territory+0x4a:i32 iron stock (resource 4); territory+0x4e:i32 steel stock (resource 5); territory+0x52:i32 endurium stock (resource 6); territory+0x56:i32 triidium stock (resource 7) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x443935 RequiredMaterialsCollectAndPay |
| Data | none |
| Tests |  |

## What it does

Gives the metal value of a territory's stock (R1): +0x4a x 1 + +0x4e x 5 + +0x52 x 5 + +0x56 x 10, the values written in the code as constants (not read from the table 0x47ff88, formula_tables.json metal_value, which holds the same values).

## How it is used

The metal branch of a payment (0x443935) calls it twice: when the owed value is more than this, metal is shipped in first (0x4438bd), then it is read again before paying.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x443896-0x443897
ptr territory = argument 1     # stock of resource k at + 0x3a + 4 x k ; 0x443899
i32 value = i32[territory + 0x56] * 10     # triidium (resource 7) x 10, as (x + x) x 5 ; 0x44389c-0x4438a1
value = value + i32[territory + 0x4e] * 5     # steel (resource 5) x 5 ; 0x4438a4-0x4438aa
value = value + i32[territory + 0x52] * 5     # endurium (resource 6) x 5 ; 0x4438ac-0x4438b2
value = value + i32[territory + 0x4a]     # iron (resource 4) x 1 ; 0x4438b4
return value     # 32-bit, wraps                                 ; 0x4438b7
frame pop ebp; ret 4                                             ; 0x4438b9-0x4438ba
```
