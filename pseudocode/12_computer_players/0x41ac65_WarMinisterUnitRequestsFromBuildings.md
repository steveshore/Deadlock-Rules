# 0x41ac65 WarMinisterUnitRequestsFromBuildings
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41ac65 |
| Name | WarMinisterUnitRequestsFromBuildings |
| Range | 0x41ac65-0x41afa1 828 sha256:573988d70198c6c885bd4870702e9680c3f94d095f810249a39fa0e316820471 |
| System | 12 |
| File | 12_computer_players/0x41ac65_WarMinisterUnitRequestsFromBuildings.md |
| Status | written |
| Build order | 2 |
| Tracker | 620 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the War minister's slot; only passed on to WarMinisterRequestUnitCostAdd) |
| Returns | none |
| Reads | 0x521e3e:building records, 0x114 bytes each (the address is used as a number, the walk starts at record 0); 0x56545e:end of the building records (the address is used as a number, the loop end); building + 0x5 (i8 family), + 0x8 (i16 territory number), + 0xe (i8 owning minister, 1 War), + 0x14 (u16 labor left, 0 when finished), + 0x24 (u8 unit type of queue place 1, 0 = empty); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number): territory + 0x20 (i8 owner), + 0x22 (i8 continent); 0x4b8f84:u32 continent records + 0xc continents two steps away, not itself (0x14e bytes per continent from 0x4b8f78); 0x4b59ee:u16, 0x4b59f0:u16, 0x4b59f2:u16, 0x4b59f4:u16, 0x4b59f6:u16, 0x4b59f8:u16, 0x4b59fa:u16, 0x4b59fc:u16 War minister's unit needs classes 1 to 8 (needs 0x4b59ec + 22 x continent + 2 x class); 0x4b5cbe:u16 War minister's unit needs row 32 (the whole colony) class 9 warhead; 0x4b5cd8:u16, 0x4b5cee:u16, 0x4b5d04:u16, 0x4b5d1a:u16, 0x4b5d30:u16, 0x4b5d46:u16, 0x4b5d5c:u16, 0x4b5d72:u16, 0x4b5d88:u16 War minister's units on order 0x4b5cc2 read swapped as 0x4b5cc2 + 22 x class + 2 x continent, classes 1 to 9 |
| Writes | none |
| Random | none |
| Calls | 0x412616 WarMinisterRequestUnitCostAdd |
| Called by | 0x41b97b WarMinisterScore |
| Data | none |
| Tests |  |

## What it does

