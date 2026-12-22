# 0x415b4d SenatorBobBlackMarketResourceBuy
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415b4d |
| Name | SenatorBobBlackMarketResourceBuy |
| Range | 0x415b4d-0x415c10 195 sha256:9be5e623d6afc660f29967ca11febf6dab7f175cbcff05bab13fef5a84da3699 |
| System | 12 |
| File | 12_computer_players/0x415b4d_SenatorBobBlackMarketResourceBuy.md |
| Status | written |
| Build order | 24 |
| Tracker | 533 |
| Rules | F33.16 |
| Arguments | stdcall ret 0x10; player:i32@[ebp+8] (player number); resource:i32@[ebp+0xc] (resource number: 1 food, 2 energy or 3 wood from the caller); amount:i32@[ebp+0x10] (units wanted, from 0x415b23; cut and written back here); territory_list:ptr@[ebp+0x14] (the colony's territory list ring, 0x4b4d60) |
| Returns | none (eax is left as SendSkirineenResourceTrade 0x446234 left it, or as the last test left it) |
| Reads | 0x4ed518:i32 player records + 0xc credits (0x25e-byte records from 0x4ed50c); 0x4781e8:i32 Skirineen purchase price by resource (11 entries); 0x4ed50e:i8 player records + 2 race; 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race; 0 = the race has no morale); 0x4ed50c:player records of 0x25e bytes (the address is used as a number, passed as the trader's record); list entry + 0 (ptr territory record), + 4 (ptr next entry); territory+0x5e6:i16 family 6 (culture building) count; territory+0x27:i8 morale; territory+0x1a:i16 territory number |
| Writes | none (SendSkirineenResourceTrade 0x446234 and SkirineenResourceTradeApply 0x426620 write) |
| Random | none |
| Calls | 0x446234 SendSkirineenResourceTrade |
| Called by | 0x415cb8 ComputerPlayerBlackMarketTrade |
| Data | formula_tables.json#tables.skirineen_purchase_price; races.csv |
| Tests |  |

## What it does

Buys a resource from the Skirineen for a computer player (command 41): the amount is cut to the credits divided by the purchase price (signed, rounded toward zero), and when it stays above 0 it goes to the territory with the highest morale (the last of equals, morale 0 or more) among those with a culture building, or among all territories when the race has no morale or the resource is 3 (wood). With no such territory nothing is bought.

## How it is used

Senator Bob's black-market trading 0x415cb8 calls it for food, energy and wood (resources 1, 2, 3) in that order, each with the amount from 0x415b23, before it sells with its sibling SenatorBobBlackMarketResourceSell 0x415c10 (F33.16 .353955).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x415b4d-0x415b55
ptr list_entry = argument 4     # the colony's territory list ring (0x4b4d60 from the caller) ; 0x415b56
i32 player = argument 1                                      ; 0x415b59
if argument 3 > 0 (signed)     # amount wanted ; 0x415b5c-0x415b60
{
    i32 credits = i32[0x4ed518 + player * 0x25e]     # player records + 0xc credits (player x 0x12f x 2, signed product, lower 32 bits kept) ; 0x415b66-0x415b6c
    i32 resource = argument 2                                ; 0x415b73
    i32 price = i32[0x4781e8 + resource * 4]     # Skirineen purchase price of the resource ; 0x415b76
    i32 affordable = credits / price     # signed, rounds toward zero; the remainder is not kept ; 0x415b7d-0x415b7e
    local_0x4 = affordable                                   ; 0x415b80
    if argument 3 < affordable (signed)     # the smaller of the two, by its address ; 0x415b83-0x415b89
        i32 amount = argument 3                              ; 0x415b8b-0x415b8e, 0x415b93
    else
        amount = affordable                                  ; 0x415b90-0x415b93
    end
    argument 3 = amount                                      ; 0x415b95
    if argument 3 > 0 (signed)                               ; 0x415b98-0x415b9c
    {
        ptr chosen_territory = 0                             ; 0x415b9e
        ptr list_start = list_entry     # local_0x8 ; 0x415ba0
        i32 best_morale = 0                                  ; 0x415ba3
        while list_entry != list_start     # tested at the end of each pass; the first pass always runs ; 0x415ba5, 0x415bde-0x415be4
        {
            ptr territory = u32[list_entry]                  ; 0x415ba5
            # a territory qualifies when it has a culture building (+0x5e6), or the race has no morale (riot threshold 0), or the resource is 3 (wood)
            if i16[territory + 0x5e6] != 0 or u16[0x4b8726 + sx8(i8[0x4ed50e + player * 0x25e]) * 2] == 0 or resource == 3     # race of the player (player x 0x12f x 2, signed product, lower 32 bits kept) ; 0x415ba7-0x415bce
            {
                if best_morale <= sx8(i8[territory + 0x27]) (signed)     # morale; the last of equals wins ; 0x415bd0-0x415bd6
                {
                    best_morale = sx8(i8[territory + 0x27])  ; 0x415bd8
                    chosen_territory = territory             ; 0x415bdc
                }
            }
            list_entry = u32[list_entry + 0x4]     # next entry ; 0x415bde
        }
        if chosen_territory != 0                             ; 0x415be6-0x415be8
            SendSkirineenResourceTrade 0x446234(0x4ed50c + player * 0x25e, resource, argument 3, sx16(i16[chosen_territory + 0x1a]))     # player record (signed product, lower 32 bits kept), a purchase (positive amount), territory number ; 0x415bea-0x415c02
        end
    }
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x10 ; 0x415c07-0x415c0d
```
