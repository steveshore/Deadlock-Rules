# 0x43eba3 WorldCellGroundKindsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43eba3 |
| Name | WorldCellGroundKindsSet |
| Range | 0x43eba3-0x43ed8d 490 sha256:290315cd3276eb2e03a4dd2f18c165f010b8dcc58971eb70071634ab2d8b7d18 |
| System | 1 |
| File | 01_setup_world/0x43eba3_WorldCellGroundKindsSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 1338 |
| Rules | W4 + F18.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each (the address is used as a number): territory+0x21:i8 terrain (0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains), territory+0x74:i8 marker cell, an entry of the cell list (-1 none), territory+0x7e:i8 cell count, territory+0x80:ptr cell list (world cell addresses); cell+0:i8 column; cell+1:i8 row; cell+5:i8 ground kind; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x47f4cc:i32 center entry of the mountain roll table 0x47f4bc (3 x 3 percents, entry 0x47f4cc + 4 x (3 x offset x + offset y): 10 30 20 / 30 100 100 / 20 100 100 by offset x -1, 0, 1); 0x4ee5a3:i8 world cell + 5 ground kind (cells 0x4ee59e, 10 bytes each, rows of 0x190 bytes: cell (x, y) at 0x4ee59e + 0x190 x y + 10 x x) |
| Writes | cell+5:u8 ground kind of each cell in a territory's cell list (0 ocean, 1 swamp, 2 forest, 3 plains, 4 the variant kind, 5 mountains); 0x4ee5a3:u8 world cell + 5 ground kind (mountain cells near a marker cell set to 4) |
| Random | second generator xN @0x43ec25,0x43ec4c,0x43ed1a loop |
| Calls | 0x4636fc SecondGeneratorNext |
| Called by | 0x43f115 WorldPictureMake |
| Data | none |
| Tests | T3-0x43eba3-01 |

## What it does

Gives every world cell of every territory its ground kind (world cell byte +5) from the territory's terrain: ocean 0, swamp 1, mountains 5, forest 2 (4 on a 1-in-8 roll), plains 3 (4 on a 1-in-16 roll). Then, for each land territory with a marker cell (+0x74), each mountain cell of the 3 x 3 around the marker becomes 4 when a roll of 0 to 99 is below the table 0x47f4bc entry for its place, and the marker cell itself becomes 3.

## How it is used

The world picture step 0x43f115 calls it first, after the second generator has been seeded with world seed 2 (F18.2). Draw order (all its draws are its own, SecondGeneratorNext 0x4636fc; it calls nothing else): pass 1 goes through territories 0 to the territory count inclusive and, in each, through its cell list in order, drawing once for each cell of a plains territory (draw mod 16, at 0x43ec25) or a forest territory (draw mod 8, at 0x43ec4c), none for ocean, swamp or mountains; pass 2 goes through the territories again and, for each land territory whose marker is not -1, draws once (mod 100, at 0x43ed1a) for every cell of the 3 x 3 around the marker that lies inside the map, rows y - 1 to y + 1 outer and columns x - 1 to x + 1 inner, whatever the cell's kind and the marker cell included.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x43eba3-0x43ebab
# Pass 1: every cell of every territory's cell list gets its ground kind (world cell byte +5) from the territory's terrain
i32 territory_number = 0                                        ; 0x43ebac-0x43ebae
while territory_number <= sx16(i16[0x47fb68]) (signed)     # 0x47fb68 territory count; tested first (jumps to the test); runs territory 0 through the count itself, one record past the last ; 0x43ebb1, 0x43ec8a-0x43ec94
    ptr territory = 0x4f241e + territory_number * 0x6ce     # territory records; signed product, lower 32 bits kept ; 0x43ebb6-0x43ebbd
    i32 cell_index = 0                                          ; 0x43ebc3
    while cell_index < sx8(i8[territory + 0x7e]) (signed)     # cell count of the territory; tested first (jumps to the test) ; 0x43ebc5, 0x43ec7b-0x43ec81
        ptr cell = u32[territory + 0x80 + cell_index * 4]     # world cell of the territory's cell list; kept in the local at [ebp-8] ; 0x43ebca-0x43ebd4
        i32 kind_is_zero = 1 if sx8(i8[cell + 5]) == 0 else 0     # cmp 1, sbb, neg: 1 only for an unsigned value below 1 ; 0x43ebd7-0x43ebe0
        if kind_is_zero == 4, go to next_cell     # never taken: the value is 0 or 1 ; 0x43ebe2-0x43ebe5
        i32 terrain = sx8(i8[territory + 0x21])     # territory terrain ; 0x43ebeb
        if terrain > 4 (unsigned), go to next_cell     # a negative terrain is above 4 unsigned ; 0x43ebef-0x43ebf2
        switch terrain through jump table 0x43ebff     # cases from d.sh func ; 0x43ebf8
            case 0: u8[cell + 5] = 0     # ocean                    ; 0x43ec13-0x43ec1a
            case 1: u32 draw = SecondGeneratorNext 0x4636fc()     # plains: 3, or 4 on a 1-in-16 roll ; 0x43ec25
                i32 roll = draw & 0x8000000f     # signed remainder of draw by 16 ; 0x43ec2a
                if roll < 0 (signed), roll = ((roll - 1) | 0xfffffff0) + 1     # sign fix-up of the remainder; never taken, the draw is 0 to 2,147,483,647 ; 0x43ec2f-0x43ec35
                if roll == 0                                    ; 0x43ec36-0x43ec38
                    u8[cell + 5] = 4                            ; 0x43ec3a-0x43ec41
                else
                    u8[cell + 5] = 3                            ; 0x43ec43-0x43ec4a
                end
            case 2: u32 draw = SecondGeneratorNext 0x4636fc()     # forest: 2, or 4 on a 1-in-8 roll ; 0x43ec4c
                i32 roll = draw & 0x80000007     # signed remainder of draw by 8 ; 0x43ec51
                if roll < 0 (signed), roll = ((roll - 1) | 0xfffffff8) + 1     # sign fix-up of the remainder; never taken ; 0x43ec56-0x43ec5c
                if roll == 0                                    ; 0x43ec5d-0x43ec5f
                    u8[cell + 5] = 4                            ; 0x43ec61-0x43ec68
                else
                    u8[cell + 5] = 2                            ; 0x43ec6a-0x43ec71
                end
            case 3: u8[cell + 5] = 1     # swamp; falls through to next_cell ; 0x43ec73-0x43ec76
            case 4: u8[cell + 5] = 5     # mountains                ; 0x43ec1c-0x43ec23
        end
        # table 0x43ebff, 20 bytes (jump)
        next_cell: cell_index = cell_index + 1                  ; 0x43ec7a
    end
    territory_number = territory_number + 1                     ; 0x43ec87