For each finished War building with fewer than 2 queued units in a territory the player owns, in two passes (pass 0: the building's own continent and row 32, the whole colony; pass 1: every continent two steps away from its own, continent record + 0xc), adds the cost of one unit to the War minister's request (WarMinisterRequestUnitCostAdd 0x412616) for each such continent and class whose need is above the on-order 16-bit value, which is read with class and continent swapped: Factory infantry (type 4) and artillery (8), Shipyard Sea Transport (12) and warship (13), Airport aircraft (11), City Center Colonizer (24), Scout (23) and Command Corps (15). A Missile Base adds a warhead (18) in each pass when an on-order 16-bit value picked by the leftover register ebx is below the whole colony's warhead need.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x41ac65-0x41ac6b
# player = argument 1 (player number); slot = argument 2 (the War minister's slot); both are only passed on to WarMinisterRequestUnitCostAdd
i32 pass = 0     # local [ebp - 4]: pass 0 own continent and the whole colony, pass 1 the continents two steps away ; 0x41ac6c-0x41ac6e
while pass < 2 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41af8f-0x41af93
    ptr building = 0x521e3e     # building record 0 (records of 0x114 bytes, record 0 included) ; 0x41ac71
    while building < 0x56545e (unsigned)     # 0x56545e: end of the building records; the jump goes to the test at the foot first ; 0x41ac76, 0x41af80-0x41af86
        if building != 0 and u16[building + 0x14] == 0 and sx8(i8[building + 0xe]) - 1 == 0 and u8[building + 0x24] == 0     # (building is never 0) no labor left: finished; owning minister 1 War; queue place 1 empty: fewer than 2 queued ; 0x41ac7b-0x41ac9d
            ptr territory = sx16(i16[building + 8]) * 0x6ce + 0x4f241e     # the building's territory record; the product keeps its lower 32 bits ; 0x41aca3-0x41acad
            if sx8(i8[territory + 0x20]) == argument 1     # the territory's owner is the player ; 0x41acb3-0x41acba
                u32 family_index = sx8(i8[building + 5]) - 4     # building family - 4 ; 0x41acc0-0x41acc4
                if family_index <= 8 (unsigned)     # family 4 to 12 ; 0x41acc7-0x41acca
                    switch family_index through jump table 0x41acd7     # cases from d.sh func; cases 1, 2, 7, 8 (families 5, 6, 11, 12) do nothing ; 0x41acd0
                    # table 0x41acd7, 36 bytes (jump)
                    case 5: i32 continent = 0     # family 9 City Center ; 0x41acfb
                        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41adb2-0x41adb5
                            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and (1 << continent) & u32[0x4b8f84 + sx8(i8[territory + 0x22]) * 0x14e] != 0)     # pass 0: own continent (+ 0x22) or the whole colony; pass 1: continent record + 0xc, continents two steps away, not itself (the product keeps its lower 32 bits) ; 0x41acfd-0x41ad49
                                if i16[0x4b59fc + continent * 22] > i16[0x4b5d72 + continent * 2] (signed)     # need of class 8 (Colonizer) on the continent > the on-order 16-bit value read swapped (11 x class + continent) ; 0x41ad4b-0x41ad5e
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 24)     # Colonizer ; 0x41ad60-0x41ad68
                                end
                                if i16[0x4b59fa + continent * 22] > i16[0x4b5d5c + continent * 2] (signed)     # class 7 (Scout), on-order 16-bit value read swapped ; 0x41ad6d-0x41ad80
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 23)     # Scout ; 0x41ad82-0x41ad8a
                                end
                                if i16[0x4b59f8 + continent * 22] > i16[0x4b5d46 + continent * 2] (signed)     # class 6 (Command Corps), on-order 16-bit value read swapped ; 0x41ad8f-0x41ada2
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 15)     # Command Corps ; 0x41ada4-0x41adac
                                end
                            end
                            continent = continent + 1            ; 0x41adb1
                        end
                        break                                    ; 0x41adbb
                    case 0: continent = 0     # family 4 Factory ; 0x41adc0
                        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41ae49-0x41ae4c
                            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and (1 << continent) & u32[0x4b8f84 + sx8(i8[territory + 0x22]) * 0x14e] != 0)     # pass 0: own continent (+ 0x22) or the whole colony; pass 1: continent record + 0xc, continents two steps away, not itself (the product keeps its lower 32 bits) ; 0x41adc2-0x41ae02
                                if i16[0x4b59ee + continent * 22] > i16[0x4b5cd8 + continent * 2] (signed)     # class 1 (infantry), on-order 16-bit value read swapped ; 0x41ae04-0x41ae17
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 4)     # Assault Trooper ; 0x41ae19-0x41ae21
                                end
                                if i16[0x4b59f0 + continent * 22] > i16[0x4b5cee + continent * 2] (signed)     # class 2 (artillery), on-order 16-bit value read swapped ; 0x41ae26-0x41ae39
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 8)     # Holocaust Cannon ; 0x41ae3b-0x41ae43
                                end
                            end
                            continent = continent + 1            ; 0x41ae48
                        end
                        break                                    ; 0x41ae52
                    case 3: continent = 0     # family 7 Shipyard ; 0x41ae57
                        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41aee0-0x41aee3
                            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and (1 << continent) & u32[0x4b8f84 + sx8(i8[territory + 0x22]) * 0x14e] != 0)     # pass 0: own continent (+ 0x22) or the whole colony; pass 1: continent record + 0xc, continents two steps away, not itself (the product keeps its lower 32 bits) ; 0x41ae59-0x41ae99
                                if i16[0x4b59f4 + continent * 22] > i16[0x4b5d1a + continent * 2] (signed)     # class 4 (transport), on-order 16-bit value read swapped ; 0x41ae9b-0x41aeae
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 12)     # Sea Transport ; 0x41aeb0-0x41aeb8
                                end
                                if i16[0x4b59f6 + continent * 22] > i16[0x4b5d30 + continent * 2] (signed)     # class 5 (warship), on-order 16-bit value read swapped ; 0x41aebd-0x41aed0
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 13)     # Shockwave Dreadnought ; 0x41aed2-0x41aeda
                                end
                            end
                            continent = continent + 1            ; 0x41aedf
                        end
                        break                                    ; 0x41aee9
                    case 4: continent = 0     # family 8 Airport ; 0x41aeee
                        while continent <= 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41af55-0x41af58
                            if (pass == 0 and (continent == sx8(i8[territory + 0x22]) or continent == 32)) or (pass == 1 and continent != sx8(i8[territory + 0x22]) and continent != 32 and (1 << continent) & u32[0x4b8f84 + sx8(i8[territory + 0x22]) * 0x14e] != 0)     # pass 0: own continent or the whole colony; pass 1: continents two steps away ; 0x41aef0-0x41af30
                                if i16[0x4b59f2 + continent * 22] > i16[0x4b5d04 + continent * 2] (signed)     # class 3 (aircraft), on-order 16-bit value read swapped ; 0x41af32-0x41af45
                                    WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 11)     # Supernova Spyjet ; 0x41af47-0x41af4f
                                end
                            end
                            continent = continent + 1            ; 0x41af54
                        end
                        break                                    ; 0x41af5a
                    # continent (register ebx) is not set in this case: it holds the caller's ebx (the player number, 0x41b984) until a continent loop above has run, then 33
                    case 6: if i16[0x4b5d88 + continent * 2] < i16[0x4b5cbe] (signed)     # family 10 Missile Base, in both passes; on-order 16-bit value (class 9 column at that leftover index) < the whole colony's warhead need (row 32, class 9) ; 0x41af5c-0x41af6b
                            WarMinisterRequestUnitCostAdd 0x412616(argument 1, argument 2, 18)     # Supernova Warhead ; 0x41af6d-0x41af75
                        end
                    end
                end
            end
        end
        building = building + 0x114                              ; 0x41af7a
    end
    pass = pass + 1                                              ; 0x41af8c
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8         ; 0x41af99-0x41af9e
```
