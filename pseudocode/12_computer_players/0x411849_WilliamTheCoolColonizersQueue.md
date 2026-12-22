# 0x411849 WilliamTheCoolColonizersQueue
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411849 |
| Name | WilliamTheCoolColonizersQueue |
| Range | 0x411849-0x411957 270 sha256:e0064ec09c4ea8c8f8648bd58ee4e888970832df54a9731a11cbb202c94acabb |
| System | 12 |
| File | 12_computer_players/0x411849_WilliamTheCoolColonizersQueue.md |
| Status | written |
| Build order | 24 |
| Tracker | 462 |
| Rules | F33.16 + B8 |
| Arguments | stdcall ret 4; player_number:i32@[ebp+8] (William the Cool's player number) |
| Returns | i32@eax 1 when any of the player's regions borders unowned land (region + 0x12 not 0), else 0; the caller 0x411957 does not use it |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number, player record = 0x4ed50c + 0x25e x player number); 0x4bb938:region records, 32 x 0x6a bytes (the address is used as a number): region + 0x4 (i16 owner), + 0x6 (i16 territories), + 0x12 (u16 unowned land territories bordering the group), + 0x32 (i16 colonists), + 0x46 (u16 City Center count, family 9 of the family counts at + 0x34); 0x4bc678:end of the region records (the address is used as a number, the loop end); 0x521e3e:building records, 1,000 of 0x114 bytes (the address is used as a number): building + 0x4 (i8 building type), + 0x8 (i16 territory number), + 0x23 (u8 first queued unit type, 0 empty); 0x56545e:end of the building records (the address is used as a number, the loop end); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number): territory + 0x20 (i8 owner), + 0x30 (i16 colonists) |
| Writes | the local price record (through PriceOfUnitType 0x429547); through SendQueueUnit 0x445b6b: a Colonizer queued in the City Center |
| Random | none |
| Calls | 0x429547 PriceOfUnitType; 0x41d0f1 ComputerTaskForceOfKindFind; 0x4437dc BuildingOrUnitPaymentCheck; 0x445b6b SendQueueUnit |
| Called by | 0x411957 WilliamTheCoolTurn |
| Data | none |
| Tests |  |

## What it does

William the Cool's colonizers (spec F33.16 .361019): for each region of his that borders unowned land, when he has no Expand task force, the region has a City Center and its colonists divided by its territories (signed, rounds toward zero) are at least 300, every City Center of his anywhere with an empty first queue place, in a territory with more than 300 colonists, queues a Colonizer (unit type 24, command 23) when BuildingOrUnitPaymentCheck 0x4437dc passes.

## How it is used

Called by William the Cool's turn 0x411957 on a 1 in 8 roll (the roll is the caller's).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40; push ebx; push esi; push edi ; 0x411849-0x411851
i32 player_number = argument 1     # William's player number (edi) ; 0x411852
ptr player = 0x4ed50c + player_number * 0x25e     # player record; product signed, lower 32 bits kept (local_0x4) ; 0x411855-0x411861
u32 has_unowned_land = 0     # the result (local_0xc)            ; 0x411864-0x411866
PriceOfUnitType 0x429547(player, 24, address of local_0x40)     # the Colonizer's price into the price record local_0x40 (13 32-bit numbers) ; 0x411869-0x411872
ptr region = 0x4bb938     # region records, 32 of 0x6a bytes (ebx) ; 0x411877
while region < 0x4bc678 (unsigned)     # the end of the region records; the first test is reached by the jump at 0x41187c ; 0x41187c, 0x41193f-0x411945
    if player_number == sx16(i16[region + 0x4]) and u16[region + 0x12] != 0     # the region is William's and borders unowned land ; 0x411881-0x411892
        has_unowned_land = 1                                     ; 0x411898
        if ComputerTaskForceOfKindFind 0x41d0f1(player_number, 1) == 0 and u16[region + 0x46] != 0     # no Expand task force; the region has a City Center (family 9 count, region + 0x34 + 2 x 9) ; 0x41189f-0x4118b4
            if sx16(i16[region + 0x32]) / sx16(i16[region + 0x6]) >= 300 (signed)     # colonists per territory; idiv, quotient kept, rounds toward zero ; 0x4118ba-0x4118cc
                ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes (esi) ; 0x4118ce
                while building < 0x56545e (unsigned)     # the end of the building records; the first test is reached by the jump at 0x4118d3 ; 0x4118d3, 0x411934-0x41193a
                    if sx8(i8[building + 0x4]) == 33 and u8[building + 0x23] == 0     # a City Center with an empty unit queue (first queued unit type 0) ; 0x4118d5-0x4118e2
                        ptr territory = 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce     # the building's territory record; product signed, lower 32 bits kept (local_0x8) ; 0x4118e4-0x4118f4
                        if sx8(i8[territory + 0x20]) == player_number and i16[territory + 0x30] > 300 (signed)     # William owns it and it has more than 300 colonists ; 0x4118f7-0x41190b
                            if BuildingOrUnitPaymentCheck 0x4437dc(player, territory, address of local_0x40) == 0     # the technology is known and the credits cover the price ; 0x41190d-0x41191e
                                SendQueueUnit 0x445b6b(territory, player, building, 24)     # queue a Colonizer (command 23) ; 0x411920-0x411929
                            end
                        end
                    end
                    building = building + 0x114                  ; 0x41192e
                end
            end
        end
    end
    region = region + 0x6a                                       ; 0x41193c
end
return has_unowned_land     # 1 when any region of William's borders unowned land ; 0x41194b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x41194e-0x411954
```
