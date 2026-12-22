# 0x448a1b WorldRoadDistanceSearch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448a1b |
| Name | WorldRoadDistanceSearch |
| Range | 0x448a1b-0x448b32 279 sha256:41ae547d5caa5bc5caae905d6c9487255017469cc7b8af9da4be54cd3b6cddb6 |
| System | 3 |
| File | 03_territories/0x448a1b_WorldRoadDistanceSearch.md |
| Status | written |
| Build order | 1 |
| Tracker | 1611 |
| Rules | W4 |
| Arguments | stdcall ret 0x10; start_x:i32@[ebp+8] (world cell x; overwritten by each cell taken from the queue); start_y:i32@[ebp+0xc] (world cell y; likewise); target_x:i32@[ebp+0x10] (world cell x of the far end); target_y:i32@[ebp+0x14] (world cell y of the far end) |
| Returns | none |
| Reads | world cell + 8 (i16 road distance, 0x4ee5a6; cells 0x4ee59e, 10 bytes each, 0x190 a row); 0x480a34:i16 step x by direction (4 values: 0, 1, 0, -1); 0x480a3c:i16 step y by direction (4 values: -1, 0, 1, 0) |
| Writes | 0x4ee5a6:u16 world cell + 8 road distance (0x7fff in rows and columns 0 to 39, then the found distances); 0x5751e4:i32 world road search queue tail (set to 0); 0x5751e0:i32 queue head (set to 0) |
| Random | none |
| Calls | 0x448901 WorldRoadSearchQueueAdd; 0x448993 WorldRoadCellIsPassable; 0x4489f7 WorldRoadCellStepCost; 0x44893e WorldRoadSearchQueueTake |
| Called by | 0x448b32 WorldMapRoadsToNeighborTerritoriesBuild |
| Data | none |
| Tests |  |

## What it does

Finds the cheapest world-map road distances from the start cell by a queue search: it sets the distance 16-bit value of a fixed 40 x 40 block of cells to 0x7FFF and the start's to 0, then for each cell taken from the queue (0x448901, 0x44893e) tries its 4 neighbors (up, right, down, left) that 0x448993 lets pass, at the cell's distance plus the neighbor's cost (0x4489f7), keeping and queueing a neighbor whose distance drops. A step that costs as much as the best cost found so far to the target is dropped, and the target's own distance 16-bit value is never written (it stays 0x7FFF), so 0x4487e4 traces back from it through its neighbors.

## How it is used

Called by 0x448b32 for each pair of neighboring settled territories of the local player, from one territory's marker cell to the other's, just before 0x4487e4 lays the road.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x448a1b-0x448a23
i32 best_to_target = 0x7fff                                      ; 0x448a24
i32 row = 0                                                      ; 0x448a2b
# repeat (the while at the end is tested after each pass): a fixed 40 x 40 block of cells, whatever the world size
    i32 column = 0                                               ; 0x448a2d
    # repeat: the while at the end of this block is tested after each pass
        u16[0x4ee5a6 + row * 0x190 + column * 10] = 0x7fff     # world cell + 8 road distance ; 0x448a2f-0x448a3c
        column = column + 1                                      ; 0x448a42
    while column < 40 (signed)                                   ; 0x448a43-0x448a46
    row = row + 1                                                ; 0x448a48
while row < 40 (signed)                                          ; 0x448a49-0x448a4c
i32[0x5751e4] = 0     # queue tail ; 0x448a4e-0x448a50
i32[0x5751e0] = 0     # queue head ; 0x448a55
u16[0x4ee5a6 + argument 2 * 0x190 + argument 1 * 10] = 0     # the start cell (argument 1 x, argument 2 y) ; 0x448a5a-0x448a6b
WorldRoadSearchQueueAdd 0x448901(argument 1, argument 2)         ; 0x448a71-0x448a77
go to take                                                       ; 0x448a7c
expand: i32 distance = sx16(i16[0x4ee5a6 + argument 2 * 0x190 + argument 1 * 10])     # arguments 1 and 2 now hold the taken cell ; 0x448a81-0x448a96
i32 direction = 0                                                ; 0x448a99
# repeat (the while at the end is tested after each pass): direction 0 up (0, -1), 1 right (+1, 0), 2 down (0, +1), 3 left (-1, 0)
    i32 next_x = sx16(i16[0x480a34 + direction * 2]) + argument 1 ; 0x448a9b-0x448aa3
    i32 next_y = sx16(i16[0x480a3c + direction * 2]) + argument 2 ; 0x448aa6-0x448aae
    if WorldRoadCellIsPassable 0x448993(next_x, next_y) != 0     ; 0x448ab1-0x448aba
        i32 next_distance = WorldRoadCellStepCost 0x4489f7(next_x, next_y) + distance ; 0x448abc-0x448ac3
        if next_distance < best_to_target (signed)     # paths as long as the best one found so far are dropped ; 0x448ac6-0x448ac9
            if next_x == argument 3 and next_y == argument 4     # the target: its own distance 16-bit value is never written ; 0x448acb-0x448ad3
                if next_distance < best_to_target (signed), best_to_target = next_distance     # the same test again ; 0x448ad5-0x448ada
                go to next_direction                             ; 0x448add
            end
            if next_distance < sx16(i16[0x4ee5a6 + next_y * 0x190 + next_x * 10]) (signed) ; 0x448adf-0x448af2
                u16[0x4ee5a6 + next_y * 0x190 + next_x * 10] = trunc16(next_distance) ; 0x448af4-0x448b04
                WorldRoadSearchQueueAdd 0x448901(next_x, next_y) ; 0x448b07-0x448b09
            end
        end
    end
    next_direction: direction = direction + 1                    ; 0x448b0e
while direction < 4 (signed)                                     ; 0x448b0f-0x448b12
take: if WorldRoadSearchQueueTake 0x44893e(address of argument 1, address of argument 2) != 0, go to expand     # writes the taken x, y over arguments 1 and 2 ; 0x448b14-0x448b23
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x10 ; 0x448b29-0x448b2f
```
