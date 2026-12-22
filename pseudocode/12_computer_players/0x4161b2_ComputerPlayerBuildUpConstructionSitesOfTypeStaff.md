# 0x4161b2 ComputerPlayerBuildUpConstructionSitesOfTypeStaff
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4161b2 |
| Name | ComputerPlayerBuildUpConstructionSitesOfTypeStaff |
| Range | 0x4161b2-0x416249 151 sha256:fcf37d06479dcf8499e3b817a04cee249b196f54118724dd7ccd3bda08eb090e |
| System | 12 |
| File | 12_computer_players/0x4161b2_ComputerPlayerBuildUpConstructionSitesOfTypeStaff.md |
| Status | written |
| Build order | 26 |
| Tracker | 544 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (the computer player); type:i32@[ebp+0xc] (building type); count:i32@[ebp+0x10] (the most buildings to staff; counted down in place) |
| Returns | none |
| Reads | 0x521e3e-0x56545e:building records, 1,000 of 0x114 bytes (the addresses are used as numbers: first record and loop end): building + 0x4 (i8 type), + 0x8 (i16 territory number), + 0x14 (u16 labor left); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number, territory record by number); 0x4f243e:i8 territory + 0x20 owner (indexed by territory number); 0x4b4d60:colony's territory list ring, first entry (the address is passed as a number); 0x4b549c:u32 build-up script's count of workers placed this turn; 0x56545e:end of the building records (the address is used as a number: the loop end) |
| Writes | 0x4b549c:u32 build-up script's count of workers placed this turn (the workers added are added to it) |
| Random | none |
| Calls | 0x41476c ComputerPlayerTerritoryNeedingCultureFind; 0x413a98 ComputerPlayerConstructionSiteWorkersAdd |
| Called by | 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | none |
| Tests |  |

## What it does

Puts workers on up to count buildings of a type owned by the player (spec F33.16 .355010): in building record order, each building of the type that is under construction (labor left not 0), or a finished Museum (type 21) standing in the first territory that needs culture (0x41476c), whose territory the player owns, gets workers from ComputerPlayerConstructionSiteWorkersAdd 0x413a98; the workers added go into the count 0x4b549c and each such building takes one from count, whether or not a worker was added.

## How it is used

Called by the build-up script runner 0x4163b4 when enough buildings of a step's type are under construction (count = the step's count less the finished ones), and for Museum steps with count 5 when a Museum is under construction.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4161b2-0x4161b7
i32 type = i32[ebp + 0xc]     # building type                       ; 0x4161b8
i32 player = i32[ebp + 8]                                            ; 0x4161bb
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x4161be
while building < 0x56545e (unsigned) and i32[ebp + 0x10] count > 0 (signed)     # tested before each pass: the code jumps to the test first; 0x56545e is the end of the building records ; 0x4161c3, 0x416234-0x416240
    if sx8(i8[building + 0x4]) building_type == type                 ; 0x4161c5-0x4161cb
        if u16[building + 0x14] labor_left != 0 or (type == 21 and ComputerPlayerTerritoryNeedingCultureFind 0x41476c(player, 0x4b4d60) == 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce)     # under construction, or a finished Museum in the first territory that needs culture (0x4b4d60 colony's territory list ring, first entry; 0x4f241e territory records, signed product, lower 32 bits kept); the search runs only for a finished Museum ; 0x4161cd-0x4161f6
            if sx8(i8[0x4f243e + 0x6ce * sx16(i16[building + 0x8])]) == player     # territory + 0x20 owner; index territory * 0x367, times 2 (signed product, lower 32 bits kept) ; 0x4161f8-0x41620c
                i32 added = ComputerPlayerConstructionSiteWorkersAdd 0x413a98(0x4f241e + sx16(i16[building + 0x8]) * 0x6ce, building)     # 0 to 4 workers ; 0x41620e-0x416220
                u32[0x4b549c] workers_placed = u32[0x4b549c] + added     ; 0x416225
                i32[ebp + 0x10] count = i32[ebp + 0x10] count - 1     # counted also when no worker was added ; 0x41622b
            end
        end
    end
    building = building + 0x114                                      ; 0x41622e
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                    ; 0x416242-0x416246
```
