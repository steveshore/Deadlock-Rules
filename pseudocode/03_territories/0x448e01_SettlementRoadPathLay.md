# 0x448e01 SettlementRoadPathLay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448e01 |
| Name | SettlementRoadPathLay |
| Range | 0x448e01-0x448edc 219 sha256:2696a955de9ec3f9572b9f4b8d5ede1a9efd4d4b57c3491abb20c7c70708914d |
| System | 3 |
| File | 03_territories/0x448e01_SettlementRoadPathLay.md |
| Status | written |
| Build order | 0 |
| Tracker | 1617 |
| Rules | W4 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); square:i32@[ebp+0xc] (0 to 35, the square the road starts from: the search's target) |
| Returns | none |
| Reads | 0x480a24:u8 road link bit by direction (low bytes of 4 values: 1, 2, 4, 8); 0x480a2c:u8 opposite road link bit by direction (low bytes of 4 values: 4, 8, 1, 2); 0x480a34:i16 column step by direction (4 values: 0, 1, 0, -1); 0x480a3c:i16 row step by direction (4 values: -1, 0, 1, 0); square records territory + 0x140 + 32 x square, square = 6 x row + column, 0 to 35: square + 0 (i8 column), +1 (i8 row), +0x10 (u8 road links), +0x12 (i16 path cost) |
| Writes | square +0x10:u8 road links (bits added to both squares of each step; square records territory + 0x140 + 32 x square, square = 6 x row + column, 0 to 35) |
| Random | none |
| Calls | none |
| Called by | 0x448edc SettlementRoadsRebuild |
| Data | none |
| Tests |  |

## What it does

Lays a settlement road from a square down the path costs left by 0x448dbe: while the current cost is not 0, it steps to the neighbor with the lowest cost below the current one (the first of equals in the order up, right, down, left), sets the direction's road link bit on the current square and the opposite bit on the neighbor, and stops after a step into a square that already had road links, at cost 0 (the start), or when no neighbor is cheaper.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx, esi       ; 0x448e01-0x448e08
ptr next = argument 1 + 0x140 + argument 2 * 32     # square record of the square the road starts from ; 0x448e09-0x448e17
ptr current = next                                               ; 0x448e1a
i32 cost = sx16(i16[next + 0x12])     # its path cost            ; 0x448e1d-0x448e24
while cost != 0     # tested first here (cost 0: the square is the start of the search) and again after each pass; stops on reaching the start square or a square with road ; 0x448e27-0x448e2b, 0x448eca-0x448ece
{
    i32 best_direction = -1                                      ; 0x448e31
    i32 direction = 0                                            ; 0x448e38
    while direction < 4 (signed)     # tested after each pass    ; 0x448e91-0x448e94
    {
        i32 column = sx8(i8[current + 0]) + sx16(i16[0x480a34 + direction * 2])     # square + 0 column, plus the column step ; 0x448e3a-0x448e45
        i32 row = sx8(i8[current + 1]) + sx16(i16[0x480a3c + direction * 2])     # square + 1 row, plus the row step ; 0x448e47-0x448e53
        if column >= 0 and row >= 0 and column < 6 and row < 6 (signed)     # on the 6 x 6 grid ; 0x448e55-0x448e65
        {
            ptr neighbor = argument 1 + 0x140 + (row * 6 + column) * 32     # its square record ; 0x448e67-0x448e74
            if sx16(i16[neighbor + 0x12]) < cost (signed)     # cheapest neighbor so far; the first of equals is kept ; 0x448e7a-0x448e81
            {
                cost = sx16(i16[neighbor + 0x12])               ; 0x448e83-0x448e87
                next = neighbor                                 ; 0x448e8a
                best_direction = direction                       ; 0x448e8d
            }
        }
        direction = direction + 1                                ; 0x448e90
    }
    if best_direction == -1, return     # no neighbor is cheaper ; 0x448e96-0x448e9a
    if u8[next + 0x10] != 0, cost = 0     # the next square already has road links: this is the last step ; 0x448e9c-0x448ea7
    u8[current + 0x10] = u8[current + 0x10] | u8[0x480a24 + best_direction * 2]     # road link bit of the direction (1, 2, 4, 8; low byte of a 16-bit table) ; 0x448eaa-0x448eb4
    u8[next + 0x10] = u8[next + 0x10] | u8[0x480a2c + best_direction * 2]     # the opposite bit on the next square (4, 8, 1, 2) ; 0x448eb7-0x448ec4
    current = next                                               ; 0x448ec7
}
frame pop esi, ebx; mov esp, ebp; pop ebp; ret 8                  ; 0x448ed4-0x448ed9
```