end
# Pass 2: around each land territory's marker cell, mountain cells may become kind 4; then the marker cell becomes 3
territory_number = 0                                            ; 0x43ec9a-0x43ec9c
while territory_number <= sx16(i16[0x47fb68]) (signed)     # territory count; tested first (jumps to the test); again territory 0 through the count itself ; 0x43ec9f, 0x43ed76-0x43ed80
    territory = 0x4f241e + territory_number * 0x6ce             ; 0x43eca4-0x43ecab
    if u8[territory + 0x21] == 0, go to next_territory     # ocean ; 0x43ecb1-0x43ecb5
    if sx8(i8[territory + 0x74]) + 1 == 0, go to next_territory     # no marker cell (-1) ; 0x43ecbb-0x43ecc0
    cell = u32[territory + 0x80 + sx8(i8[territory + 0x74]) * 4]     # the marker cell: entry +0x74 of the cell list ; 0x43ecc6-0x43ecd4
    i32 center_x = sx8(i8[cell + 0])     # column ; 0x43ecd7-0x43ecda
    i32 center_y = sx8(i8[cell + 1])     # row ; 0x43ecdd-0x43ece4
    i32 offset_y = -1                                           ; 0x43ece7
    while offset_y < 2 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43ed66-0x43ed6a
        i32 y = center_y + offset_y                             ; 0x43ecee-0x43ecf1
        i32 offset_x = -1     # held in ebx; the territory address is not needed again ; 0x43ecf4
        while offset_x < 2 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43ed5e-0x43ed61
            i32 x = center_x + offset_x                         ; 0x43ecf7-0x43ecfa
            if x < 0 (signed), go to next_offset                ; 0x43ecfc-0x43ecfe
            if y < 0 (signed), go to next_offset                ; 0x43ed00-0x43ed02
            if x >= sx8(i8[0x47fb6a]) (signed), go to next_offset     # world width in cells ; 0x43ed04-0x43ed0d
            if y >= sx8(i8[0x47fb6b]) (signed), go to next_offset     # world height in cells ; 0x43ed0f-0x43ed18
            u32 draw = SecondGeneratorNext 0x4636fc()     # drawn for every cell of the 3 x 3 inside the map, the marker cell too, before its kind is looked at ; 0x43ed1a
            i32 percent_roll = draw % 100     # signed division, rounds toward zero; remainder kept, 0 to 99 ; 0x43ed1f-0x43ed25
            if percent_roll >= i32[0x47f4cc + (offset_x * 3 + offset_y) * 4] (signed), go to next_offset     # mountain roll table 0x47f4bc, center entry 0x47f4cc ; 0x43ed27-0x43ed34
            if sx8(i8[0x4ee5a3 + y * 0x190 + x * 10]) != 5, go to next_offset     # world cell (x, y) byte +5 ground kind: not mountains ; 0x43ed36-0x43ed4a
            u8[0x4ee5a3 + y * 0x190 + x * 10] = 4                ; 0x43ed4c-0x43ed59
            next_offset: offset_x = offset_x + 1                ; 0x43ed5d
        end
        offset_y = offset_y + 1                                 ; 0x43ed63
    end
    u8[cell + 5] = 3     # the marker cell becomes kind 3 (plains) ; 0x43ed6c-0x43ed6f
    next_territory: territory_number = territory_number + 1     ; 0x43ed73
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     ; 0x43ed86-0x43ed8c
```
