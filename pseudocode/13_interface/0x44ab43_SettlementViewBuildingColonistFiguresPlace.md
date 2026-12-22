# 0x44ab43 SettlementViewBuildingColonistFiguresPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ab43 |
| Name | SettlementViewBuildingColonistFiguresPlace |
| Range | 0x44ab43-0x44ac60 285 sha256:44277b87646c42985f9636496bca0dc3421b2f843958b9c1bf962b3d79deb80b |
| System | 13 |
| File | 13_interface/0x44ab43_SettlementViewBuildingColonistFiguresPlace.md |
| Status | written |
| Build order | 2 |
| Tracker | 1646 |
| Rules | P5 |
| Arguments | stdcall ret 0x14; building:ptr@[ebp+8] (building record); depth:i32@[ebp+0xc] (depth of the first figure, one less for each figure made; the caller passes place x 100 + 99, plus 100 for a 2 x 2 building); x:i32@[ebp+0x10] (square picture x + 50); y:i32@[ebp+0x14] (square picture y + 46); unhappy:i32@[ebp+0x18] (unhappy figures still to place in the territory; 0 for a building that is not Housing) |
| Returns | i32@eax the number of unhappy figures placed on this building: the smaller of the unhappy argument and the free room (worker limit less workers), 0 when there is no free room; counted even where no sprite slot was free |
| Reads | 0x577f7c:ptr territory of the settlement view; territory+0x20:i8 owner (-1 none); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4; 2 = 2 x 2 squares); building+0x4:i8 type; building+0x18:i8 workers (colonists at home for Housing) |
| Writes | none (the sprites made, through the callees) |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding; 0x421790 SpriteCreateFromGroup; 0x4213ef SpriteDepthSetAndMoveInList; 0x4218ad SpriteStateSetAndScriptRestart |
| Called by | 0x44ac60 SettlementViewSpritesCreate |
| Data | buildings.csv; races.csv; sprite_groups.json |
| Tests |  |

## What it does

Places the colonist figures of one building in the settlement view (spec P5): first one figure per worker (+0x18) in the first animation, then up to the free room (worker limit less workers) unhappy figures in the second animation, each a sprite of group 86 + the territory owner's race (race 1, Cyth, when the territory has no owner). Figures stand five to a row, figure i at x + 6 x (i mod 5) - 6 x (i / 5), y - 3 x (i mod 5) - 3 x (i / 5), shifted by 50 across and 25 down on a 2 x 2 building, with depths counting down by one from the depth given; it returns the number of unhappy figures it took.

## How it is used

0x44ac60 places the figures of every square's building in drawing order; only a Housing-family building (family 13) is offered the territory's unhappy colonists, and the count returned is taken off what is left for the next Housing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x44ab43-0x44ab4b
ptr building = argument 1                                    ; 0x44ab4c
ptr territory = u32[0x577f7c]     # territory of the settlement view ; 0x44ab4f
i32 race = sx8(i8[territory + 0x20])     # owner             ; 0x44ab55
if race + 1 == 0     # owner -1: no owner                    ; 0x44ab59-0x44ab5a
    race = 1     # Cyth                                      ; 0x44ab5c-0x44ab61
else
    i32 owner = sx8(i8[territory + 0x20])                    ; 0x44ab63
    race = sx8(i8[0x4ed50e + owner * 0x25e])     # player record + 2 race; 0x12f x 2 ; 0x44ab67-0x44ab6d
end
i32 sprite_group = race + 0x56     # groups 086 to 092, one per race ; 0x44ab75-0x44ab7a
i32 type = sx8(i8[building + 0x4])                           ; 0x44ab7d
if sx8(i8[0x4979ad + type * 40]) == 2     # building table byte 9 size: 2 x 2 ; 0x44ab81-0x44ab8f
    argument 3 = argument 3 + 0x32     # x + 50              ; 0x44ab91
    argument 4 = argument 4 + 0x19     # y + 25              ; 0x44ab95
end
i32 workers = sx8(i8[building + 0x18])                       ; 0x44ab99-0x44ab9d
i32 limit = WorkerLimitOfBuilding 0x4280c8(building)         ; 0x44aba0-0x44aba1
i32 unhappy_shown = 0                                        ; 0x44aba6-0x44aba8
if limit > workers (signed)                                  ; 0x44abab-0x44abae
    i32 free_room = limit - workers                          ; 0x44abb0-0x44abb3
    # the smaller of the unhappy count offered and the free room (signed); equal picks free_room
    if argument 5 < free_room (signed)                       ; 0x44abb6-0x44abbc
        ptr pick = address of argument 5                     ; 0x44abbe-0x44abc1
    else
        pick = address of free_room                          ; 0x44abc3
    end
    unhappy_shown = i32[pick]                                ; 0x44abc6-0x44abc8
end
i32 index = 0                                                ; 0x44abcb
while index < workers + unhappy_shown (signed)     # tested first: the code jumps to the test ; 0x44abcd, 0x44ac46-0x44ac4e
    i32 column = index mod 5     # signed remainder, index is 0 or more ; 0x44abcf-0x44abd9
    i32 row = index / 5     # signed, rounds toward zero      ; 0x44abdb-0x44abe3
    i32 figure_x = argument 3 + column * 6 - row * 6         ; 0x44abe5-0x44abf8
    i32 figure_y = argument 4 - column * 3 - row * 3         ; 0x44abfb-0x44ac06
    ptr sprite = SpriteCreateFromGroup 0x421790(sprite_group, figure_x, figure_y, 0) ; 0x44ac08-0x44ac11
    if sprite != 0     # no free sprite slot: the figure is skipped and the depth is not stepped ; 0x44ac16-0x44ac1a
        i32 depth = argument 2                               ; 0x44ac1c
        argument 2 = argument 2 - 1     # each figure one less deep than the one before ; 0x44ac1f
        SpriteDepthSetAndMoveInList 0x4213ef(sprite, depth)  ; 0x44ac23-0x44ac25
        if index >= workers (signed)                         ; 0x44ac2a-0x44ac2d
            SpriteStateSetAndScriptRestart 0x4218ad(sprite, 1, 1)     # unhappy: second animation ; 0x44ac2f-0x44ac39
        else
            SpriteStateSetAndScriptRestart 0x4218ad(sprite, 0, 1)     # worker or happy colonist: first animation ; 0x44ac3b-0x44ac40
        end
    end
    index = index + 1                                        ; 0x44ac45
end
return unhappy_shown                                         ; 0x44ac54
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x44ac57-0x44ac5d
```
