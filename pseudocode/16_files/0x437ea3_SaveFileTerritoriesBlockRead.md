# 0x437ea3 SaveFileTerritoriesBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437ea3 |
| Name | SaveFileTerritoriesBlockRead |
| Range | 0x437ea3-0x437ffe 347 sha256:69aea4f4b887d3be8082086d6b28e0854ca0fea0c5c24e1ebe2ddef9f7c9ec93 |
| System | 16 |
| File | 16_files/0x437ea3_SaveFileTerritoriesBlockRead.md |
| Status | written |
| Build order | 3 |
| Tracker | 1199 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when every territory was read, 0 when a ReadFile call failed (the routine stops at the first failure, before the unit fix-up) |
| Reads | 0x47fb68:i16 territory count; 0x47d44c:u32 size of the unsaved tail of a territory record (0xf6); the save file (through ReadFile); in each territory record read: + 0x76 (u32 defenders, saved unit number), + 0x7a (u32 invaders, saved unit number), + 0x7e (i8 cell count), + 0x80 + 4i (u32 saved cell x \| y << 16), + 0x140 + 32i + 0x14 (u32 saved building number of square i, 0 to 35); 0x56545e unit records, 560 of 0x5c bytes (the address is used as a number; 0x571d9e is their end): unit + 0x6 (u8 type, 0 = record free), + 0x38, + 0x3c, + 0x40 (u32 saved territory numbers); 0x4ee59e world cell records (the address is used as a number) |
| Writes | 0x4f241e territory records, 0x6ce bytes each, all 0x2fa20 bytes cleared (the address is used as a number; 0x4f2aec is territory record 1); territories 1 to the count, 0x6ce - 0xf6 = 0x5d8 bytes each from the file, then + 0x76 and + 0x7a set to the unit pointer (0x4454cd), + 0x80 + 4i set to the cell pointer 0x4ee59e + 0x190 x y + 10 x x, + 0x140 + 32i + 0x14 set to the building pointer (0x445487), each only when not 0; unit + 0x38, + 0x3c, + 0x40 set to 0x4f241e + number x 0x6ce when not 0, for the units in slots from 0 up to the first free record; a local u32 bytes read (not checked) |
| Random | none |
| Calls | 0x45f34c; 0x465827; 0x4454cd UnitFindByNumber; 0x445487 BuildingFindByNumber |
| Called by | 0x438579 SavedGameFileRead |
| Data | none |
| Tests |  |

## What it does

Reads block 11 of the save file (Appendix .512370): clears the whole territory array, reads territories 1 to the territory count (0x5d8 bytes each) and turns the saved numbers back into pointers (unit-list heads by 0x4454cd, square buildings by 0x445487, cells as 0x4ee59e + 0x190 x y + 10 x x). Then it turns the three territory numbers of each unit (+0x38, +0x3c, +0x40) into territory record pointers, walking the unit records from slot 0 and stopping at the first free one.

## How it is used

