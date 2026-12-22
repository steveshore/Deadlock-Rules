# 0x415cb8 ComputerPlayerBlackMarketTrade
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415cb8 |
| Name | ComputerPlayerBlackMarketTrade |
| Range | 0x415cb8-0x415d96 222 sha256:2da56e7f43f3c3e543e4bc61c38a69a3deaad1aa4b15e33fcd02a3343dd1ca59 |
| System | 12 |
| File | 12_computer_players/0x415cb8_ComputerPlayerBlackMarketTrade.md |
| Status | written |
| Build order | 25 |
| Tracker | 535 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, a computer player) |
| Returns | none (eax is left as SenatorBobBlackMarketResourceSell 0x415c10 left it) |
| Reads | 0x4b4d60:the colony's territory list ring (the address is used as a number, passed to each trade) |
| Writes | none (ComputerPlayerBlackMarketNeedsSet 0x415a84 sets the needs; the buy and sell routines trade through command 41) |
| Random | none |
| Calls | 0x415a84 ComputerPlayerBlackMarketNeedsSet; 0x415b23 ComputerPlayerBlackMarketBuyAmount; 0x415b4d SenatorBobBlackMarketResourceBuy; 0x415af6 ComputerPlayerBlackMarketSellAmount; 0x415c10 SenatorBobBlackMarketResourceSell |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | none |
| Tests |  |

## What it does

Trades with the Skirineen for a computer player (spec .353955): sets the needs (0x415a84), buys food, energy and wood (resources 1, 2, 3) in that order, each with the amount from 0x415b23, then sells food, wood, energy, iron, steel, endurium and triidium (1, 3, 2, 4, 5, 6, 7) keeping 0, 50, 50, 250, 100, 50 and 20, each with the amount from 0x415af6.

## How it is used

Each personality's turn calls it on its own roll: Senator Bob 1 in 12 (0x411712), William the Cool and Spyder 1 in 8 (0x411a47, 0x411df2), Techademus 1 in 10 (0x412009).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x415cb8-0x415cbc
i32 player = argument 1     # player number                     ; 0x415cbd
ptr territory_list = 0x4b4d60     # the colony's territory list ring ; 0x415cc0
ComputerPlayerBlackMarketNeedsSet 0x415a84(player)               ; 0x415cc5-0x415cc6
# each pair: the territory list (the fourth argument of the trade) is pushed first, then the amount is computed and pushed with the resource and the player
# buy food (1), energy (2), wood (3)
i32 amount = ComputerPlayerBlackMarketBuyAmount 0x415b23(player, 1) ; 0x415ccb-0x415ccf
SenatorBobBlackMarketResourceBuy 0x415b4d(player, 1, amount, territory_list) ; 0x415cd4-0x415cd8
amount = ComputerPlayerBlackMarketBuyAmount 0x415b23(player, 2)  ; 0x415cdd-0x415ce1
SenatorBobBlackMarketResourceBuy 0x415b4d(player, 2, amount, territory_list) ; 0x415ce6-0x415cea
amount = ComputerPlayerBlackMarketBuyAmount 0x415b23(player, 3)  ; 0x415cef-0x415cf3
SenatorBobBlackMarketResourceBuy 0x415b4d(player, 3, amount, territory_list) ; 0x415cf8-0x415cfc
# sell food (keep 0), wood (keep 50), energy (keep 50), iron (keep 250), steel (keep 100), endurium (keep 50), triidium (keep 20)
amount = ComputerPlayerBlackMarketSellAmount 0x415af6(player, 1, 0) ; 0x415d01-0x415d07
SenatorBobBlackMarketResourceSell 0x415c10(player, 1, amount, territory_list) ; 0x415d0c-0x415d10
amount = ComputerPlayerBlackMarketSellAmount 0x415af6(player, 3, 50) ; 0x415d15-0x415d1b
SenatorBobBlackMarketResourceSell 0x415c10(player, 3, amount, territory_list) ; 0x415d20-0x415d24
amount = ComputerPlayerBlackMarketSellAmount 0x415af6(player, 2, 50) ; 0x415d29-0x415d2f
SenatorBobBlackMarketResourceSell 0x415c10(player, 2, amount, territory_list) ; 0x415d34-0x415d38
amount = ComputerPlayerBlackMarketSellAmount 0x415af6(player, 4, 250) ; 0x415d3d-0x415d46
SenatorBobBlackMarketResourceSell 0x415c10(player, 4, amount, territory_list) ; 0x415d4b-0x415d4f
amount = ComputerPlayerBlackMarketSellAmount 0x415af6(player, 5, 100) ; 0x415d54-0x415d5a
SenatorBobBlackMarketResourceSell 0x415c10(player, 5, amount, territory_list) ; 0x415d5f-0x415d63
amount = ComputerPlayerBlackMarketSellAmount 0x415af6(player, 6, 50) ; 0x415d68-0x415d6e
SenatorBobBlackMarketResourceSell 0x415c10(player, 6, amount, territory_list) ; 0x415d73-0x415d77
amount = ComputerPlayerBlackMarketSellAmount 0x415af6(player, 7, 20) ; 0x415d7c-0x415d82
SenatorBobBlackMarketResourceSell 0x415c10(player, 7, amount, territory_list) ; 0x415d87-0x415d8b
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x415d90-0x415d93
```
