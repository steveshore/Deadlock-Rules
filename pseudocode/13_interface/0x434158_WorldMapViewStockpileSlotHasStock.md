# 0x434158 WorldMapViewStockpileSlotHasStock
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434158 |
| Name | WorldMapViewStockpileSlotHasStock |
| Range | 0x434158-0x43417e 38 sha256:4f0427cb8c4cc8faeabe74b73f30228213b3d6e6850468d324be2d745cd9f58c |
| System | 13 |
| File | 13_interface/0x434158_WorldMapViewStockpileSlotHasStock.md |
| Status | written |
| Build order | 0 |
| Tracker | 1107 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); slot:i32@[ebp+0xc] (stockpile slot, 0 to 9) |
| Returns | i32@eax 1 when the territory holds any of the slot's resource; 0 when it holds none |
| Reads | 0x477f7c:i32 stockpile slot table 0x477f74 + 8 resource (16 bytes a slot, indexed); territory + 0x3a + 4 x resource (u32 stock, tested against 0) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x43417e WorldMapViewTerritoryInformationBlockHitTest |
| Data | none |
| Tests |  |

## What it does

Returns 1 when the territory holds a stock other than 0 of the resource shown in the given stockpile slot, else 0.

## How it is used

The information block hit test 0x43417e uses it to tell whether a stockpile slot can be picked.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x434158-0x434159
i32 resource = i32[0x477f7c + (argument 2 slot << 4)]     # the resource shown in this stockpile slot, from the slot table 0x477f74 (16 bytes a slot, + 8 resource) ; 0x43415b-0x434161
if u32[argument 1 territory + 0x3a + resource * 4] != 0     # the territory's stock of that resource ; 0x434167-0x43416f
    return 1     # jumps to the frame exit                   ; 0x434171-0x434176
end
return 0                                                     ; 0x434178
frame pop ebp; ret 8                                         ; 0x43417a-0x43417b
```
