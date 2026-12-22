# 0x437dbe SaveFileTerritoriesBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437dbe |
| Name | SaveFileTerritoriesBlockWrite |
| Range | 0x437dbe-0x437ea3 229 sha256:c493a95d694a20e5e8c859fdc675f5d7274dfd1f2367c35fe008d75c2845f20a |
| System | 16 |
| File | 16_files/0x437dbe_SaveFileTerritoriesBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1198 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when every territory was written, 0 when a WriteFile call failed (the routine stops at the first failure) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e territory records, 0x6ce bytes each (the address is used as a number; records 1 to the count are copied whole); 0x47d44c:u32 size of the unsaved tail of a territory record (0xf6); in the copy: territory + 0x76 (u32 defenders, first unit pointer), + 0x7a (u32 invaders, first unit pointer), + 0x7e (i8 cell count), + 0x80 + 4i (u32 world cell pointers), + 0x140 + 32i + 0x14 (u32 building pointer of square i, 0 to 35); unit record + 0 (u16 unit number); building record + 0 (u16 building number); world cell + 0 (i8 x), + 1 (i8 y) |
| Writes | a local 0x6ce-byte copy of each territory record at [ebp-0x6d4] (the live records are not changed): + 0x76 and + 0x7a set to the unit's number, + 0x80 + 4i set to x \| y << 16, + 0x140 + 32i + 0x14 set to the building's number (each only when the pointer is not 0); the save file (through WriteFile: 0x6ce - 0xf6 = 0x5d8 bytes per territory); a local u32 bytes written (not checked) |
| Random | none |
| Calls | 0x45f2dc; 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | none |
| Tests |  |

## What it does

Writes block 11 of the save file (Appendix .512370): for each territory 1 to the territory count it copies the 0x6ce-byte record (C runtime copy 0x45f2dc), turns the pointers in the copy into numbers (the two unit-list heads +0x76 and +0x7a and each square's building pointer +0x154 + 32i into the 16-bit value at +0 of the record they point to; each cell pointer +0x80 + 4i into x | y << 16 from cell bytes +0 and +1), and writes the first 0x6ce - [0x47d44c] = 0x5d8 bytes of the copy. Returns 1, or 0 as soon as a WriteFile call returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x6d4 (room for copy and bytes_written); push ebx; push esi ; 0x437dbe-0x437dc8
ptr copy = address of local_0x6d4     # a 0x6ce-byte copy of one territory record (ebp - 0x6d4 to ebp - 0x6) ; 0x437dc9
i32 territory_number = 1     # territory 0 is not saved ; 0x437dcf
while territory_number <= sx16(i16[0x47fb68]) (signed)     # territory count; tested first (the jump goes to the test) ; 0x437dd4, 0x437e87-0x437e90
{
    call 0x45f2dc(copy, 0x4f241e + territory_number * 0x6ce, 0x6ce)     # C runtime copy of the territory record (0x4f241e territory records, 0x6ce bytes each); imul keeps the lower 32 bits; the caller removes the 3 arguments ; 0x437dd9-0x437df1
    if u32[copy + 0x76] != 0     # defenders: first unit of the territory's own list ; 0x437df4-0x437df8
    {
        u32[copy + 0x76] = zx16(u16[u32[copy + 0x76]])     # the unit's number (16-bit value +0 of the unit record) ; 0x437dfa-0x437e00
    }
    if u32[copy + 0x7a] != 0     # invaders: first unit of the invaders' list ; 0x437e03-0x437e07
    {
        u32[copy + 0x7a] = zx16(u16[u32[copy + 0x7a]])     # the unit's number ; 0x437e09-0x437e0f
    }
    i32 cell_index = 0                                       ; 0x437e12
    while cell_index < sx8(i8[copy + 0x7e]) (signed)     # cell count; tested first ; 0x437e14, 0x437e37-0x437e3d
    {
        ptr cell = u32[copy + 0x80 + cell_index * 4]     # world cell pointer ; 0x437e16
        u32[copy + 0x80 + cell_index * 4] = zx16(trunc16(sx8(i8[cell + 0]))) | (zx16(trunc16(sx8(i8[cell + 1]))) << 16)     # x | y << 16, each byte sign-extended to 16 bits ; 0x437e1d-0x437e2f
        cell_index = cell_index + 1                          ; 0x437e36
    }
    i32 square = 0                                           ; 0x437e3f
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437e5e-0x437e61
    {
        ptr square_record = copy + 0x140 + square * 32     # settlement square ; 0x437e41-0x437e4c
        if u32[square_record + 0x14] != 0     # building pointer ; 0x437e4e-0x437e52
        {
            u32[square_record + 0x14] = zx16(u16[u32[square_record + 0x14]])     # the building's number (16-bit value +0 of the building record) ; 0x437e54-0x437e5a
        }
        square = square + 1                                  ; 0x437e5d
    }
    i32 ok = WriteFile 0x465851(argument 1, copy, 0x6ce - u32[0x47d44c], address of u32 bytes_written (local_0x4), 0)     # argument 1 = handle of the open save file; 0x47d44c holds 0xf6, the unsaved tail, so 0x5d8 bytes; bytes_written is not checked ; 0x437e63-0x437e79
    if ok == 0                                               ; 0x437e7e-0x437e80
    {
        return 0                                             ; 0x437e82-0x437e84
    }
    territory_number = territory_number + 1                  ; 0x437e86
}
return 1                                                     ; 0x437e96
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4         ; 0x437e9b-0x437ea0
```
