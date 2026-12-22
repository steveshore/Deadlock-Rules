# 0x437d05 SaveFileUnitsBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437d05 |
| Name | SaveFileUnitsBlockRead |
| Range | 0x437d05-0x437dbe 185 sha256:d90bf9dd1e5e4bea3990d117bb0ef328cdb6289ef62444479bc703bd8d873f5e |
| System | 16 |
| File | 16_files/0x437d05_SaveFileUnitsBlockRead.md |
| Status | written |
| Build order | 3 |
| Tracker | 1197 |
| Rules | Appendix Save file layout; M6 |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when both ReadFile calls succeeded, 0 when one failed (the records are cleared all the same) |
| Reads | the save file (through ReadFile: a 4-byte count, then count x 0x5c bytes in one read); unit + 0x48 + 4i (u32 cargo unit numbers, i 0 to 2), + 0x54 (u32 next unit number), + 0x58 (u32 previous unit number), for slots 0 to count - 1 |
| Writes | 0x56545e unit records, 560 of 0x5c bytes (the address is used as a number): all 51,520 bytes set to 0, then slots 0 to count - 1 filled from the file (the count is not checked against 560); unit + 0x48 + 4i, + 0x54 and + 0x58 turned back into pointers (UnitFindByNumber; 0 when no record has the number); unit + 0x44 (u32 destination) = 0; unit + 0x36 (u16 task force number) = 0; a local u32 count at [ebp-4]; a local u32 bytes read (not checked) |
| Random | none |
| Calls | 0x45f34c; 0x465827; 0x4454cd UnitFindByNumber |
| Called by | 0x438579 SavedGameFileRead |
| Data | none |
| Tests |  |

## What it does

Reads block 10 of the save file (Appendix .519609): clears all 560 unit records at 0x56545e, reads the 4-byte count and then count x 0x5c bytes in one read, so the records come back packed into slots 0 to count - 1; for each, turns the saved next, previous and cargo numbers (+ 0x54, + 0x58, + 0x48 + 4i) that are not 0 back into pointers with UnitFindByNumber 0x4454cd and sets the destination (+ 0x44) and task force number (+ 0x36) to 0 (M6). Returns 1, or 0 when either read fails; the territory numbers (+ 0x38, + 0x3c, + 0x40) are left as numbers for the territory reader 0x437ea3.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8 (room for count and bytes_read); push ebx; push esi; push edi ; 0x437d05-0x437d0d
u32 file = argument 1     # handle of the open save file ; 0x437d0e
ptr units = 0x56545e     # unit records, 560 of 0x5c bytes (the address is used as a number) ; 0x437d11
call 0x45f34c(units, 0, 0xc940)     # C runtime fill: all 560 records x 0x5c = 51,520 bytes set to 0; the caller removes the 3 arguments ; 0x437d16-0x437d23
i32 ok = ReadFile 0x465827(file, address of u32 count (local_0x4), 4, address of u32 bytes_read (local_0x8), 0)     # pushed 0, &bytes_read, 4, &count, file; bytes_read is not checked, and count has no value before this read ; 0x437d26-0x437d33
if ok != 0                                                   ; 0x437d38-0x437d3a
{
    ok = ReadFile 0x465827(file, units, count * 0x5c, address of bytes_read (local_0x8), 0)     # one read into slots 0 to count - 1; imul keeps the lower 32 bits; the count is not checked against 560 ; 0x437d3c-0x437d49
}
if ok == 0     # either read failed (the first one jumps straight to the return 0) ; 0x437d4e-0x437d50
{
    return 0                                                 ; 0x437d52-0x437d54
}
ptr unit = units                                             ; 0x437d56
while unit < units + count * 0x5c (unsigned)     # tested first (the jump goes to the test); imul keeps the lower 32 bits ; 0x437d58, 0x437da6-0x437dae
{
    if u32[unit + 0x54] != 0     # next unit, saved as its number ; 0x437d5a-0x437d5e
    {
        u32[unit + 0x54] = UnitFindByNumber 0x4454cd(u32[unit + 0x54])     # the first record with that number, or 0 ; 0x437d60-0x437d68
    }
    if u32[unit + 0x58] != 0     # previous unit, saved as its number ; 0x437d6b-0x437d6f
    {
        u32[unit + 0x58] = UnitFindByNumber 0x4454cd(u32[unit + 0x58])     # the first record with that number, or 0 ; 0x437d71-0x437d79
    }
    i32 cargo = 0     # held in ebx, which held the file handle (no longer needed) ; 0x437d7c
    while cargo < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437d93-0x437d96
    {
        if u32[unit + 0x48 + cargo * 4] != 0     # cargo unit, saved as its number ; 0x437d7e-0x437d83
        {
            u32[unit + 0x48 + cargo * 4] = UnitFindByNumber 0x4454cd(u32[unit + 0x48 + cargo * 4])     # the first record with that number, or 0 ; 0x437d85-0x437d8e
        }
        cargo = cargo + 1                                    ; 0x437d92
    }
    u32[unit + 0x44] = 0     # destination cleared (M6) ; 0x437d98-0x437d9a
    u16[unit + 0x36] = 0     # task force number cleared ; 0x437d9d
    unit = unit + 0x5c                                       ; 0x437da3
}
# the territory numbers at +0x38, +0x3c and +0x40 stay numbers here, and the territory reader 0x437ea3 turns them back into pointers
return 1                                                     ; 0x437db0
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x437db5-0x437dbb
```
