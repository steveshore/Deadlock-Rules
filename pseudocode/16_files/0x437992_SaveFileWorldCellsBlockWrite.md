# 0x437992 SaveFileWorldCellsBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437992 |
| Name | SaveFileWorldCellsBlockWrite |
| Range | 0x437992-0x4379f5 99 sha256:df195db33fc7ae53d735ef22d133f5f7cf443239e1f6869f9bd3ad768d352c2f |
| System | 16 |
| File | 16_files/0x437992_SaveFileWorldCellsBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1192 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file) |
| Returns | i32@eax 1 when every cell was written, 0 when a WriteFile call failed (the routine stops at the first failure) |
| Reads | 0x47fb6a:i8 world width in cells (read sign-extended); 0x47fb6b:i8 world height in cells (read sign-extended); 0x4ee59e world cell records, rows of 0x190 bytes, 10 bytes per cell (the address is used as a number; the 10 bytes of each cell inside the map are passed to WriteFile) |
| Writes | the save file (through WriteFile: 10 bytes per cell, row by row); a local u32 bytes written (not checked) |
| Random | none |
| Calls | 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | none |
| Tests |  |

## What it does

Writes block 8 of the save file (Appendix .527719): for each row y from 0 to the world height - 1 and each cell x from 0 to the world width - 1, one WriteFile call of the 10-byte cell record at 0x4ee59e + 0x190 y + 10 x. Returns 1, or 0 as soon as a WriteFile call returns 0; the count of bytes written is not checked.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for the local bytes_done); push ebx; push esi; push edi ; 0x437992-0x437998
u32 file = argument 1     # handle of the open save file ; 0x437999
i32 y = 0                                                    ; 0x43799c
while y < sx8(i8[0x47fb6b]) (signed)     # world height in cells; tested first (the jump goes to the test) ; 0x43799e, 0x4379dd-0x4379e6
{
    i32 x = 0                                                ; 0x4379a0
    while x < sx8(i8[0x47fb6a]) (signed)     # world width in cells; tested first ; 0x4379a2, 0x4379d1-0x4379da
    {
        ptr cell = 0x4ee59e + y * 0x190 + (x + x) + (x + x) * 4     # world cell record (x, y): rows of 0x190 bytes, 10 bytes per cell; imul keeps the lower 32 bits ; 0x4379ac-0x4379bb
        i32 ok = WriteFile 0x465851(file, cell, 10, address of u32 bytes_done (local_0x4), 0)     # pushed 0, &bytes_done, 10, cell, file; bytes_done is not checked ; 0x4379a4-0x4379aa, 0x4379c1-0x4379c3
        if ok == 0                                           ; 0x4379c8-0x4379ca
        {
            return 0                                         ; 0x4379cc-0x4379ce
        }
        x = x + 1                                            ; 0x4379d0
    }
    y = y + 1                                                ; 0x4379dc
}
return 1                                                     ; 0x4379e8
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x4379ed-0x4379f2
```
