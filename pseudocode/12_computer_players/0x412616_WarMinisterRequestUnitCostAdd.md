# 0x412616 WarMinisterRequestUnitCostAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412616 |
| Name | WarMinisterRequestUnitCostAdd |
| Range | 0x412616-0x412653 61 sha256:1dff75703f00ce39dac1b87338cbd6fe8b7ba0145a70dc31ac77b5764ba191d1 |
| System | 12 |
| File | 12_computer_players/0x412616_WarMinisterRequestUnitCostAdd.md |
| Status | written |
| Build order | 1 |
| Tracker | 480 |
| Rules | F33.15 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the War minister's slot); type:i32@[ebp+0x10] (unit type) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number, passed to PriceOfUnitType); price + 4 + 4 x k (low 16 bits of the amount of resource k, k 0 to 10, from the local price block) |
| Writes | slot + 0x26 + 2 x k (u16 requested amount of resource k, k 0 to 10, 16-bit, wraps) |
| Random | none |
| Calls | 0x429547 PriceOfUnitType |
| Called by | 0x41ac65 WarMinisterUnitRequestsFromBuildings |
| Data | none |
| Tests |  |

## What it does

Adds the price of one unit of the type (PriceOfUnitType 0x429547) to the minister's request: for each of the 11 resources, the low 16 bits of its amount are added to the slot's 16-bit requested value (+ 0x26 + 2 x resource). Labor, technology and the energy-upkeep request are not touched.

## How it is used

Only the War minister's requests 0x41ac65 call it (nine sites, spec F33.15 .317587), for one unit of each class whose need exceeds the queued count.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx           ; 0x412616-0x41261c
ptr slot = argument 2     # minister slot ; 0x41261d
# price is the local block of 13 32-bit numbers at [ebp - 0x34]: + 0 labor, + 4 + 4 x k resource k (k 0 to 10), + 0x30 technology needed
PriceOfUnitType 0x429547(0x4ed50c + argument 1 * 0x25e, argument 3, address of price)     # player record (signed product, lower 32 bits kept), unit type ; 0x412620-0x412635
i32 resource = 0                                                 ; 0x41263a
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412647-0x41264a
    u16 amount = u16[price + 4 + resource * 4]     # low 16 bits of the amount ; 0x41263c
    u16[slot + 0x26 + resource * 2] = trunc16(u16[slot + 0x26 + resource * 2] + amount)     # requested amount of resource, 16-bit, wraps ; 0x412641
    resource = resource + 1                                      ; 0x412646
end
frame pop ebx; mov esp, ebp; pop ebp; ret 0xc                    ; 0x41264c-0x412650
```
