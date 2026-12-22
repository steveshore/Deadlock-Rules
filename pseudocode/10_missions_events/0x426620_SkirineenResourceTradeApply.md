# 0x426620 SkirineenResourceTradeApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426620 |
| Name | SkirineenResourceTradeApply |
| Range | 0x426620-0x426687 103 sha256:67dead734d7b26b3d37f127bada5dac4f9323d66e4a5769aea0183d5f295c37e |
| System | 10 |
| File | 10_missions_events/0x426620_SkirineenResourceTradeApply.md |
| Status | written |
| Build order | 10 |
| Tracker | 859 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 0x10; player:ptr@[ebp+8] (the trader's player record); resource:i32@[ebp+0xc] (resource number 1 to 10); amount:i32@[ebp+0x10] (units; a purchase is positive, a sale negative); territory:i32@[ebp+0x14] (territory number) |
| Returns | none (eax is left as 0x425168 left it) |
| Reads | 0x4f2458:i32 territory records + 0x3a stock of each resource (territory n, resource r at 0x4f241e + 0x6ce x n + 0x3a + 4 x r); 0x4781bc:i32 Skirineen sale price by resource (11 entries); 0x4781e8:i32 Skirineen purchase price by resource (11 entries); player + 0 (i8 player number), + 0xc (i32 treasury) |
| Writes | 0x4f2458:i32 territory records + 0x3a stock of the resource (plus the amount, with no check); player + 0xc (i32 treasury, less the cost, only when the cost is no more than the treasury); the deal log through SkirineenDealLogAdd 0x448491 |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x448491 SkirineenDealLogAdd; 0x425168 MapAreaRedraw |
| Called by | 0x446203 ReceiveSkirineenResourceTrade; 0x446234 SendSkirineenResourceTrade |
| Data | formula_tables.json#tables.skirineen_sale_price; formula_tables.json#tables.skirineen_purchase_price |
| Tests |  |

## What it does

Carries out a Skirineen resource trade, command 41 (spec Formulas 14, .79735): adds the amount to the territory's stock of the resource with no check, then prices it at the sale price for a negative amount or the purchase price otherwise (price x amount, signed, lower 32 bits kept); when that cost is no more than the treasury (signed) the treasury pays it (a sale's negative cost raises it), else only a DEBUG.TXT line is written and nothing is paid. Either way the deal is logged as kind 1 in that territory for the scandal roll and the map is redrawn.

## How it is used

Called by the sender SendSkirineenResourceTrade 0x446234 on the trader's machine right after it sends command 41, and by the receiver ReceiveSkirineenResourceTrade 0x446203 for a received command 41.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x426620-0x426624
i32 amount = argument 3     # units traded; a sale is negative  ; 0x426625
i32 resource = argument 2     # resource number, 1 to 10        ; 0x426628
ptr player = argument 1     # the trader's player record        ; 0x42662b
ptr stocks = 0x4f2458 + argument 4 * 0x6ce     # territory argument 4's record + 0x3a, its stock table (argument 4 x 0x367, signed, lower 32 bits kept, then x 2) ; 0x42662e-0x426635
i32[stocks + resource * 4] = i32[stocks + resource * 4] + amount     # the stock changes first, with no check ; 0x42663c
if amount < 0 (signed)     # a sale; jge goes to the purchase price ; 0x42663f-0x426641
    i32 cost = i32[0x4781bc + resource * 4] * amount     # sale price per unit; signed, lower 32 bits kept; negative for a sale ; 0x426643-0x42664d
else
    cost = i32[0x4781e8 + resource * 4] * amount     # purchase price per unit; signed, lower 32 bits kept ; 0x42664f-0x426656
end
if cost <= i32[player + 0xc] (signed)     # the treasury covers it; jg goes to the else ; 0x426659-0x42665c
    i32[player + 0xc] = i32[player + 0xc] - cost     # treasury; a sale raises it ; 0x42665e-0x426661
else
    DebugLogMessageWrite 0x430287(0x478214)     # DEBUG.TXT line 'Not enough money in _SkirBlackResource'; nothing is paid, the stock change stays ; 0x426663-0x426668
end
SkirineenDealLogAdd 0x448491(sx8(i8[player + 0]), argument 4, 1, cost)     # player number, territory number, kind 1 resources, the cost (not read) ; 0x42666d-0x426677
MapAreaRedraw 0x425168()     # redraw the map ; 0x42667c
frame pop esi; pop ebx; pop ebp; ret 0x10     # returns nothing; eax is left as 0x425168 left it ; 0x426681-0x426684
```
