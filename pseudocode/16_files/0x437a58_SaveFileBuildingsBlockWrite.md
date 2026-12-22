# 0x437a58 SaveFileBuildingsBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437a58 |
| Name | SaveFileBuildingsBlockWrite |
| Range | 0x437a58-0x437b3c 228 sha256:5f4d04fc911463baa1a9041aa40234d20ce21bb14a6f779d09dedfc6f7c2961c |
| System | 16 |
| File | 16_files/0x437a58_SaveFileBuildingsBlockWrite.md |
| Status | written |
| Build order | 2 |
| Tracker | 1194 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when the count and every record in use were written, 0 when a WriteFile call failed (the routine stops at the first failure) |
| Reads | 0x521e3e building records, 1,000 of 0x114 bytes (the address is used as a number; records with type byte + 4 not 0 are copied whole); building + 0 (u16 building number), + 4 (u8 type, not 0 while in use), + 0x10c (u32 next building pointer), + 0x110 (u32 previous building pointer); the building pointed to + 0 (u16 building number); 0x47d464 text 'Found a building with GlobalID = 0' (passed to the debug log line 0x430287) |
| Writes | a local u32 count of records in use at [ebp-4]; a local 0x114-byte copy of each record in use at [ebp-0x11c] (the live records are not changed): + 0x10c and + 0x110 set to the number of the building they point to (each only when the pointer is not 0); the save file (through WriteFile: the 4-byte count, then 0x114 bytes per record in use, in array order); a local u32 bytes written (not checked); DEBUG.TXT (through 0x430287, one line per record in use whose number is 0) |
| Random | none |
| Calls | 0x465851; 0x430287 DebugLogMessageWrite; 0x45f2dc |
| Called by | 0x43846e SavedGameFileWrite |
| Data | none |
| Tests |  |

## What it does

Writes block 9 of the save file (Appendix .515059): counts the building records in use (type byte + 4 not 0) of the 1,000 at 0x521e3e and writes that count as 4 bytes, then for each record in use in array order writes a 0x114-byte copy whose next and previous pointers (+ 0x10c, + 0x110) are replaced by the number (16-bit value + 0) of the building they point to. Returns 1, or 0 as soon as a WriteFile call returns 0; a record in use whose number is 0 only adds a DEBUG.TXT line.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x11c (room for the record copy, bytes_written and count); push ebx; push esi; push edi ; 0x437a58-0x437a63
u32 file = argument 1     # handle of the open save file ; 0x437a64
ptr buildings = 0x521e3e     # building records, 1,000 of 0x114 bytes (the address is used as a number) ; 0x437a67
u32 count = 0     # local_0x4: the number of records in use ; 0x437a6c-0x437a6e
i32 slot = 0                                                 ; 0x437a71
while slot < 1000 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437a81-0x437a87
{
    if u8[buildings + slot * 0x114 + 4] != 0     # type: the record is in use; written slot * 0x45 * 4, imul keeps the lower 32 bits ; 0x437a73-0x437a7b
    {
        count = count + 1                                    ; 0x437a7d
    }
    slot = slot + 1                                          ; 0x437a80
}
i32 ok = WriteFile 0x465851(file, address of count (local_0x4), 4, address of u32 bytes_written (local_0x8), 0)     # pushed 0, &bytes_written, 4, &count, file; bytes_written is not checked ; 0x437a89-0x437a96
if ok == 0                                                   ; 0x437a9b-0x437a9d
{
    return 0                                                 ; 0x437a9f-0x437aa1
}
slot = 0                                                     ; 0x437aa6
while slot < 1000 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437b22-0x437b28
{
    if u8[buildings + slot * 0x114 + 4] != 0     # type: the record is in use; imul keeps the lower 32 bits ; 0x437aa8-0x437ab0
    {
        if u16[buildings + slot * 0x114 + 0] == 0     # building number ; 0x437ab2-0x437aba
        {
            DebugLogMessageWrite 0x430287(0x47d464)     # debug log line 'Found a building with GlobalID = 0' (DEBUG.TXT); stdcall, it removes its argument; the record is written all the same ; 0x437abc-0x437ac1
        }
        ptr record = buildings + slot * 0x114     # imul keeps the lower 32 bits ; 0x437acb-0x437ad1
        ptr copy = address of local_0x11c     # a 0x114-byte copy of the record (ebp - 0x11c to ebp - 0x8) ; 0x437ad4
        call 0x45f2dc(copy, record, 0x114)     # C runtime copy; pushed 0x114, record, copy; the caller removes the 3 arguments ; 0x437ac6, 0x437ad3, 0x437ada-0x437ae0
        if u32[copy + 0x10c] != 0     # next building pointer (local_0x10) ; 0x437ae3-0x437ae7
        {
            u32[copy + 0x10c] = zx16(u16[u32[copy + 0x10c]])     # the number (16-bit value +0) of the building it points to ; 0x437ae9-0x437aef
        }
        if u32[copy + 0x110] != 0     # previous building pointer (local_0xc) ; 0x437af2-0x437af6
        {
            u32[copy + 0x110] = zx16(u16[u32[copy + 0x110]])     # the number (16-bit value +0) of the building it points to ; 0x437af8-0x437afe
        }
        ok = WriteFile 0x465851(file, copy, 0x114, address of bytes_written (local_0x8), 0)     # pushed 0, &bytes_written, 0x114, copy, file; bytes_written is not checked ; 0x437b01-0x437b14
        if ok == 0                                           ; 0x437b19-0x437b1b
        {
            return 0                                         ; 0x437b1d-0x437b1f
        }
    }
    slot = slot + 1                                          ; 0x437b21
}
return 1                                                     ; 0x437b2e
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x437b33-0x437b39
```
