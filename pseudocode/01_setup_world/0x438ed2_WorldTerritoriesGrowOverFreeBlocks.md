# 0x438ed2 WorldTerritoriesGrowOverFreeBlocks
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438ed2 |
| Name | WorldTerritoriesGrowOverFreeBlocks |
| Range | 0x438ed2-0x439194 706 sha256:79c84d03f7f95e506e472328e30dd4ebef69d4388830f4a0c2d37d972785e02b |
| System | 1 |
| File | 01_setup_world/0x438ed2_WorldTerritoriesGrowOverFreeBlocks.md |
| Status | written |
| Build order | 4 |
| Tracker | 1219 |
| Rules | F18.2 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x47fb68:i16 territory count; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:u16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x; 0xffff = free); 0x4f249c:i8 territory record + 0x7e block count (territory records 0x4f241e + 0x6ce x number) |
| Writes | 0x47fb68:u16 territory count (plus 1 each time the last territory reaches 48 blocks in the leftover pass); 0x4ee5a0:u16 world cell + 2 territory number of each block that joins a territory; 0x4f249c:u8 territory record + 0x7e block count (plus 1 per block joined; the last territory's set to 0 at the start of the leftover pass, and each new territory's set to 0) |
| Random | second generator xN @0x438f02,0x438f1b,0x438f44,0x43901b loop |
| Calls | 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x4636fc SecondGeneratorNext; 0x438dbe WorldGrowthNeighborTerritory; 0x438e61 WorldSweepNeighborTerritory |
| Called by | 0x439737 WorldBuild |
| Data | none |
| Tests | T3-0x438ed2-01 |

## What it does

Grows the seeded territories over the free blocks (spec F18.2 .446789, .447331) in three passes: width x height random tries, each drawing a block that, when free, joins the first neighbor territory that accepts it (0x438dbe), the four directions tried in turn from a random start; then up to 20 row-by-row sweeps where each free block joins the first neighbor territory below 48 blocks (0x438e61), ending after a sweep that met no free block; and, only when the 20th sweep still met a free block, a leftover pass that sets the last territory's block count to 0 and gives it every free block row by row, adding a new territory (count + 1) each time that count is 48. A quit request (0x438944) ends it early: checked once per try, once per sweep and once per row of the leftover pass.

## How it is used

