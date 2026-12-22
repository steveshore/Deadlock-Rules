# 0x4487e4 WorldRoadPathLayBack
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4487e4 |
| Name | WorldRoadPathLayBack |
| Range | 0x4487e4-0x448901 285 sha256:5c4ecbd0b43ccd1a9113c697485c0976f227978161f91640b261037052ecb13d |
| System | 3 |
| File | 03_territories/0x4487e4_WorldRoadPathLayBack.md |
| Status | written |
| Build order | 0 |
| Tracker | 1606 |
| Rules | W4 |
| Arguments | stdcall ret 0x10; start_x:i32@[ebp+8] (not read); start_y:i32@[ebp+0xc] (not read); far_x:i32@[ebp+0x10] (world cell x of the far end); far_y:i32@[ebp+0x14] (world cell y of the far end) |
| Returns | none |
| Reads | 0x4ee59e world cells (10 bytes each, 0x190 a row): cell + 0 (i8 x), + 1 (i8 y), + 2 (i16 territory number), + 6 (u8 road links), + 8 (i16 road distance); 0x480a34:i16 step x by direction (4 values: 0, 1, 0, -1); 0x480a3c:i16 step y by direction (4 values: -1, 0, 1, 0); 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x20, 0x6ce bytes each); 0x4dd920:i32 local player; 0x480a24:u8 road link toward the step by direction (4 values: 1, 2, 4, 8, low byte read); 0x480a2c:u8 road link back by direction (4 values: 4, 8, 1, 2, low byte read) |
| Writes | world cell + 6 (u8 road links, bits ORed in) of each cell on the path (cells 0x4ee59e) |
| Random | none |
| Calls | none |
| Called by | 0x448b32 WorldMapRoadsToNeighborTerritoriesBuild |
| Data | none |
| Tests |  |

## What it does

Lays a world-map road from the far end cell back toward the search start, using the road distances 0x448a1b left in world cell + 8: at each step it moves to the 4-neighbor (up, right, down, left; the first on a tie) of the local player's territories with the smallest distance below the current one, and ORs the matching link bits into the cell left (1, 2, 4, 8) and the cell entered (4, 8, 1, 2). It stops after entering a cell that already had road links, or on reaching distance 0 (the start); nothing is done when the far end's distance is 0.

## How it is used

Called by 0x448b32 right after 0x448a1b, with the same four arguments: the marker cells of two neighboring settled territories of the local player.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi ; 0x4487e4-0x4487eb
# world cells: 10 bytes each from 0x4ee59e, row y at 0x190 x y, cell x at 10 x x
ptr cell = 0x4ee59e + argument 4 * 0x190 + argument 3 * 10     # the far end (x = argument 3, y = argument 4); imul keeps the lower 32 bits ; 0x4487ec-0x448803
ptr previous_cell = cell                                         ; 0x448806-0x448809
i32 best_distance = sx16(i16[cell + 8])     # road distance of the far end ; 0x44880c-0x448813
i32 best_direction = 0     # set once, before the loop; not reset per step ; 0x448816-0x448818
if best_distance == 0, go to done     # the far end is the start ; 0x44881b-0x44881f
# repeat: the while at the end of this block is tested after each pass
    ptr current_cell = cell                                      ; 0x448825-0x448828
    i32 direction = 0                                            ; 0x44882b
    # repeat: the while at the end of this block is tested after each pass
        # direction 0 up (0, -1), 1 right (+1, 0), 2 down (0, +1), 3 left (-1, 0)
        i32 next_x = sx8(i8[current_cell + 0]) + sx16(i16[0x480a34 + direction * 2])     # cell x + step x ; 0x44882d-0x44883b
        i32 next_y = sx8(i8[current_cell + 1]) + sx16(i16[0x480a3c + direction * 2])     # cell y + step y ; 0x44883d-0x44884c
        ptr next_cell = 0x4ee59e + next_y * 0x190 + next_x * 10     # imul keeps the lower 32 bits ; 0x44884e-0x44885d
        if next_x < 0 (signed), go to skip                             ; 0x448863-0x448865
        if next_y < 0 (signed), go to skip                             ; 0x448867-0x448869
        if next_x >= sx8(i8[0x47fb6a]) (signed), go to skip     # world width ; 0x44886b-0x448874
        if next_y >= sx8(i8[0x47fb6b]) (signed), go to skip     # world height ; 0x448876-0x44887f
        i32 owner = sx8(i8[0x4f243e + sx16(i16[next_cell + 2]) * 0x6ce])     # owner (+ 0x20) of the cell's territory; index 0x367 x 2 ; 0x448881-0x44888b
        if owner != i32[0x4dd920], go to skip     # not the local player's ; 0x448893-0x448899
        if sx16(i16[next_cell + 8]) >= best_distance (signed), go to skip     # ties keep the earlier direction ; 0x44889b-0x4488a2
        best_distance = sx16(i16[next_cell + 8])                 ; 0x4488a4-0x4488a8
        cell = next_cell                                         ; 0x4488ab
        best_direction = direction                               ; 0x4488ae
        skip: direction = direction + 1                          ; 0x4488b1
    while direction < 4 (signed)                                 ; 0x4488b2-0x4488b5
    # cell is now the nearest neighbor toward the start, or still the same cell when none is nearer
    if u8[cell + 6] != 0, best_distance = 0     # it already has road: stop after this step ; 0x4488bb-0x4488c6
    u8[previous_cell + 6] = u8[previous_cell + 6] | u8[0x480a24 + best_direction * 2]     # link toward the step: 1 up, 2 right, 4 down, 8 left ; 0x4488c9-0x4488d6
    u8[cell + 6] = u8[cell + 6] | u8[0x480a2c + best_direction * 2]     # link back: 4, 8, 1, 2 ; 0x4488d9-0x4488e6
    previous_cell = cell                                         ; 0x4488e9-0x4488ec
while best_distance != 0     # distance 0 is the start ; 0x4488ef-0x4488f3
done: frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x4488f9-0x4488fe
```
