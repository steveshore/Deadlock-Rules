# 0x44b63f WorldMapViewSatelliteTerritoryMarkersDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b63f |
| Name | WorldMapViewSatelliteTerritoryMarkersDraw |
| Range | 0x44b63f-0x44b740 257 sha256:2206993ff643c34b0c0a2171679eddbba9d9985942545bcb734e2f1bda3612af |
| System | 13 |
| File | 13_interface/0x44b63f_WorldMapViewSatelliteTerritoryMarkersDraw.md |
| Status | written |
| Build order | 4 |
| Tracker | 1659 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0x14; territory:ptr@[ebp+8] (territory record); x:i32@[ebp+0xc] (the map's left edge on the current surface); y:i32@[ebp+0x10] (the map's top edge); scale:i32@[ebp+0x14] (pixels per cell); mode:i32@[ebp+0x18] (2 Combat Report picker, 3 the other pickers, else the Satellite Map) |
| Returns | none |
| Reads | 0x4ed50e:i8 player records + 2 race (606 bytes each, indexed); 0x479950:ptr frame list of sprite group 104 + race (12 bytes each, indexed); 0x481a5c:address frame records of the race markers, 16 bytes each; territory + 0x1a:i16 number; territory + 0x20:i8 owner; territory + 0x74:i8 marker cell; territory + 0x80:ptr cell list (indexed); world cell + 0:i8 column; world cell + 1:i8 row; frame record + 4:i16 width |
| Writes | none |
| Random | none |
| Calls | 0x42f6c7 BattleRecordOfTerritoryWatchableByPlayer; 0x44b5d8 WorldMapViewSatelliteMarkerReadAndDraw |
| Called by | 0x44b794 WorldMapViewSatellitePictureDraw |
| Data | sprite_groups.json#groups; sprite_groups.json#lists_without_group_entry |
| Tests |  |

## What it does

Draws a territory's race marker on an overview map at its marker cell, from the cell's middle, its last row just above the cell's lowest row but one. Mode 2 draws the race icon of each player with a battle there side by side, mode 3 the owner race's icon, any other mode the owner race's 13 x 11 marker.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x44b63f-0x44b647
i32 mode = argument 5                                        ; 0x44b648
i32 scale = argument 4     # pixels per cell                 ; 0x44b64b
ptr territory = argument 1                                   ; 0x44b64e
i32 owner_race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 606])     # player record + 2; in mode 2 an unowned territory (owner -1) reads a byte before the player records, and the value is not used ; 0x44b651-0x44b65b
i32 cell_column = sx8(i8[ptr[territory + sx8(i8[territory + 0x74]) * 4 + 0x80]])     # the marker cell's column ; 0x44b663-0x44b671
i32 cell_row = sx8(i8[ptr[territory + sx8(i8[territory + 0x74]) * 4 + 0x80] + 1])     # the marker cell's row ; 0x44b674-0x44b683
i32 left = cell_column * scale + argument 2 + scale / 2     # the division is signed and rounds toward zero ; 0x44b686-0x44b69a
i32 bottom = cell_row * scale + argument 3 + scale - 2     # the marker's rows end above this row ; 0x44b69d-0x44b6ab
if mode == 2     # the battles of the Combat Report picker   ; 0x44b6ae-0x44b6b1
    i32 player = 0                                           ; 0x44b6b3
    while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44b6f6-0x44b6f9
        if BattleRecordOfTerritoryWatchableByPlayer 0x42f6c7(sx16(i16[territory + 0x1a]), player) != 0     # territory number, player: a battle there that the player may watch ; 0x44b6b5-0x44b6c2
            i32 player_race = sx8(i8[0x4ed50e + player * 606])     # player record + 2 ; 0x44b6c4-0x44b6ca
            ptr race_icon = ptr[0x479950 + player_race * 12] + 0x140     # sprite group 104 + race, frame 20: the colony flag ; 0x44b6d2-0x44b6dc
            WorldMapViewSatelliteMarkerReadAndDraw 0x44b5d8(race_icon, left, bottom) ; 0x44b6e2-0x44b6e9
            left = left + sx16(i16[race_icon + 4])     # the icon's width: the next icon goes beside it ; 0x44b6ee-0x44b6f2
        end
        player = player + 1                                  ; 0x44b6f5
    end
    # then jumps to the frame exit                           ; 0x44b6fb
else if mode == 3     # the other territory pickers          ; 0x44b6fd-0x44b700
    ptr race_icon = ptr[0x479950 + owner_race * 12] + 0x140     # sprite group 104 + race, frame 20: the colony flag ; 0x44b702-0x44b70c
    WorldMapViewSatelliteMarkerReadAndDraw 0x44b5d8(race_icon, left, bottom)     # then jumps to the frame exit ; 0x44b712-0x44b71e
else
    ptr race_marker = 0x481a5c + owner_race * 16     # the 13 x 11 marker of the owner's race ; 0x44b720-0x44b725
    WorldMapViewSatelliteMarkerReadAndDraw 0x44b5d8(race_marker, left, bottom) ; 0x44b72b-0x44b732
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x44b737-0x44b73d
```
