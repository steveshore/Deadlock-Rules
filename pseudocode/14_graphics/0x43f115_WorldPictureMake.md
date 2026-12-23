# 0x43f115 WorldPictureMake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f115 |
| Name | WorldPictureMake |
| Range | 0x43f115-0x43f2b9 420 sha256:ddaee14082da6cb2c58aaaed18ed159c0973152a892abc16c72c5266ffbca26f |
| System | 14 |
| File | 14_graphics/0x43f115_WorldPictureMake.md |
| Status | written |
| Build order | 10 |
| Tracker | 1342 |
| Rules | UI U4.6; F18.2 |
| Arguments | cdecl; none |
| Returns | none (eax is left as the last callee or SetDlgItemTextA returned it) |
| Reads | 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4a1718:ptr text 'Preparing Long Range Scan'; 0x4a171c:ptr text 'Out of Memory (RAM) Error'; 0x4a1720:ptr text 'Not enough Memory for world map...'; 0x4a1724:ptr text 'Scanning Terrain'; 0x4a1728:ptr text 'Detaching Colony Ship'; 0x4a172c:ptr text 'Colonists Descending Towards Planet'; 0x4d2d10:u32 progress box window (dialog 9850); 0x4dd918:u32 quit flag (set by Cancel in the progress box, or here when memory runs out; tested through ebx); 0x4dd87c:ptr world picture color map; 0x4dd880:ptr world picture height map; 0x4dd884:i32 world picture height in pixels; 0x4dd888:i32 world picture row width in pixels; 0x4dd88c:i32 world picture pixel count; 0x481adc frame record 0 of the 64 x 64 frame table of sprite group 014 (picture of the out-of-memory message, passed as an address) |
| Writes | 0x4dd884:i32 world picture height in pixels (world height x 32); 0x4dd888:i32 world picture row width in pixels (world width x 32); 0x4dd88c:i32 world picture pixel count; 0x4dd880:ptr world picture height map (2 bytes per pixel; 0 after an out-of-memory); 0x4dd87c:ptr world picture color map (1 byte per pixel; 0 after an out-of-memory); 0x4dd918:u32 quit flag (1 when a buffer cannot be had); 0x4dd910:ptr the packed world picture block, kept to be freed at program exit |
| Random | none |
| Calls | 0x465a55; 0x41f1a0 MemoryAllocationTableAllocate; 0x45a5fc MessageBoxShow; 0x41f260 MemoryAllocationTableFree; 0x43eba3 WorldCellGroundKindsSet; 0x45f34c; 0x43e296 WorldPictureHeightMapMake; 0x43ed8d WorldPictureSettlementPadsLevel; 0x43e9e9 WorldPictureLandAndSeaColorsSet; 0x43e0b1 WorldPictureGroundPatchesMake; 0x43ea14 WorldPictureShadesMake; 0x43e5b1 WorldPictureRiversMake; 0x43f039 WorldPictureHeightsPackToBytes |
| Called by | 0x438579 SavedGameFileRead; 0x439737 WorldBuild |
| Data | none |
| Tests |  |

## What it does

Makes the world picture: sets its size (32 x 32 pixels per world cell), takes a 'Height Map' buffer of 2 bytes and a 'Color Map' buffer of 1 byte per pixel (on failure shows the out-of-memory message, sets the quit flag and frees what it got), then runs the steps in order with the progress box texts: cell kinds 0x43eba3, height -1 and color 0 fills, height map 0x43e296, settlement pads 0x43ed8d, land and sea 0x43e9e9, ground patches 0x43e0b1, 'Scanning Terrain', shading 0x43ea14, 'Detaching Colony Ship', rivers 0x43e5b1, packing 0x43f039 and 'Colonists Descending Towards Planet'. Steps 2 to 6 and the packing are skipped once the quit flag is set; a flag set before 'Scanning Terrain' ends the routine there.

## How it is used

