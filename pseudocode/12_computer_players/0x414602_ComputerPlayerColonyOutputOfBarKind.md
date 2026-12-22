# 0x414602 ComputerPlayerColonyOutputOfBarKind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414602 |
| Name | ComputerPlayerColonyOutputOfBarKind |
| Range | 0x414602-0x41468f 141 sha256:3ccff56e9659bc4cc4ec038ac84acdf3fcc574ed93263f84b7a380d9072a56b3 |
| System | 12 |
| File | 12_computer_players/0x414602_ComputerPlayerColonyOutputOfBarKind.md |
| Status | written |
| Build order | 2 |
| Tracker | 509 |
| Rules | F33.16 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); kind:i32@[ebp+0xc] (bar kind code; the only caller 0x41468f passes its own, 12 food from its callers) |
| Returns | i32@eax the sum, over every switched-on building with its materials in whose territory the player owns, of the output of the building's first bar of that kind (wraps at 32 bits); 0 when there is none |
| Reads | 0x521e3e:building records, 0x114 bytes each (the address is used as a number, the loop start); 0x56545e:end of the building records (the address is used as a number, the loop end); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number, territory record by number); 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number: the player record passed on); building + 2 (u8 flags, 0x2 materials in, 0x4 switched on), + 7 (i8 square number 0 to 35), + 8 (i16 territory number), + 0x18 (i8 workers); territory + 0x20 (i8 owner); local outputs array (five i32) filled by BarOutputsOfBuilding 0x429d62 |
| Writes | none |
| Random | none |
| Calls | 0x412e57 ComputerPlayerBuildingBarIndexOfKind; 0x429d62 BarOutputsOfBuilding |
| Called by | 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered |
| Data | none |
| Tests |  |

## What it does

Walks all building records; for each one in a territory the player owns that is switched on, has its materials in and has a bar of the kind asked for (0x412e57 on the building's own bars), it adds that bar's output from BarOutputsOfBuilding 0x429d62 to a total and returns the total. The building's worker count is passed as BarOutputsOfBuilding's potential flag, so a building with workers counts at its potential output (table bars, share 100, workers the smaller of the table limit and the housing room) and one with no workers at its actual output.

## How it is used

Called twice by 0x41468f (at 0x41469f and 0x41474a) for the colony's food before and after it adds workers to farms with ComputerPlayerBuildingWithLargestWorkerGain 0x4129a9.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x414602-0x41460a
i32 total_output = 0     # kept at [ebp - 4]                     ; 0x41460b-0x41460d
ptr building = 0x521e3e     # building records, 0x114 bytes each ; 0x414610
while building < 0x56545e (unsigned)     # 0x56545e: end of the building records; the jump at 0x414615 goes to the test first ; 0x414615, 0x41467b-0x414681
    ptr territory = 0x4f241e + sx16(i16[building + 8]) * 0x6ce     # territory record by territory number (product signed, lower 32 bits kept) ; 0x414617-0x414621
    if sx8(i8[territory + 0x20]) == argument 1     # owned by the player ; 0x414627-0x41462e
        if (u8[building + 2] & 4) != 0     # switched on         ; 0x414630-0x414634
            if (u8[building + 2] & 2) != 0     # materials in    ; 0x414636-0x41463a
                i32 bar = ComputerPlayerBuildingBarIndexOfKind 0x412e57(building, argument 2)     # the building's own bar 0 to 4 of the kind asked for, or -1 ; 0x41463c-0x414645
                if bar != -1                                     ; 0x414647-0x41464a
                    # i32 outputs[5] is the local array at [ebp - 0x18]
                    BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, sx8(i8[building + 7]), outputs, sx8(i8[building + 0x18]))     # player record, square 0 to 35; the building's workers are passed as the potential flag ; 0x41464c-0x414669
                    total_output = total_output + outputs[bar]     # wraps ; 0x41466e-0x414672
                end
            end
        end
    end
    building = building + 0x114     # next building record       ; 0x414675
end
return total_output                                              ; 0x414683
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x414686-0x41468c
```
