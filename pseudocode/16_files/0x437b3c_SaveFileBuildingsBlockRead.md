# 0x437b3c SaveFileBuildingsBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437b3c |
| Name | SaveFileBuildingsBlockRead |
| Range | 0x437b3c-0x437be7 171 sha256:3b682fa11d7b2c923368f55a57f1a6fa55b57365d1428951fd983938566cd465 |
| System | 16 |
| File | 16_files/0x437b3c_SaveFileBuildingsBlockRead.md |
| Status | written |
| Build order | 3 |
| Tracker | 1195 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when both ReadFile calls succeeded, 0 when one failed (the records are cleared all the same) |
| Reads | the save file (through ReadFile: a 4-byte count, then count x 0x114 bytes in one read); building + 0x10c (u32 next building number), + 0x110 (u32 previous building number), for slots 0 to count - 1 |
| Writes | 0x521e3e building records, 1,000 of 0x114 bytes (the address is used as a number): all 276,000 bytes set to 0, then slots 0 to count - 1 filled from the file (the count is not checked against 1,000); building + 0x10c and + 0x110 turned back into pointers (BuildingFindByNumber; 0 when no record has the number); a local u32 count at [ebp-4]; a local u32 bytes read (not checked) |
| Random | none |
| Calls | 0x45f34c; 0x465827; 0x445487 BuildingFindByNumber |
| Called by | 0x438579 SavedGameFileRead |
| Data | none |
| Tests |  |

## What it does

Reads block 9 of the save file (Appendix .515059): clears all 1,000 building records at 0x521e3e, reads the 4-byte count and then count x 0x114 bytes in one read, so the records come back packed into slots 0 to count - 1, and turns each saved next and previous number (+ 0x10c, + 0x110) that is not 0 back into a pointer with BuildingFindByNumber 0x445487. Returns 1, or 0 when either read fails.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8 (room for count and bytes_read); push ebx; push esi ; 0x437b3c-0x437b43
u32 file = argument 1     # handle of the open save file ; 0x437b44
ptr buildings = 0x521e3e     # building records, 1,000 of 0x114 bytes (the address is used as a number) ; 0x437b47
call 0x45f34c(buildings, 0, 0x43620)     # C runtime fill: all 1,000 records x 0x114 = 276,000 bytes set to 0; the caller removes the 3 arguments ; 0x437b4c-0x437b59
i32 ok = ReadFile 0x465827(file, address of u32 count (local_0x4), 4, address of u32 bytes_read (local_0x8), 0)     # pushed 0, &bytes_read, 4, &count, file; bytes_read is not checked, and count has no value before this read ; 0x437b5c-0x437b69
if ok != 0                                                   ; 0x437b6e-0x437b70
{
    ok = ReadFile 0x465827(file, buildings, count * 0x114, address of bytes_read (local_0x8), 0)     # one read into slots 0 to count - 1; imul keeps the lower 32 bits; the count is not checked against 1,000 ; 0x437b72-0x437b82
}
if ok == 0     # either read failed (the first one jumps straight to the return 0) ; 0x437b87-0x437b89
{
    return 0                                                 ; 0x437b8b-0x437b8d
}
ptr building = buildings                                     ; 0x437b8f
while building < buildings + count * 0x114 (unsigned)     # tested first (the jump goes to the test); imul keeps the lower 32 bits ; 0x437b91, 0x437bcd-0x437bd8
{
    if u32[building + 0x10c] != 0     # next building, saved as its number ; 0x437b93-0x437b9a
    {
        u32[building + 0x10c] = BuildingFindByNumber 0x445487(u32[building + 0x10c])     # the first record with that number, or 0 ; 0x437b9c-0x437ba7
    }
    if u32[building + 0x110] != 0     # previous building, saved as its number ; 0x437bad-0x437bb4
    {
        u32[building + 0x110] = BuildingFindByNumber 0x445487(u32[building + 0x110])     # the first record with that number, or 0 ; 0x437bb6-0x437bc1
    }
    building = building + 0x114                              ; 0x437bc7
}
return 1                                                     ; 0x437bda
frame pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4     ; 0x437bdf-0x437be4
```
