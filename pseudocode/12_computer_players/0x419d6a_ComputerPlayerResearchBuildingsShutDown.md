# 0x419d6a ComputerPlayerResearchBuildingsShutDown
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419d6a |
| Name | ComputerPlayerResearchBuildingsShutDown |
| Range | 0x419d6a-0x419e21 183 sha256:0d28515e647f237f180680790cb475a352d64e45ce7c8879eae4d695b0d01f08 |
| System | 12 |
| File | 12_computer_players/0x419d6a_ComputerPlayerResearchBuildingsShutDown.md |
| Status | written |
| Build order | 24 |
| Tracker | 611 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes): + 0x2 (u16 flags value), + 0x5 (i8 family), + 0x8 (i16 territory number), + 0xe (i8 owning minister), + 0x14 (u16 labor left), + 0x18 (u8 workers); 0x56545e:end of the building records (the address is used as a number, the loop end); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number: the building's territory record); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x20, 0x6ce bytes each); 0x4f2453:i8 territory energy % (territory records 0x4f241e + 0x35); 0x4ed546:u8 player records + 0x3a technology being researched (0x25e-byte records from 0x4ed50c, indexed by player) |
| Writes | building + 0x2 (u16 flags value: bit 0x4 switched on cleared) |
| Random | none |
| Calls | 0x445d30 SendBuildingSettings |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | buildings.csv |
| Tests | T3-0x419d6a-01 |

## What it does

Shuts down (clears flag 0x4 and sends command 26) every finished research building (family 5) that the Technology minister owns in the player's territories when it has no workers or the player researches nothing; while researching, a staffed one is shut down only when its territory's energy is under 50% and no research building was shut down earlier in the same pass over the building records (spec F33.16 .352699).

## How it is used

Called by all five personalities' turn routines right after the last staffing step; the Technology score step had switched every Technology building on (TechnologyMinisterBuildingsSwitchOn 0x419d08, F33.14).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x419d6a-0x419d6f
i32 player = argument 1                                          ; 0x419d70
i32 lab_shut_down = 0     # set once any lab is shut down in this pass ; 0x419d73
ptr building = 0x521e3e     # building records, 0x114 bytes each ; 0x419d75
while building < 0x56545e (unsigned)     # tested before each pass (jumps to the test first); 0x56545e is the end of the building records ; 0x419d7a, 0x419e0e-0x419e14
    if building != 0     # always true                           ; 0x419d7f-0x419d81
        if sx8(i8[building + 0xe]) == 4     # owning minister 4 Technology ; 0x419d87-0x419d8e
            if sx8(i8[0x4f243e + sx16(i16[building + 0x8]) * 0x6ce]) == player     # owner (+ 0x20) of the building's territory; signed multiply, lower 32 bits kept ; 0x419d90-0x419da4
                if u16[building + 0x14] == 0     # labor left 0: finished ; 0x419da6-0x419dab
                    if u8[building + 0x18] == 0 or u8[0x4ed546 + player * 0x25e] == 0 or (sx8(i8[0x4f2453 + sx16(i16[building + 0x8]) * 0x6ce]) < 50 (signed) and lab_shut_down == 0)     # no workers, or no technology being researched (player + 0x3a), or the territory's energy % (+ 0x35) is under 50 and no lab was shut down yet ; 0x419dad-0x419ddc
                        if sx8(i8[building + 0x5]) == 5     # family 5: research buildings ; 0x419dde-0x419de5
                            lab_shut_down = 1                    ; 0x419de7
                            u16[building + 0x2] = u16[building + 0x2] & 0xfffb     # flag 0x4 (switched on) cleared: shut down ; 0x419dec
                            SendBuildingSettings 0x445d30(0x4f241e + sx16(i16[building + 0x8]) * 0x6ce, building)     # command 26; territory record of the building ; 0x419df1-0x419e03
                        end
                    end
                end
            end
        end
    end
    building = building + 0x114                                  ; 0x419e08
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x419e1a-0x419e1e
```
