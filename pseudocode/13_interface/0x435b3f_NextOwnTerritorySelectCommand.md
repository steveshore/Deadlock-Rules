# 0x435b3f NextOwnTerritorySelectCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435b3f |
| Name | NextOwnTerritorySelectCommand |
| Range | 0x435b3f-0x435bea 171 sha256:6791b42adf5297a37315d10c654435e90d7eb65067760acd71e68a223ddca079 |
| System | 13 |
| File | 13_interface/0x435b3f_NextOwnTerritorySelectCommand.md |
| Status | written |
| Build order | 14 |
| Tracker | 1141 |
| Rules | F37.1 + F37.12 |
| Arguments | cdecl; none |
| Returns | i32@eax 0 always (the command switch 0x444b09 does not read it) |
| Reads | 0x478014:i32 selected (current) territory number; 0x499c20:u32 tutorial flag (not 0 while the tutorial runs); 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x47fb68:i16 territory count; 0x4dd920:u32 local player; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory + 0x20 (i8 owner, -1 none), + 0x80 (ptr cell list entry 0, the first listed world cell; cell + 0 i8 column, + 1 i8 row) |
| Writes | none directly; in the world view through 0x43532a the view origin (0x478018, 0x47801c or 0x47a70c, 0x47a710), the selected territory 0x478014 and the territory flags + 0x1c; in the settlement view through 0x435117 the selected territory 0x478014 and the territory flags + 0x1c, and through 0x425069 the settlement view set-up of 0x44b0d5 (among it the shown territory 0x577f7c) |
| Random | none |
| Calls | 0x43532a WorldMapViewCenterOnTerritoryAtCell; 0x435117 SelectedTerritorySet; 0x425069 SettlementViewShowTerritoryAtWorldCell |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Unless the tutorial runs (0x499c20 not 0) or the view is the battle view (0x47fa9c = 2), finds the next territory after the current one (0x478014) in number order, 1 to the territory count 0x47fb68 and then back to 1, whose owner byte (+ 0x20, read signed) is the local player 0x4dd920; the world view centers on its first listed cell (0x43532a), the settlement view selects it (0x435117(number, 1)) and shows its settlement (0x425069 at its first listed cell). When the search comes back to the current territory nothing is done; it returns 0.

## How it is used

Command 630 (key N, Map: Next Territory) of the main window's command switch 0x444b09 (case at 0x44508e); the switch does not read the result. Paired with 0x435bea (P), which searches backwards. In the settlement view the territory is selected and redrawn twice (0x435117 here, then again inside 0x425069, whose seen-level test always passes for an own territory, level 4). Draw order (first generator, all through callees; this routine has no draw site), only when an own territory is found: in the world view the redraw of 0x43532a (0x435117 > MapAreaRedraw 0x425168), which in the isometric view can reach the music tick 0x44f5a3 (at most one draw, only when a track ends during the drawing) and in the top-down view draws nothing; in the settlement view first the redraw of 0x435117 (0x425168 in the settlement view: for each road traffic mover of 0x44ac60 its speed 0x451ee5 then its first way 0x451dea, then one draw per random script entry of 0x421ac3(1)), then the draws of 0x425069 in its order (0x44b0d5: the picture 0x44aed7, the moving sprites 0x44ac60, the ambience 0x44f431 only when the shown territory changed; then its own call of 0x435117, whose redraw makes the same draws as the first).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x435b3f-0x435b43
ptr territories = 0x4f241e     # territory records, 0x6ce bytes each; territory n at + 0x6ce x n ; 0x435b44
i32 current_number = i32[0x478014] selected_territory     # the current territory ; 0x435b49
if u32[0x499c20] tutorial_flag != 0, go to done     # the tutorial runs: nothing is done ; 0x435b4f-0x435b56
if u32[0x47fa9c] view == 2, go to done     # battle view: nothing is done ; 0x435b5c-0x435b63
# first number tried: the one after the current one; this wrap test is current > count, so from current = count the first number tried is count + 1
if current_number > sx16(i16[0x47fb68]) territory_count (signed) ; 0x435b65-0x435b6e
    i32 number = 1                                               ; 0x435b70-0x435b75
else
    number = current_number + 1                                  ; 0x435b77
end
while number != current_number     # tested before the first pass and at the end of each pass; the current territory itself is never tried ; 0x435b7a-0x435b7c, 0x435be0-0x435be2
    i32 owner = sx8(i8[territories + number * 0x6ce + 0x20])     # territory + 0x20 owner (-1 none); number x 0x367 x 2, signed, lower 32 bits kept ; 0x435b7e-0x435b84
    if owner == u32[0x4dd920] local_player                       ; 0x435b89-0x435b8f
        ptr territory = number * 0x6ce + territories     # signed, lower 32 bits kept ; 0x435b91-0x435b97
        ptr first_cell = u32[territory + 0x80]     # cell list entry 0, the territory's first listed world cell ; 0x435b99
        i32 first_column = sx8(i8[first_cell])     # cell + 0 column ; 0x435b9f
        first_cell = u32[territory + 0x80]     # read again      ; 0x435ba2
        i32 first_row = sx8(i8[first_cell + 0x1])     # cell + 1 row ; 0x435ba8
        if u32[0x47fa9c] view == 0     # world view          ; 0x435bac-0x435bb3
            WorldMapViewCenterOnTerritoryAtCell 0x43532a(first_column, first_row)     # centers on the territory and selects it with a redraw ; 0x435bb5-0x435bb7
            go to done                                           ; 0x435bbc
        else
            SelectedTerritorySet 0x435117(number, 1)     # settlement view: select it, redraw always ; 0x435bbe-0x435bc1
            SettlementViewShowTerritoryAtWorldCell 0x425069(first_column, first_row)     # shows its settlement and selects it again ; 0x435bc6-0x435bc8
            go to done                                           ; 0x435bcd
        end
    end
    number = number + 1                                          ; 0x435bcf
    if number > sx16(i16[0x47fb68]) territory_count (signed)     # past the count: wrap to 1 ; 0x435bd0-0x435bd9
        number = 1                                               ; 0x435bdb
    end
end
done: return 0     # also when no other territory of the local colony is found: no message, no redraw ; 0x435be4
frame pop esi; pop ebx; pop ebp; ret                             ; 0x435be6-0x435be9
```
