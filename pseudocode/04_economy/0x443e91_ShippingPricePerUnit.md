# 0x443e91 ShippingPricePerUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443e91 |
| Name | ShippingPricePerUnit |
| Range | 0x443e91-0x443f34 163 sha256:3fca0c99deead594d3b6d07435a6f0541a230cef5a56b4451e57df31a8996d81 |
| System | 4 |
| File | 04_economy/0x443e91_ShippingPricePerUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 1454 |
| Rules | F22.1; Formulas 22 |
| Arguments | stdcall ret 8; tier:u32@[ebp+8] (route tier 0 to 3); player:i32@[ebp+0xc] (player number) |
| Returns | i32@eax the shipping price per unit, 0 or more |
| Reads | 0x499134:i16 Transporters known-by bits (technology 34); 0x498dc4:i16 Hoverway known-by bits (technology 12); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8892:i16 race table row 47 shipping price change (working table 0x4b8600 + 14 x 47, 16-bit value per race) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x443f34 ShippingPriceBetweenTerritories; 0x443f96 ShipmentSupplierFind |
| Data | races.csv; technologies.csv |
| Tests | T3-0x443e91-01 |

## What it does

Gives the shipping price per unit for a route tier (spec F22.1, Formulas 22): 0 when the player knows Transporters. Otherwise tier 0 costs 1 with Hoverway known and 2 without, tier 1 costs 3, tier 2 costs 4, tier 3 (no route) costs 5; then the player's race entry of race table row 47 (Human -1, the others 0 in the standard table) is added, and a result below 0 becomes 0. A tier above 3 picks no price: the result then starts from whatever the stack slot at [ebp-4] holds; no caller passes one (both take the tier from 0x443e2a or start at 3 and go down).

## How it is used

Called by the price between territories 0x443f34 (with the tier from 0x443e2a) and by the supplier search 0x443f96 (with the lowest tier it found, at most 3).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx              ; 0x443e91-0x443e97
i32 player = argument 2                                          ; 0x443e98
if (1 << player) & sx16(i16[0x499134]) != 0     # Transporters known ; 0x443e9b-0x443ead
    return 0     # jumps to the frame exit                       ; 0x443eaf-0x443eb1
end
i32 nearest = 1                                                  ; 0x443eb3
if (1 << player) & sx16(i16[0x498dc4]) == 0, nearest = 2     # Hoverway not known ; 0x443eb8-0x443ecc
u32 tier = argument 1                                            ; 0x443ecd
if tier == 0, go to tier0     # sub 1 borrows                    ; 0x443ed0-0x443ed3
if tier == 1, go to tier1                                        ; 0x443ed5
if tier == 2, go to tier2                                        ; 0x443ed7-0x443ed8
if tier == 3, go to tier3                                        ; 0x443eda-0x443edb
go to race     # any other tier leaves price as the stack slot at [ebp-4] held ; 0x443edd
tier0: i32 price = nearest                                       ; 0x443edf
go to race                                                       ; 0x443ee2
tier1: price = 3                                                 ; 0x443ee4
go to race                                                       ; 0x443eeb
tier2: price = 4                                                 ; 0x443eed
go to race                                                       ; 0x443ef4
tier3: price = 5                                                 ; 0x443ef6
race: price = price + sx16(i16[0x4b8892 + sx8(i8[0x4ed50e + player * 0x25e]) * 2])     # race table row 47 ; 0x443efd-0x443f13
if price < 0 (signed), price = 0                                 ; 0x443f16-0x443f2b
return price                                                     ; 0x443f31
frame pop ebx; pop ecx, ecx; pop ebp; ret 8     # returns price in eax ; 0x443f2d-0x443f31
```
