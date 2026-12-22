# 0x415b23 ComputerPlayerBlackMarketBuyAmount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415b23 |
| Name | ComputerPlayerBlackMarketBuyAmount |
| Range | 0x415b23-0x415b4d 42 sha256:9b45a252a55f0b2103f4cd2806ad8f3e0d170e8a9efcbbb37199fd8c14c4a036 |
| System | 12 |
| File | 12_computer_players/0x415b23_ComputerPlayerBlackMarketBuyAmount.md |
| Status | written |
| Build order | 0 |
| Tracker | 532 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (not read); resource:i32@[ebp+0xc] (resource index, 1 food, 2 energy, 3 wood as called) |
| Returns | i32@eax the amount to buy, 0 or more |
| Reads | 0x4b4d08:i32 the colony's stock per resource (11 32-bit numbers, 0 credits to 10 art, by resource); 0x4b4d34:i32 the colony's net change this turn per resource (by resource); 0x4b5414:i32 the ministers' summed requests per resource, the need (by resource) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x415cb8 ComputerPlayerBlackMarketTrade |
| Data | none |
| Tests |  |

## What it does

Gives the amount of a resource the colony buys from the Skirineen: 5 x (need - (stock + net change this turn)), or 0 when that is below 0; the product is taken before the sign test (32-bit, wrapping).

## How it is used

Called by the black-market trading 0x415cb8 for food, energy and wood, in that order; the result goes to 0x415b4d, which caps it by the credits.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x415b23-0x415b24
i32 resource = argument 2                                        ; 0x415b26
i32 expected = i32[0x4b4d08 + resource * 4]     # colony stock   ; 0x415b29
expected = expected + i32[0x4b4d34 + resource * 4]     # plus this turn's net change ; 0x415b30
i32 amount = i32[0x4b5414 + resource * 4]     # the ministers' summed requests (the need) ; 0x415b37
amount = amount - expected                                       ; 0x415b3e
amount = amount * 5     # lea eax, [eax + eax * 4]; wraps        ; 0x415b40
if amount < 0 (signed), amount = 0                               ; 0x415b43-0x415b47
return amount                                                    ; 0x415b4a
frame pop ebp; ret 8     # returns amount in eax                 ; 0x415b49-0x415b4a
```
