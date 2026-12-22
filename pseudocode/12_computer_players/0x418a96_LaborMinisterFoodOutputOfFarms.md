# 0x418a96 LaborMinisterFoodOutputOfFarms
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418a96 |
| Name | LaborMinisterFoodOutputOfFarms |
| Range | 0x418a96-0x418b83 237 sha256:c5b7ac15599c0d354a10a09e80b0129e009ceaf7be6f4f57179b9040a979357e |
| System | 12 |
| File | 12_computer_players/0x418a96_LaborMinisterFoodOutputOfFarms.md |
| Status | written |
| Build order | 2 |
| Tracker | 592 |
| Rules | F33.13 |
| Arguments | stdcall ret 0x14; player:i32@[ebp+8] (player number 0 to 6); slot:ptr@[ebp+0xc] (the minister's slot in the player record; its byte + 0 is compared with the building's owning minister); list:ptr@[ebp+0x10] (an entry of the colony's territory list ring, 0x4b4d60 or the list the caller was given; walked once round); finished_potential:i32@[ebp+0x14] (potential flag of BarOutputsOfBuilding for finished buildings: 0 actual, 1 potential); unfinished_potential:i32@[ebp+0x18] (0 = actual output for unfinished buildings, not 0 = potential output) |
| Returns | i32@eax the sum of the food (bar kind 12) output of the minister's switched-on buildings on the list's territories (wraps at 32 bits) |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number: the player record passed on); list entries: + 0 (ptr territory), + 4 (ptr next entry); territory+0x154+32 x square:ptr building on each of the 36 squares (0 for none); slot + 0 (u8 minister number); building + 2 (u8 flags, 0x4 switched on), + 4 (i8 building type), + 0xe (u8 owning minister number), + 0x14 (u16 labor left, 0 when finished); local outputs array (five i32) filled by BarOutputsOfBuilding 0x429d62 |
| Writes | none |
| Random | none |
| Calls | 0x429d62 BarOutputsOfBuilding; 0x412e7a ComputerPlayerBuildingTypeBarIndexOfKind |
| Called by | 0x418f43 LaborMinisterBuildingsStaff; 0x41956e LaborMinisterScore; 0x41970e LaborMinisterFollowUp |
| Data | none |
| Tests |  |

## What it does

Over every square of the territories on the list ring, takes each switched-on building of the given minister, gets its five bar outputs from BarOutputsOfBuilding 0x429d62 (potential or actual: argument 4 decides for a finished building, argument 5 for one with labor left) and, when its type's default bars have a food bar (0x412e7a with kind 12), adds that bar's output to the total: the food output of the Labor minister's farms.

## How it is used

Arguments 4 and 5 by call site: the score 0x41956e (0x41960f) passes 1, 1 (full output, F33.13 .308724); the staffing 0x418f43 (0x418f6e, 0x41908e) passes 0, 0 (actual output); the follow-up 0x41970e passes 0, 1 (0x41977d, compared with half the need) and then 1, 1 and 1, 0 (0x41979f, 0x4197b1), whose results are compared to tell whether an unfinished farm is counted.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi ; 0x418a96-0x418a9e
ptr first_entry = argument 3     # the colony's territory list ring (entries: + 0 territory, + 4 next entry); kept at [ebp - 4] ; 0x418a9f-0x418aa2
i32 food_output = 0     # kept at [ebp - 0xc]                    ; 0x418aa5-0x418aa7
while argument 3 != first_entry     # argument 3 walks the ring; tested at the end of each pass; the first pass always runs ; 0x418b6b-0x418b71
    ptr territory = u32[argument 3 + 0]                          ; 0x418aaa-0x418aad
    i32 square = 0                                               ; 0x418aaf
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418b59-0x418b5c
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 for none (shift by 5 wraps) ; 0x418ab1-0x418ab6
        if building != 0                                         ; 0x418abd-0x418abf
            if u8[argument 2 + 0] == u8[building + 0xe]     # the minister slot's number is the building's owning minister ; 0x418ac5-0x418acd
                if (u8[building + 2] & 4) != 0     # switched on ; 0x418ad3-0x418ad7
                    # i32 outputs[5] is the local array at [ebp - 0x20]
                    if u16[building + 0x14] == 0     # finished (no labor left) ; 0x418ad9-0x418ade
                        BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, square, outputs, argument 4)     # player record; argument 4 is the potential flag for finished buildings ; 0x418ae0-0x418afc
                    else
                        if argument 5 != 0     # argument 5 is the potential flag for unfinished buildings ; 0x418afe-0x418b02
                            BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, square, outputs, 1)     # potential output ; 0x418b04-0x418b1f
                        else
                            BarOutputsOfBuilding 0x429d62(0x4ed50c + argument 1 * 0x25e, territory, square, outputs, 0)     # actual output ; 0x418b21-0x418b37
                        end
                    end
                    i32 bar = ComputerPlayerBuildingTypeBarIndexOfKind 0x412e7a(sx8(i8[building + 4]), 0xc)     # the type's default bar 0 to 4 of kind 12 (food), or -1; kept at [ebp - 8] ; 0x418b3c-0x418b48
                    if bar != -1     # inc gives 0 for -1        ; 0x418b4b-0x418b4c
                        food_output = food_output + outputs[bar]     # wraps ; 0x418b4e-0x418b55
                    end
                end
            end
        end
        square = square + 1                                      ; 0x418b58
    end
    argument 3 = u32[argument 3 + 4]     # next entry            ; 0x418b62-0x418b68
end
return food_output                                               ; 0x418b77
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x418b7a-0x418b80
```
