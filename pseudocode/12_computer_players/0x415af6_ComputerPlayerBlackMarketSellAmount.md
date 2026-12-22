# 0x415af6 ComputerPlayerBlackMarketSellAmount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415af6 |
| Name | ComputerPlayerBlackMarketSellAmount |
| Range | 0x415af6-0x415b23 45 sha256:dc75596f4a8f6aef25c46385b5cd27201b333e80bcb2a14756fe721e042964ee |
| System | 12 |
| File | 12_computer_players/0x415af6_ComputerPlayerBlackMarketSellAmount.md |
| Status | written |
| Build order | 0 |
| Tracker | 531 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (not read); resource:i32@[ebp+0xc] (resource index, 1 food to 7 triidium as called); keep:i32@[ebp+0x10] (amount to keep) |
| Returns | i32@eax the amount to sell, 0 or more |
| Reads | 0x4b4d34:i32 the colony's net change this turn per resource (11 32-bit numbers, by resource); 0x4b4d08:i32 the colony's stock per resource (11 32-bit numbers, 0 credits to 10 art, by resource); 0x4b5414:i32 the ministers' summed requests per resource, the need (by resource) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x415cb8 ComputerPlayerBlackMarketTrade |
| Data | none |
| Tests |  |

## What it does

Gives the amount of a resource the colony sells to the Skirineen: 0 unless the resource's net change this turn is above 0; then stock - need - keep, or 0 when that is below 0 (32-bit signed, wrapping).

## How it is used

Called by the black-market trading 0x415cb8 for food (keep 0), wood (50), energy (50), iron (250), steel (100), endurium (50) and triidium (20), in that order; the result goes to 0x415c10.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x415af6-0x415af7
i32 resource = argument 2                                        ; 0x415af9
i32 amount = 0                                                   ; 0x415afc
if i32[0x4b4d34 + resource * 4] > 0 (signed)     # the resource's net change this turn is positive ; 0x415afe-0x415b06
    amount = i32[0x4b4d08 + resource * 4]     # colony stock     ; 0x415b08
    amount = amount - i32[0x4b5414 + resource * 4]     # minus the ministers' summed requests (the need) ; 0x415b0f
    amount = amount - argument 3     # minus the amount to keep  ; 0x415b16
    if amount < 0 (signed), amount = 0                           ; 0x415b19-0x415b1d
end
return amount                                                    ; 0x415b20
frame pop ebp; ret 0xc     # returns amount in eax               ; 0x415b1f-0x415b20
```
