# 0x4379f5 SaveFileWorldCellsBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4379f5 |
| Name | SaveFileWorldCellsBlockRead |
| Range | 0x4379f5-0x437a58 99 sha256:d140d01a228b4cfb48dd767720f3c339b6a979e5f321ff8f4c860235bdaade7f |
| System | 16 |
| File | 16_files/0x4379f5_SaveFileWorldCellsBlockRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1193 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when every ReadFile call succeeded, 0 when one failed (the routine stops at the first failure) |
| Reads | 0x47fb6a:i8 world width in cells (read sign-extended; set by block 3 before this block); 0x47fb6b:i8 world height in cells (read sign-extended); the save file (through ReadFile: 10 bytes per cell, row by row) |
| Writes | 0x4ee59e world cell records, rows of 0x190 bytes, 10 bytes per cell (the address is used as a number; ReadFile fills the 10 bytes of each cell inside the map); a local u32 bytes read (not checked) |
| Random | none |
| Calls | 0x465827 |
| Called by | 0x438579 SavedGameFileRead |
| Data | none |
| Tests |  |

## What it does

Reads block 8 of the save file (Appendix .527719): for each row y from 0 to the world height - 1 and each cell x from 0 to the world width - 1, one ReadFile call of 10 bytes into the cell record at 0x4ee59e + 0x190 y + 10 x. Returns 1, or 0 as soon as a ReadFile call returns 0; the count of bytes read is not checked, so cells outside the map keep what they held.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for the local bytes_done); push ebx; push esi; push edi ; 0x4379f5-0x4379fb
u32 file = argument 1     # handle of the open save file ; 0x4379fc
i32 y = 0                                                    ; 0x4379ff
while y < sx8(i8[0x47fb6b]) (signed)     # world height in cells; tested first (the jump goes to the test) ; 0x437a01, 0x437a40-0x437a49
{
    i32 x = 0                                                ; 0x437a03
    while x < sx8(i8[0x47fb6a]) (signed)     # world width in cells; tested first ; 0x437a05, 0x437a34-0x437a3d
    {
        ptr cell = 0x4ee59e + y * 0x190 + (x + x) + (x + x) * 4     # world cell record (x, y): rows of 0x190 bytes, 10 bytes per cell; imul keeps the lower 32 bits ; 0x437a0f-0x437a1e
        i32 ok = ReadFile 0x465827(file, cell, 10, address of u32 bytes_done (local_0x4), 0)     # pushed 0, &bytes_done, 10, cell, file; bytes_done is not checked ; 0x437a07-0x437a0d, 0x437a24-0x437a26
        if ok == 0                                           ; 0x437a2b-0x437a2d
        {
            return 0                                         ; 0x437a2f-0x437a31
        }
        x = x + 1                                            ; 0x437a33
    }
    y = y + 1                                                ; 0x437a3f
}
return 1                                                     ; 0x437a4b
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x437a50-0x437a55
```