Draw order (second generator, 0x4636fc): pass 1, per try, the column (0x438f02, only when the width is not 0), then the row (0x438f1b, only when the height is not 0), then, only when that block is free, the start direction (0x438f44, draw mod 4), then for each direction tried, in turn, the one draw of 0x438dbe (0x438e29, made only when the neighbor's territory has more than 28 blocks) before the next direction is tried; pass 2, one start direction draw (0x43901b) per free block met, row by row, and 0x438e61 draws nothing; the leftover pass draws nothing. Called by the world build 0x439737 after the seed rectangles (0x438ca2) and before the terrain step 0x439469.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x438ed2-0x438eda
# Pass 1, random growth: width x height tries, each draws a block; a free block joins the first neighbor territory that accepts it
i32 pass_number = 0     # local_0x10: the try count in pass 1, the sweep count in pass 2 ; 0x438edb-0x438edd
i32 no_free_block_met = 0     # local_0xc; pass 1 never sets it to 1, so only the try count ends pass 1 ; 0x438ee0-0x438ee2
while sx8(i8[0x47fb6a]) * sx8(i8[0x47fb6b]) > pass_number (signed; lower 32 bits of the product) and no_free_block_met == 0     # tested at the top; entered through the jump at 0x438ee5 ; 0x438ee5, 0x438fae-0x438fc7
    if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, return     # quit asked: jumps to the frame exit ; 0x438eea-0x438ef1
    i32 width = sx8(i8[0x47fb6a])     # world width in cells ; 0x438ef7
    # i32 x: the column of the drawn block, set below
    if width != 0                                            ; 0x438efe-0x438f00
        u32 x_draw = SecondGeneratorNext 0x4636fc()          ; 0x438f02
        x = x_draw % width     # signed idiv, remainder kept; the draw is 0 to 2,147,483,647, so x is 0 to width - 1 ; 0x438f07-0x438f0c
    else
        x = 0     # no draw                                  ; 0x438f0e
    end
    i32 height = sx8(i8[0x47fb6b])     # world height in cells ; 0x438f10
    # i32 y: the row of the drawn block, set below
    if height != 0                                           ; 0x438f17-0x438f19
        u32 y_draw = SecondGeneratorNext 0x4636fc()          ; 0x438f1b
        y = y_draw % height     # signed idiv, remainder kept; 0 to height - 1 ; 0x438f20-0x438f23
    else
        y = 0     # no draw                                  ; 0x438f25
    end
    # y is kept in local_0x4                                 ; 0x438f27
    if u16[0x4ee5a0 + y * 400 + x * 10] == 0xffff     # world cell + 2 territory number; 0xffff = the block is free ; 0x438f2a-0x438f3d
        no_free_block_met = 0                                ; 0x438f3f-0x438f41
        u32 direction_draw = SecondGeneratorNext 0x4636fc()  ; 0x438f44
        i32 start_direction = direction_draw % 4     # signed remainder, written as and 0x80000003 with a sign fix; the draw is never negative, so 0 to 3 ; 0x438f49-0x438f55
        i32 turn = 0                                         ; 0x438f58
        while turn < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x438f7e-0x438f81
            i32 direction = (start_direction + turn) % 4     # signed remainder, 0 to 3 (0 up, 1 down, 2 right, 3 left) ; 0x438f5a-0x438f6a
            i16 territory = trunc16(WorldGrowthNeighborTerritory 0x438dbe(x, y, direction))     # draws once when that territory has more than 28 blocks ; 0x438f6b-0x438f75
            if territory != -1, leave the loop               ; 0x438f77-0x438f7b
            turn = turn + 1                                  ; 0x438f7d
        end
        if territory != -1                                   ; 0x438f83-0x438f87
            u16[0x4ee5a0 + y * 400 + x * 10] = territory     ; 0x438f89-0x438f97
            u8[0x4f249c + sx16(territory) * 0x6ce] = trunc8(u8[0x4f249c + sx16(territory) * 0x6ce] + 1)     # territory record + 0x7e block count ; 0x438f9b-0x438fa4
        end
    end
    pass_number = pass_number + 1                            ; 0x438fab
end
# Pass 2, sweeps: up to 20 sweeps row by row; each free block joins the first neighbor territory below 48 blocks; a sweep that meets no free block ends the pass
pass_number = 0                                              ; 0x438fcd-0x438fcf
no_free_block_met = 0                                        ; 0x438fd2-0x438fd4
while pass_number < 20 (signed) and no_free_block_met == 0     # tested at the top; entered through the jump at 0x438fd7 ; 0x438fd7, 0x4390a8-0x4390b2
    if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, return     # quit asked: jumps to the frame exit ; 0x438fdc-0x438fe3
    no_free_block_met = 1                                    ; 0x438fe9
    i32 row = 0     # local_0x4                              ; 0x438ff0-0x438ff2
    while row < sx8(i8[0x47fb6b]) (signed)     # tested at the top; entered through the jump at 0x438ff5 ; 0x438ff5, 0x439095-0x43909f
        i32 column = 0                                       ; 0x438ffa
        while column < sx8(i8[0x47fb6a]) (signed)     # tested at the top; entered through the jump at 0x438ffc ; 0x438ffc, 0x439083-0x43908c
            if u16[0x4ee5a0 + row * 400 + column * 10] == 0xffff     # the block is free ; 0x439001-0x439014
                no_free_block_met = 0                        ; 0x439016-0x439018
                u32 sweep_direction_draw = SecondGeneratorNext 0x4636fc() ; 0x43901b
                start_direction = sweep_direction_draw % 4     # signed remainder, 0 to 3 ; 0x439020-0x43902c
                turn = 0                                     ; 0x43902f
                while turn < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x439055-0x439058
                    direction = (start_direction + turn) % 4     # signed remainder, 0 to 3 ; 0x439031-0x439041
                    territory = trunc16(WorldSweepNeighborTerritory 0x438e61(column, row, direction))     # draws nothing ; 0x439042-0x43904c
                    if territory != -1, leave the loop       ; 0x43904e-0x439052
                    turn = turn + 1                          ; 0x439054
                end
                if territory != -1                           ; 0x43905a-0x43905e
                    u16[0x4ee5a0 + row * 400 + column * 10] = territory ; 0x439060-0x43906e
                    u8[0x4f249c + sx16(territory) * 0x6ce] = trunc8(u8[0x4f249c + sx16(territory) * 0x6ce] + 1)     # block count ; 0x439072-0x43907b
                end
            end
            column = column + 1                              ; 0x439082
        end
        row = row + 1                                        ; 0x439092
    end
    pass_number = pass_number + 1                            ; 0x4390a5
end
if no_free_block_met != 0, return     # the last sweep met no free block: jumps to the frame exit ; 0x4390b8-0x4390bc
# Pass 3, leftovers: the 20th sweep met a free block (it may have placed every one); the last territory's block count restarts at 0 and it takes every free block, a new territory starting at each 48
u8[0x4f249c + sx16(i16[0x47fb68]) * 0x6ce] = 0     # 0x47fb68 territory count; block count of territory number count ; 0x4390c2-0x4390cf
row = 0                                                      ; 0x4390d7-0x4390d9
while row < sx8(i8[0x47fb6b]) (signed)     # tested at the top; entered through the jump at 0x4390dc ; 0x4390dc, 0x43917d-0x439187
    if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, return     # quit asked, checked once per row: jumps to the frame exit ; 0x4390e1-0x4390e8
    column = 0                                               ; 0x4390ee
    while column < sx8(i8[0x47fb6a]) (signed)     # tested at the top; entered through the jump at 0x4390f0 ; 0x4390f0, 0x43916b-0x439174
        if u16[0x4ee5a0 + row * 400 + column * 10] == 0xffff     # the block is free ; 0x4390f2-0x439105
            if sx8(i8[0x4f249c + sx16(i16[0x47fb68]) * 0x6ce]) == 48     # the last territory is full ; 0x439107-0x43911f
                u16[0x47fb68] = trunc16(u16[0x47fb68] + 1)     # a new territory; no upper limit is checked ; 0x439121
                u8[0x4f249c + sx16(i16[0x47fb68]) * 0x6ce] = 0     # its block count starts at 0 ; 0x439128-0x439135
            end
            u16[0x4ee5a0 + row * 400 + column * 10] = u16[0x47fb68] ; 0x43913d-0x439152
            u8[0x4f249c + sx16(i16[0x47fb68]) * 0x6ce] = trunc8(u8[0x4f249c + sx16(i16[0x47fb68]) * 0x6ce] + 1) ; 0x439156-0x439163
        end
        column = column + 1                                  ; 0x43916a
    end
    row = row + 1                                            ; 0x43917a
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x43918d-0x439193
```
