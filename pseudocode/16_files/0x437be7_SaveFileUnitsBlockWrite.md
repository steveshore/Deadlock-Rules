# 0x437be7 SaveFileUnitsBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437be7 |
| Name | SaveFileUnitsBlockWrite |
| Range | 0x437be7-0x437d05 286 sha256:c8632564facc87a2e7d205c829c2af17bda671b62762a1ffbe0fc4d3ead32df2 |
| System | 16 |
| File | 16_files/0x437be7_SaveFileUnitsBlockWrite.md |
| Status | written |
| Build order | 2 |
| Tracker | 1196 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when the count and every record in use were written, 0 when a WriteFile call failed (the routine stops at the first failure) |
| Reads | 0x56545e unit records, 560 of 0x5c bytes (the address is used as a number; records with type byte + 6 not 0 are copied whole); unit + 0 (u16 unit number), + 6 (u8 type, not 0 while in use), + 0x38 (u32 start-of-turn territory pointer), + 0x3c (u32 territory pointer), + 0x40 (u32 came-from territory pointer), + 0x48 + 4i (u32 cargo unit pointers, i 0 to 2), + 0x54 (u32 next unit pointer), + 0x58 (u32 previous unit pointer); the territory pointed to + 0x1a (i16 territory number, read sign-extended); the unit pointed to + 0 (u16 unit number); 0x47d487 text 'Found an army with GlobalID = 0' (passed to the debug log line 0x430287) |
| Writes | a local u32 count of records in use at [ebp-4]; a local 0x5c-byte copy of each record in use at [ebp-0x64] (the live records are not changed): + 0x38, + 0x3c and + 0x40 set to the territory's number, + 0x48 + 4i, + 0x54 and + 0x58 set to the unit's number (each only when the pointer is not 0; + 0x44 destination kept as a raw address); the save file (through WriteFile: the 4-byte count, then 0x5c bytes per record in use, in array order); a local u32 bytes written (not checked); DEBUG.TXT (through 0x430287, one line per record in use whose number is 0) |
| Random | none |
| Calls | 0x465851; 0x430287 DebugLogMessageWrite; 0x45f2dc |
| Called by | 0x43846e SavedGameFileWrite |
| Data | none |
| Tests |  |

## What it does

Writes block 10 of the save file (Appendix .519609): counts the unit records in use (type byte + 6 not 0) of the 560 at 0x56545e and writes that count as 4 bytes, then for each record in use in array order writes a 0x5c-byte copy whose three territory pointers (+ 0x38, + 0x3c, + 0x40) are replaced by the territory's number (16-bit value + 0x1a) and whose list and cargo pointers (+ 0x54, + 0x58, + 0x48 + 4i) by the unit's number (16-bit value + 0); the destination (+ 0x44) stays a raw address. Returns 1, or 0 as soon as a WriteFile call returns 0; a record in use whose number is 0 only adds a DEBUG.TXT line.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x64 (room for the record copy, bytes_written and count); push ebx; push esi; push edi ; 0x437be7-0x437bef
ptr copy = address of local_0x64     # a 0x5c-byte copy of one unit record (ebp - 0x64 to ebp - 0x8) ; 0x437bf0
ptr units = 0x56545e     # unit records, 560 of 0x5c bytes (the address is used as a number) ; 0x437bf3
u32 count = 0     # local_0x4: the number of records in use ; 0x437bf8-0x437bfa
i32 slot = 0                                                 ; 0x437bfd
while slot < 560 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437c0d-0x437c13
{
    if u8[units + slot * 0x5c + 6] != 0     # type: the record is in use; written slot * 0x17 * 4, imul keeps the lower 32 bits ; 0x437bff-0x437c07
    {
        count = count + 1                                    ; 0x437c09
    }
    slot = slot + 1                                          ; 0x437c0c
}
i32 ok = WriteFile 0x465851(argument 1, address of count (local_0x4), 4, address of u32 bytes_written (local_0x8), 0)     # argument 1 = handle of the open save file; pushed 0, &bytes_written, 4, &count, argument 1; bytes_written is not checked ; 0x437c15-0x437c24
if ok == 0                                                   ; 0x437c29-0x437c2b
{
    return 0                                                 ; 0x437c2d-0x437c2f
}
slot = 0                                                     ; 0x437c34
while slot < 560 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437ceb-0x437cf1
{
    if u8[units + slot * 0x5c + 6] != 0     # type: the record is in use; imul keeps the lower 32 bits ; 0x437c36-0x437c3e
    {
        if u16[units + slot * 0x5c + 0] == 0     # unit number ; 0x437c44-0x437c4c
        {
            DebugLogMessageWrite 0x430287(0x47d487)     # debug log line 'Found an army with GlobalID = 0' (DEBUG.TXT); stdcall, it removes its argument; the record is written all the same ; 0x437c4e-0x437c53
        }
        call 0x45f2dc(copy, units + slot * 0x5c, 0x5c)     # C runtime copy of the record; imul keeps the lower 32 bits; the caller removes the 3 arguments ; 0x437c58-0x437c66
        if u32[copy + 0x38] != 0     # start-of-turn territory pointer ; 0x437c69-0x437c6d
        {
            u32[copy + 0x38] = sx16(i16[u32[copy + 0x38] + 0x1a])     # the territory's number, sign-extended ; 0x437c6f-0x437c76
        }
        if u32[copy + 0x3c] != 0     # territory pointer (where the unit is) ; 0x437c79-0x437c7d
        {
            u32[copy + 0x3c] = sx16(i16[u32[copy + 0x3c] + 0x1a])     # the territory's number, sign-extended ; 0x437c7f-0x437c86
        }
        if u32[copy + 0x40] != 0     # came-from territory pointer ; 0x437c89-0x437c8d
        {
            u32[copy + 0x40] = sx16(i16[u32[copy + 0x40] + 0x1a])     # the territory's number, sign-extended ; 0x437c8f-0x437c96
        }
        if u32[copy + 0x54] != 0     # next unit pointer ; 0x437c99-0x437c9d
        {
            u32[copy + 0x54] = zx16(u16[u32[copy + 0x54]])     # the number (16-bit value +0) of the unit it points to ; 0x437c9f-0x437ca5
        }
        if u32[copy + 0x58] != 0     # previous unit pointer ; 0x437ca8-0x437cac
        {
            u32[copy + 0x58] = zx16(u16[u32[copy + 0x58]])     # the number (16-bit value +0) of the unit it points to ; 0x437cae-0x437cb4
        }
        i32 cargo = 0                                        ; 0x437cb7
        while cargo < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437ccc-0x437ccf
        {
            if u32[copy + 0x48 + cargo * 4] != 0     # cargo unit pointer ; 0x437cb9-0x437cbe
            {
                u32[copy + 0x48 + cargo * 4] = zx16(u16[u32[copy + 0x48 + cargo * 4]])     # the number (16-bit value +0) of the unit it points to ; 0x437cc0-0x437cc7
            }
            cargo = cargo + 1                                ; 0x437ccb
        }
        # the destination (+0x44) is written as a raw memory address
        ok = WriteFile 0x465851(argument 1, copy, 0x5c, address of bytes_written (local_0x8), 0)     # pushed 0, &bytes_written, 0x5c, copy, argument 1; bytes_written is not checked ; 0x437cd1-0x437cdd
        if ok == 0                                           ; 0x437ce2-0x437ce4
        {
            return 0                                         ; 0x437ce6-0x437ce8
        }
    }
    slot = slot + 1                                          ; 0x437cea
}
return 1                                                     ; 0x437cf7
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x437cfc-0x437d02
```
