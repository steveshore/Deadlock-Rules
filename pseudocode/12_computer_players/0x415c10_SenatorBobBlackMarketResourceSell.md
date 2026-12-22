# 0x415c10 SenatorBobBlackMarketResourceSell
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415c10 |
| Name | SenatorBobBlackMarketResourceSell |
| Range | 0x415c10-0x415cb8 168 sha256:127ada65c57b77ee8d0f09515da1de90b6808eb5ebdbd232924f1b11ecc132b8 |
| System | 12 |
| File | 12_computer_players/0x415c10_SenatorBobBlackMarketResourceSell.md |
| Status | written |
| Build order | 24 |
| Tracker | 534 |
| Rules | F33.16 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (player number); resource:i32@[ebp+0xc] (resource number 1 to 7 from the caller); amount:i32@[ebp+0x10] (units to sell, from 0x415af6); territory_list:ptr@[ebp+0x14] (the colony's territory list ring, 0x4b4d60) |
| Returns | none (eax is left as SendSkirineenResourceTrade 0x446234 left it, or as the last test left it) |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race; 0 = the race has no morale); 0x4ed50c:player records of 0x25e bytes (the address is used as a number, passed as the trader's record); list entry + 0 (ptr territory record), + 4 (ptr next entry); territory+0x5e6:i16 family 6 (culture building) count; territory+0x27:i8 morale; territory+0x3a+4r:i32 stock of resource r (1 to 10); territory+0x1a:i16 territory number |
| Writes | none (SendSkirineenResourceTrade 0x446234 and SkirineenResourceTradeApply 0x426620 write) |
| Random | none |
| Calls | 0x446234 SendSkirineenResourceTrade |
| Called by | 0x415cb8 ComputerPlayerBlackMarketTrade |
| Data | races.csv |
| Tests |  |

## What it does

Sells a resource to the Skirineen for a computer player (command 41, a negative amount): among the territories with morale 80 or more and a culture building (or all, when the race has no morale) it takes the one holding the most of the resource (more than 0, the first of equals) and sells the smaller of the amount and that territory's stock. With no such territory, or an amount of 0 or less, nothing is sold.

## How it is used

Senator Bob's black-market trading 0x415cb8 calls it after the purchases of its sibling SenatorBobBlackMarketResourceBuy 0x415b4d, for food (keeping 0), wood (50), energy (50), iron (250), steel (100), endurium (50) and triidium (20) in that order (resources 1, 3, 2, 4, 5, 6, 7), each with the amount from 0x415af6 (F33.16 .353955).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x415c10-0x415c16
ptr list_entry = argument 4     # the colony's territory list ring (0x4b4d60 from the caller) ; 0x415c17
i32 resource = argument 2                                    ; 0x415c1a
if argument 3 > 0 (signed)     # amount to sell ; 0x415c1d-0x415c21
{
    ptr chosen_territory = 0                                 ; 0x415c27
    ptr list_start = list_entry                              ; 0x415c29
    i32 best_stock = 0     # local_0x4 ; 0x415c2b-0x415c2d
    while list_entry != list_start     # tested at the end of each pass; the first pass always runs ; 0x415c30, 0x415c71-0x415c76
    {
        ptr territory = u32[list_entry]                      ; 0x415c30
        # a territory qualifies when it has a culture building (+0x5e6) or the race has no morale (riot threshold 0), and its morale is at least 80
        if i16[territory + 0x5e6] != 0 or u16[0x4b8726 + sx8(i8[0x4ed50e + argument 1 * 0x25e]) * 2] == 0     # race of the player (player x 0x12f x 2, signed product, lower 32 bits kept) ; 0x415c32-0x415c54
        {
            if sx8(i8[territory + 0x27]) >= 80 (signed)     # morale ; 0x415c56-0x415c5d
            {
                if i32[territory + 0x3a + resource * 4] > best_stock (signed)     # stock of the resource; the first of equals wins ; 0x415c5f-0x415c66
                {
                    best_stock = i32[territory + 0x3a + resource * 4] ; 0x415c68-0x415c6c
                    chosen_territory = territory             ; 0x415c6f
                }
            }
        }
        list_entry = u32[list_entry + 0x4]     # next entry ; 0x415c71
    }
    if chosen_territory != 0                                 ; 0x415c78-0x415c7a
    {
        if best_stock < argument 3 (signed)     # the smaller of the two, by its address ; 0x415c7c-0x415c82
            i32 amount = best_stock                          ; 0x415c84-0x415c87, 0x415c8c
        else
            amount = argument 3                              ; 0x415c89-0x415c8c
        end
        best_stock = amount     # local_0x4 ; 0x415c8e
        SendSkirineenResourceTrade 0x446234(0x4ed50c + argument 1 * 0x25e, resource, 0 - amount, sx16(i16[chosen_territory + 0x1a]))     # player record (signed product, lower 32 bits kept), a sale (negative amount), territory number ; 0x415c91-0x415cab
    }
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x10 ; 0x415cb0-0x415cb5
```
