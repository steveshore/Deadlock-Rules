# 0x418055 CommerceMinisterForecastFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418055 |
| Name | CommerceMinisterForecastFill |
| Range | 0x418055-0x4181ad 344 sha256:11870f4f1f66028dead7f2db3946e7bd929fa7b3e4dbadc819dc9e74fa29829c |
| System | 12 |
| File | 12_computer_players/0x418055_CommerceMinisterForecastFill.md |
| Status | written |
| Build order | 2 |
| Tracker | 578 |
| Rules | F33.12 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record, 0x4ed50c + 0x25e x player); list:ptr@[ebp+0xc] (first entry of the colony's circular territory list; the argument cell itself walks the list) |
| Returns | none |
| Reads | player+0xc:i32 credits; list entry + 0 (ptr territory record), + 4 (ptr next entry); territory+0x3a+4r:i32 stock of resource r (0 to 10); territory+0x154+32 x square:ptr building of square 0 to 35; building+4:i8 type (0 none); building+0xe:i8 owning minister slot (3 Commerce); 0x4979bc:i8 building table bar codes (table 0x4979a4 + 0x18, 40-byte records, 5 bytes); 0x476958:i32 resource each bar code counts as (18 entries, -1 none); 0x4b57d4:i32 Commerce stock sums (12 entries, to 0x4b5804); 0x4b5804:i32 Commerce forecast (12 entries, to 0x4b5834); 0x4b580c:i32 forecast entry 2 energy; 0x4b5830:i32 forecast entry 11 energy upkeep |
| Writes | 0x4b57d4:i32 Commerce stock sums by resource, 12 entries (cleared; entries 0 to 10 summed over the territories, then entry 0 = the player's credits; entry 11 stays 0); 0x4b5804:i32 Commerce forecast by resource, 12 entries (cleared, the Commerce buildings' potential output added, then stock sums 0 to 10 added; entry 11 energy upkeep); 0x4b580c:i32 forecast entry 2 energy (0x4b5804 + 8); 0x4b5830:i32 forecast entry 11 energy upkeep (0x4b5804 + 0x2c) |
| Random | none |
| Calls | 0x45f34c; 0x429d62 BarOutputsOfBuilding |
| Called by | 0x4181ad CommerceMinisterBuildingListChoose |
| Data | formula_tables.json#tables.bar_resource; buildings.csv |
| Tests |  |

## What it does

Fills the Commerce minister's forecast (spec F33.12): 0x4b57d4 gets the stocks summed over the colony's territories, with entry 0 then set to the player's credits; 0x4b5804 gets those stocks plus the potential output (0x429d62 with argument 5 = 1) of each bar of every building owned by slot 3 (Commerce), by the resource its type's bar code counts as (0x476958): energy once into entry 2 and (output x 9) / 10 (signed, toward zero, per bar) into entry 11 (upkeep); iron, endurium, steel and triidium bars x 2 into iron; any other bar with a resource x 4 into that resource.

## How it is used

Called by the Commerce choice 0x4181ad in the score step, which compares the forecast 0x4b5804 with the demand (0x41834b); the bar step 0x41844c reads the stock sums 0x4b57d4 (0x4185c2).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x418055-0x41805d
ptr list_start = argument 2     # first entry of the colony's territory list ring ; 0x41805e-0x418061
call 0x45f34c(0x4b57d4, 0, 0x30)     # memset: the 12 stock sums to 0 ; 0x418064-0x418072
call 0x45f34c(0x4b5804, 0, 0x30)     # memset: the 12 forecast amounts to 0 ; 0x418075-0x418083
while argument 2 != list_start     # argument 2 walks the ring; tested at the end of each pass; the first pass always runs ; 0x418177-0x41817d
    ptr territory = ptr[argument 2 + 0] ; 0x418086-0x41808b
    i32 resource = 0 ; 0x41808e
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41809f-0x4180a2
        i32[0x4b57d4 + resource * 4] = i32[0x4b57d4 + resource * 4] + i32[territory + 0x3a + resource * 4]     # territory stock of the resource ; 0x418090-0x418097
        resource = resource + 1 ; 0x41809e
    end
    i32 square = 0 ; 0x4180a4
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418165-0x418168
        ptr building = ptr[territory + 0x154 + square * 32] ; 0x4180a6-0x4180ae
        if building != 0 and i8[building + 4] != 0 and sx8(i8[building + 0xe]) == 3     # a building owned by minister slot 3, Commerce ; 0x4180b5-0x4180ce
            call 0x45f34c(address of i32 output[5] at [ebp - 0x1c], 0, 0x14)     # memset ; 0x4180d4-0x4180e1
            BarOutputsOfBuilding 0x429d62(argument 1, territory, square, address of output, 1)     # potential output of each bar ; 0x4180e4-0x4180f1
            i32 bar = 0 ; 0x4180f6
            while bar < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41815f-0x418162
                i32 bar_resource = i32[0x476958 + sx8(i8[0x4979bc + sx8(i8[building + 4]) * 40 + bar]) * 4]     # building table bar code of the type, then the resource it counts as ; 0x4180f8-0x41810a
                if bar_resource != -1 ; 0x418111-0x418114
                    if bar_resource == 2     # energy ; 0x418116-0x418119
                        i32[0x4b580c] = i32[0x4b580c] + output[bar]     # forecast energy, 1 turn ; 0x41811b-0x41811f
                        i32[0x4b5830] = i32[0x4b5830] + (output[bar] * 9) / 10     # forecast upkeep; product wraps, division signed, rounds toward zero, quotient kept ; 0x418125-0x41813a
                    else if bar_resource == 4     # iron (iron, endurium, steel and triidium bars) ; 0x41813c-0x41813f
                        i32[0x4b5804 + 4 * 4] = i32[0x4b5804 + 4 * 4] + output[bar] * 2     # 2 turns ; 0x418141-0x41814e
                    else
                        i32[0x4b5804 + bar_resource * 4] = i32[0x4b5804 + bar_resource * 4] + (output[bar] << 2)     # 4 turns; wraps ; 0x418150-0x418157
                    end
                end
                bar = bar + 1 ; 0x41815e
            end
        end
        square = square + 1 ; 0x418164
    end
    argument 2 = ptr[argument 2 + 4]     # next entry ; 0x41816e-0x418174
end
i32[0x4b57d4] = i32[argument 1 + 0xc]     # credits replace the summed territory 16-bit value + 0x3a ; 0x418183-0x418189
resource = 0 ; 0x41818e
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41819f-0x4181a2
    i32[0x4b5804 + resource * 4] = i32[0x4b5804 + resource * 4] + i32[0x4b57d4 + resource * 4] ; 0x418190-0x418197
    resource = resource + 1 ; 0x41819e
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4181a4-0x4181aa
```
