# 0x416249 ComputerPlayerBuildUpQueuedUnitBuildingsStaff
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416249 |
| Name | ComputerPlayerBuildUpQueuedUnitBuildingsStaff |
| Range | 0x416249-0x4162f0 167 sha256:1bc15ec30e26d08c7c2e7260e97b1aaf32162e58deb67679f1ceb387e481488e |
| System | 12 |
| File | 12_computer_players/0x416249_ComputerPlayerBuildUpQueuedUnitBuildingsStaff.md |
| Status | written |
| Build order | 25 |
| Tracker | 545 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number 0 to 6); unit_type:i32@[ebp+0xc] (unit type of the build-up script's unit step, sign-extended byte); count:i32@[ebp+0x10] (queued units still to staff: the step's count less the units owned) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x521e3e-0x56545e:building records, 1,000 of 0x114 bytes (0x56545e is the end, where the unit records start); building+0x8:i16 territory index; building+0x18:i8 workers; building+0x23 to +0x26:i8 unit queue places 0 to 3 (unit type, 0 empty); building+0x28:i16 labor left of the first queue place; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4f243e:i8 territory owner (territory records + 0x20); 0x4b549c:i32 workers placed by the build-up script |
| Writes | 0x4b549c:i32 workers placed by the build-up script (raised by 1 per worker) |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding; 0x428741 ComputerPlayerBuildingIdleWorkerFromHousingAdd |
| Called by | 0x4163b4 ComputerPlayerBuildUpScriptRun |
| Data | none |
| Tests |  |

## What it does

Goes through the building records in record order while count is above 0 and, for each building in one of the player's territories whose first queue place is filled with labor left above 0 and that has worker room, takes each of its 4 queue places that holds the unit type: count goes down by 1 and up to 8 idle workers from housing in its territory are added (0x428741, stopping at the first refusal), each counted in 0x4b549c.

## How it is used

The unit step of the build-up script runner 0x4163b4 (at 0x416643) calls it when the units owned plus queued meet the step's count but the units owned do not, with count = the step's count less the units owned.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x416249-0x41624f
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x416250
# argument 3 is the count of queued units still to staff
while building < 0x56545e (unsigned) and argument 3 > 0 (signed)     # 0x56545e: end of the building records ; 0x416255, 0x4162d6-0x4162e2
    if u8[building + 0x23] != 0 and i16[building + 0x28] > 0 (signed)     # first queue place filled, its labor left above 0 ; 0x416257-0x416262
        if sx8(i8[0x4f243e + sx16(i16[building + 0x8]) * 0x367 * 2]) == argument 1     # owner of the building's territory (territory records + 0x20, 0x6ce bytes each) ; 0x416264-0x416279
            if WorkerLimitOfBuilding 0x4280c8(building) > sx8(i8[building + 0x18]) (signed)     # worker room ; 0x41627b-0x416287
                ptr territory = 0x4f241e + sx16(i16[building + 0x8]) * 0x6ce     # signed product, lower 32 bits kept ; 0x416289-0x416293
                i32 place = 0     # kept at [ebp-4]                  ; 0x416299-0x41629b
                while place < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4162ca-0x4162ce
                    if sx8(i8[building + place + 0x23]) == argument 2     # this queue place holds the unit type ; 0x41629e-0x4162a9
                        argument 3 = argument 3 - 1                      ; 0x4162ab
                        i32 added = 0                                    ; 0x4162ae
                        while added < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4162c2-0x4162c5
                            if ComputerPlayerBuildingIdleWorkerFromHousingAdd 0x428741(territory, building) == 0, leave this loop ; 0x4162b0-0x4162b9
                            u32[0x4b549c] = u32[0x4b549c] + 1     # workers placed by the build-up script ; 0x4162bb
                            added = added + 1                            ; 0x4162c1
                        end
                    end
                    place = place + 1                                    ; 0x4162c7
                end
            end
        end
    end
    building = building + 0x114                                  ; 0x4162d0
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0xc     ; 0x4162e8-0x4162ed
```
