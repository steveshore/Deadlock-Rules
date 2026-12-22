# 0x43122f WorldMapViewTerritoryUnitIconsDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43122f |
| Name | WorldMapViewTerritoryUnitIconsDraw |
| Range | 0x43122f-0x4312cd 158 sha256:0ca224c0246401a6749309afbf11105dbe8cbcae1cb3a28ac67de8553caa5c94 |
| System | 13 |
| File | 13_interface/0x43122f_WorldMapViewTerritoryUnitIconsDraw.md |
| Status | written |
| Build order | 7 |
| Tracker | 1057 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x47a5c0:i32 five 32-bit zeros, the start values of the invader counts (copied to [ebp-0x14]); 0x47a5d4:i32 five 32-bit zeros, the start values of the defender counts (copied to [ebp-0x28]); 0x4d1e70:ptr selected unit (0 none); unit + 0x3c (ptr current territory); territory + 0x21 (u8 terrain, 0 ocean), + 0x75 (i8 index of the label cell in the cell list), + 0x80 (ptr cell list, 4 bytes per entry); cell + 0 (i8 column), + 1 (i8 row) |
| Writes | none |
| Random | none |
| Calls | 0x430f04 UnitCountsByStackCategoryInTerritory; 0x431074 WorldMapViewSeaUnitIconsDraw; 0x431159 WorldMapViewLandUnitIconsDraw; 0x430fb5 WorldMapViewSelectedUnitIconRedraw |
| Called by | 0x431c82 WorldMapViewTopDownDraw; 0x432dfc WorldMapViewIsometricDraw |
| Data | none |
| Tests |  |

## What it does

Draws the unit icons of one territory on the world map: it counts the units the local player sees there by side and stack category (0x430f04, both count arrays starting at 0), then draws them at the territory's label cell with the ocean routine 0x431074 (terrain 0) or the land routine 0x431159, and last draws the selected unit once more on top (0x430fb5) when its current territory (+0x3c) is this one.

## How it is used

Called for each territory in use (+0x7e not 0, +0x1d bit 0 clear) in units mode (0x47fa98 = 0), right after the territory's name 0x431c08: in the isometric pass 0x432dfc before the settlement marker and the building icons, in the top-down pass 0x431c82 after the building icons and the name.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x28; push ebx; push esi; push edi ; 0x43122f-0x431237
ptr territory = argument 1                                   ; 0x431238
i32 invaders[5] at [ebp - 0x14] = the five 32-bit values at 0x47a5c0 (all 0)     # rep movsd, 5 x 4 bytes ; 0x43123b-0x431248
i32 defenders[5] at [ebp - 0x28] = the five 32-bit values at 0x47a5d4 (all 0)     # rep movsd, 5 x 4 bytes ; 0x43124a-0x431257
i32 label_column = sx8(i8[u32[territory + sx8(i8[territory + 0x75]) * 4 + 0x80]])     # cell list entry + 0x75 (the label cell); cell + 0 column ; 0x431259-0x431264
i32 label_row = sx8(i8[u32[territory + sx8(i8[territory + 0x75]) * 4 + 0x80] + 1])     # the entry read again; cell + 1 row ; 0x431267-0x431272
UnitCountsByStackCategoryInTerritory 0x430f04(territory, address of invaders, address of defenders)     # adds one per unit shown; its result (the selected unit's place) is not used ; 0x431276-0x43127f
if u8[territory + 0x21] == 0     # terrain 0: an ocean territory ; 0x431284-0x431288
    WorldMapViewSeaUnitIconsDraw 0x431074(territory, label_column, label_row, address of invaders, address of defenders) ; 0x43128a-0x43129a
else
    WorldMapViewLandUnitIconsDraw 0x431159(territory, label_column, label_row, address of invaders, address of defenders) ; 0x43129c-0x4312a7
end
if u32[0x4d1e70] selected_unit != 0 and territory == u32[u32[0x4d1e70] + 0x3c]     # the selected unit's current territory is this one ; 0x4312ac-0x4312bd
    WorldMapViewSelectedUnitIconRedraw 0x430fb5()     # draws the selected unit again on top ; 0x4312bf
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x4312c4-0x4312ca
```
