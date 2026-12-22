# 0x427a34 SkirineenMercenaryPrice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427a34 |
| Name | SkirineenMercenaryPrice |
| Range | 0x427a34-0x427a62 46 sha256:869e6e9e76a28d8e6b0212e84de1ea4d2e2915a0ca58a862baaccc039ba03928 |
| System | 10 |
| File | 10_missions_events/0x427a34_SkirineenMercenaryPrice.md |
| Status | written |
| Build order | 5 |
| Tracker | 888 |
| Rules | Formulas 14; F14.1 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record of the buyer); offer:i32@[ebp+0xc] (mercenary offer 0 to 10) |
| Returns | i32@eax the price in credits: 10 x the whole square root of the strength of a new unit of the offer's type for that player |
| Reads | 0x47826c:u32 mercenary table + 4 unit type (36-byte records from 0x478268, offer n at 0x478268 + 36 x n); player + 0 (i8 player number) |
| Writes | none |
| Random | none |
| Calls | 0x423a76 StrengthOfNewUnitOfType; 0x43f2bc WholeSquareRoot |
| Called by | 0x417800 ComputerPlayerOpeningScriptRun; 0x427a62 SkirineenMercenaryOfferListBuild; 0x427d5b SkirineenMercenaryDialogCommand; 0x427fc0 SkirineenMercenaryPurchaseApply |
| Data | strings.json#tables.name_tables.mercenary_offer_names |
| Tests | T3-0x427a34-01 |

## What it does

Gives the price of a Skirineen mercenary (spec F14.1, Formulas 14): StrengthOfNewUnitOfType 0x423a76(player number, the offer's unit type), its whole square root (0x43f2bc), times 10.

## How it is used

The price is worked out afresh at each use: the offer list 0x427a62, the opening script runner 0x417800 (against the treasury before a computer player buys), the Buy command 0x427d5b (refused when the treasury is below it) and the purchase 0x427fc0 (charged).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x427a34-0x427a37
i32 offer = argument 2     # mercenary offer 0 to 10            ; 0x427a38
u32 unit_type = u32[0x47826c + offer * 36]     # mercenary table 0x478268, 36-byte records: + 4 unit type ; 0x427a3b-0x427a3e
ptr player = argument 1     # player record                     ; 0x427a46
i32 strength = StrengthOfNewUnitOfType 0x423a76(sx8(i8[player + 0]), unit_type)     # player number ; 0x427a45, 0x427a49-0x427a4d
i32 root = WholeSquareRoot 0x43f2bc(strength)                    ; 0x427a52-0x427a53
return (root + root) * 5     # 10 x the square root, 32-bit, wraps ; 0x427a58-0x427a5a
frame pop ebx; pop ebp; ret 8                                    ; 0x427a5d-0x427a5f
```
