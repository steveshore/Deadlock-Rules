# 0x446234 SendSkirineenResourceTrade
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446234 |
| Name | SendSkirineenResourceTrade |
| Range | 0x446234-0x446265 49 sha256:15fb36ac20def5a1041ae8e6be29f6c850b9f017e849ffbe410c3c1d4aede9ef |
| System | 10 |
| File | 10_missions_events/0x446234_SendSkirineenResourceTrade.md |
| Status | written |
| Build order | 23 |
| Tracker | 1538 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 0x10; player:ptr@[ebp+8] (the trader's player record); resource:i32@[ebp+0xc] (resource number 1 to 10); amount:i32@[ebp+0x10] (units; a purchase positive, a sale negative); territory:i32@[ebp+0x14] (territory number) |
| Returns | none (eax is left as 0x426620 left it) |
| Reads | player + 0 (i8 player number) |
| Writes | none (0x446945 sends; SkirineenResourceTradeApply 0x426620 writes) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x426620 SkirineenResourceTradeApply |
| Called by | 0x414a20 ComputerPlayerEmptyTerritoriesRaze; 0x415b4d SenatorBobBlackMarketResourceBuy; 0x415c10 SenatorBobBlackMarketResourceSell; 0x417800 ComputerPlayerOpeningScriptRun; 0x42697a SkirineenResourceTradeDialogCommand |
| Data | none |
| Tests |  |

## What it does

Makes a Skirineen resource trade (spec Formulas 14, .79735): sends command 41 from the trader's player number with the resource, amount and territory number (0x446945), then carries the trade out on this machine through SkirineenResourceTradeApply 0x426620. It checks neither the stock nor the credits.

## How it is used

Called by the trade dialog's OK command 0x42697a (all sales first, then all purchases), by Senator Bob's black-market trading 0x414a20, 0x415b4d and 0x415c10 (F33.16 .353955), and by the opening script runner 0x417800 (operation 8, .366860).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x446234-0x446239
i32 amount = argument 3     # units traded; a sale is negative  ; 0x44623a
i32 resource = argument 2     # resource number, 1 to 10        ; 0x44623d
ptr player = argument 1     # the trader's player record        ; 0x446240
SendCommand 0x446945(sx8(i8[player + 0]), 0x29, resource, amount, argument 4)     # sends command 41 from the trader's player number; resource, amount and territory number go as 16-bit values ; 0x446243-0x44624e
SkirineenResourceTradeApply 0x426620(player, resource, amount, argument 4)     # carries the trade out on this machine, with the full 32-bit amount ; 0x446253-0x446259
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10     # returns nothing; eax is left as 0x426620 left it ; 0x44625e-0x446262
```