Called by the world build 0x439737 after the second generator is reseeded with world seed 2, and when a saved game is loaded whose world settings differ from those in memory (0x438579, test 0x438712-0x43871c), so the same seed gives the same picture (F18.2 .445891). Draw order (no draw sites of its own; all from the second generator 0x4636fc through its callees, in call order): WorldCellGroundKindsSet 0x43eba3 (one draw per plains or forest cell, then one per in-map cell of the 3 x 3 round each land territory's marker); 0x43e296 the height map pass (per cell, rows then columns, 4 draws per bump of the cell kind's bump count: x offset, y offset, peak entry, slope); 0x43ed8d and 0x43e9e9 draw nothing; 0x43e0b1 the ground patch pass (5 passes x rows x cells: one or two halving draws, then per patch x, y, a size draw when size / 2 is not 0, a percent draw when percent / 2 is not 0, and one draw per in-picture pixel of the patch square in 0x43dfe8); 0x43ea14 the shading pass (per pixel, rows top to bottom, each right to left: for band 0x38 one 1-in-6 draw and a second when it hits, then one draw for water or two for land in 0x43e88c, then one for band 0x20 with a shade over 2); 0x43e5b1 the rivers (one draw per pixel whose height is exactly 1, row by row); 0x43f039 draws nothing. A quit stops the draws inside the pass where it is seen (each pass tests every second cell row or every 16 pixel rows) and skips the passes after it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x43f115-0x43f118
ptr quit_flag = 0x4dd918     # u32[0x4dd918] quit flag: set by Cancel in the progress box, or below when memory runs out ; 0x43f119
SetDlgItemTextA 0x465a55(u32[0x4d2d10], 8, u32[0x4a1718])     # progress box window, its text line: 'Preparing Long Range Scan' ; 0x43f11e-0x43f12c
u32[0x4dd884] = sx8(i8[0x47fb6b]) << 5     # world picture height in pixels = world height in cells x 32 ; 0x43f131-0x43f13b
u32[0x4dd888] = sx8(i8[0x47fb6a]) << 5     # world picture row width in pixels = world width in cells x 32 ; 0x43f140-0x43f14a
u32[0x4dd88c] = lower32(u32[0x4dd888] * u32[0x4dd884])     # world picture pixel count; signed product, lower 32 bits kept ; 0x43f14f-0x43f15a
u32[0x4dd880] = MemoryAllocationTableAllocate 0x41f1a0("Height Map", u32[0x4dd88c] + u32[0x4dd88c])     # named buffer allocation (GlobalAlloc, filled with 0; 0 when it fails): 2 bytes per pixel ; 0x43f15f-0x43f171
u32[0x4dd87c] = MemoryAllocationTableAllocate 0x41f1a0("Color Map", u32[0x4dd88c])     # named buffer allocation: 1 byte per pixel ; 0x43f176-0x43f186
if u32[0x4dd87c] == 0 or u32[0x4dd880] == 0     # either buffer missing ; 0x43f18b-0x43f19b
    MessageBoxShow 0x45a5fc(u32[0x4a171c], u32[0x4a1720], 4, 0, 0x481adc)     # message dialog: 'Out of Memory (RAM) Error' / 'Not enough Memory for world map...', style 4 (dialog 0x28a2), picture frame record 0x481adc ; 0x43f19d-0x43f1b2
    u32[quit_flag] = 1                                           ; 0x43f1b7
    if u32[0x4dd87c] != 0                                        ; 0x43f1bd-0x43f1c4
        MemoryAllocationTableFree 0x41f260(u32[0x4dd87c])     # named buffer free (GlobalFree) ; 0x43f1c6-0x43f1cc
        u32[0x4dd87c] = 0                                        ; 0x43f1d1-0x43f1d3
    end
    if u32[0x4dd880] == 0, return     # jumps to the frame exit at 0x43f2b6 ; 0x43f1d8-0x43f1df
    MemoryAllocationTableFree 0x41f260(u32[0x4dd880])     # named buffer free (GlobalFree) ; 0x43f1e5-0x43f1eb
    u32[0x4dd880] = 0                                            ; 0x43f1f0-0x43f1f2
    frame pop ebx; pop ebp; ret                                  ; 0x43f1f7-0x43f1f9
end
WorldCellGroundKindsSet 0x43eba3()     # step 1: cell kinds; draws from the second generator ; 0x43f1fa
call 0x45f34c(u32[0x4dd880], -1, u32[0x4dd88c] + u32[0x4dd88c])     # C runtime memset: every height -1 (bytes 0xff) ; 0x43f1ff-0x43f214
call 0x45f34c(u32[0x4dd87c], 0, u32[0x4dd88c])     # C runtime memset: every color 0 ; 0x43f217-0x43f22a
if u32[quit_flag] == 0, WorldPictureHeightMapMake 0x43e296()     # step 2, height map pass: base height and random bumps per cell (bar 0-50%); draws ; 0x43f22d-0x43f232
if u32[quit_flag] == 0, WorldPictureSettlementPadsLevel 0x43ed8d()     # step 3 ; 0x43f237-0x43f23c
if u32[quit_flag] == 0, WorldPictureLandAndSeaColorsSet 0x43e9e9()     # step 4 ; 0x43f241-0x43f246
if u32[quit_flag] == 0, WorldPictureGroundPatchesMake 0x43e0b1()     # step 5, color map pass: five passes of round ground patches (bar 50-100%); draws ; 0x43f24b-0x43f250
if u32[quit_flag] != 0, return     # jumps to the frame exit at 0x43f2b6: no more texts, no rivers ; 0x43f255-0x43f258
SetDlgItemTextA 0x465a55(u32[0x4d2d10], 8, u32[0x4a1724])     # 'Scanning Terrain' ; 0x43f25a-0x43f268
if u32[quit_flag] == 0, WorldPictureShadesMake 0x43ea14()     # step 6, shading pass: shade and color band of every pixel; draws ; 0x43f26d-0x43f272
SetDlgItemTextA 0x465a55(u32[0x4d2d10], 8, u32[0x4a1728])     # 'Detaching Colony Ship' ; 0x43f277-0x43f285
WorldPictureRiversMake 0x43e5b1()     # step 7, rivers: climbing rivers from height-1 pixels; draws; called with no flag test, but it returns at its first quit check (row 0) when the flag is set ; 0x43f28a
if u32[quit_flag] != 0, return     # jumps to the frame exit at 0x43f2b6 ; 0x43f28f-0x43f292
WorldPictureHeightsPackToBytes 0x43f039()     # step 8 ; 0x43f294
u32[0x4dd910] = u32[0x4dd880]     # the packed block, kept to be freed at program exit ; 0x43f299-0x43f29e
SetDlgItemTextA 0x465a55(u32[0x4d2d10], 8, u32[0x4a172c])     # 'Colonists Descending Towards Planet' ; 0x43f2a3-0x43f2b1
frame pop ebx; pop ebp; ret                                      ; 0x43f2b6-0x43f2b8
```