Called by the load 0x438579 after the units reader 0x437d05, so UnitFindByNumber finds the units already read and the units' territory numbers wait for this routine.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for bytes_read); push ebx; push esi; push edi ; 0x437ea3-0x437ea9
call 0x45f34c(0x4f241e, 0, 0x2fa20)     # C runtime fill: clears the whole territory array 0x4f241e (0x70 records of 0x6ce bytes, territory 0 included); the caller removes the 3 arguments ; 0x437eaa-0x437ebb
ptr territory = 0x4f2aec     # territory record 1 (0x4f241e + 0x6ce); territory 0 is not saved ; 0x437ebe
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # 0x47fb68 territory count: records 1 to the count; imul keeps the lower 32 bits; tested first (the jump goes to the test) ; 0x437ec3, 0x437f7d-0x437f92
{
    i32 ok = ReadFile 0x465827(argument 1, territory, 0x6ce - u32[0x47d44c], address of u32 bytes_read (local_0x4), 0)     # argument 1 = handle of the open save file; 0x47d44c holds 0xf6, the unsaved tail, so 0x5d8 bytes; bytes_read is not checked ; 0x437ec8-0x437ede
    if ok == 0                                               ; 0x437ee3-0x437ee5
    {
        return 0                                             ; 0x437ee7-0x437ee9
    }
    if u32[territory + 0x76] != 0     # defenders: the saved number of the list's first unit ; 0x437eee-0x437ef2
    {
        u32[territory + 0x76] = UnitFindByNumber 0x4454cd(u32[territory + 0x76])     # 0 when no unit has that number ; 0x437ef4-0x437efc
    }
    if u32[territory + 0x7a] != 0     # invaders: the saved number of the list's first unit ; 0x437eff-0x437f03
    {
        u32[territory + 0x7a] = UnitFindByNumber 0x4454cd(u32[territory + 0x7a])     ; 0x437f05-0x437f0d
    }
    i32 cell_index = 0                                       ; 0x437f10
    while cell_index < sx8(i8[territory + 0x7e]) (signed)     # cell count; tested first (the jump goes to the test) ; 0x437f12, 0x437f49-0x437f4f
    {
        u32 x = zx16(u16[territory + 0x80 + cell_index * 4])     # lower 16 bits of the saved x | y << 16 ; 0x437f14
        u32 y = zx16(trunc16(u32[territory + 0x80 + cell_index * 4] >> 16))     # shr is unsigned; the and dx, 0xffff changes nothing ; 0x437f1c-0x437f2b
        u32[territory + 0x80 + cell_index * 4] = y * 0x190 + x * 10 + 0x4ee59e     # 0x4ee59e world cell records, 10 bytes each, rows of 0x190 bytes; imul keeps the lower 32 bits; x * 10 is worked out as (x + x) + (x + x) * 4 ; 0x437f2e-0x437f41
        cell_index = cell_index + 1                          ; 0x437f48
    }
    i32 square = 0                                           ; 0x437f51
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437f72-0x437f75
    {
        ptr square_record = territory + 0x140 + square * 32     # settlement square ; 0x437f53-0x437f5a
        if u32[square_record + 0x14] != 0     # the saved building number ; 0x437f60-0x437f64
        {
            u32[square_record + 0x14] = BuildingFindByNumber 0x445487(u32[square_record + 0x14])     # 0 when no building has that number ; 0x437f66-0x437f6e
        }
        square = square + 1                                  ; 0x437f71
    }
    territory = territory + 0x6ce                            ; 0x437f77
}
# the units' territory numbers become pointers here (the units block 10 is read before this block)
ptr unit = 0x56545e     # unit records, 560 of 0x5c bytes ; 0x437f98
while unit < 0x571d9e (unsigned)     # end of the unit records; tested first (the jump goes to the test) ; 0x437f9d, 0x437fea-0x437fef
{
    if u8[unit + 0x6] == 0, break     # type 0: record free; the walk stops at the first free record (the units reader packs the saved units into slots 0 to count - 1) ; 0x437f9f-0x437fa3
    if u32[unit + 0x38] != 0     # start territory, saved as its number ; 0x437fa5-0x437fa9
    {
        u32[unit + 0x38] = u32[unit + 0x38] * 0x6ce + 0x4f241e     # territory record pointer; imul keeps the lower 32 bits ; 0x437fab-0x437fb8
    }
    if u32[unit + 0x3c] != 0     # territory whose list holds the unit ; 0x437fbb-0x437fbf
    {
        u32[unit + 0x3c] = u32[unit + 0x3c] * 0x6ce + 0x4f241e     ; 0x437fc1-0x437fce
    }
    if u32[unit + 0x40] != 0     # came-from territory ; 0x437fd1-0x437fd5
    {
        u32[unit + 0x40] = u32[unit + 0x40] * 0x6ce + 0x4f241e     ; 0x437fd7-0x437fe4
    }
    unit = unit + 0x5c                                       ; 0x437fe7
}
return 1                                                     ; 0x437ff1
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x437ff6-0x437ffb
```
