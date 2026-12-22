# 0x4376ed SaveFilePlayerRecordsBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4376ed |
| Name | SaveFilePlayerRecordsBlockRead |
| Range | 0x4376ed-0x437721 52 sha256:097c84f66e526f7610b934912bc6510164d6bd341b9b7ea7d67deafe16c9cda2 |
| System | 16 |
| File | 16_files/0x4376ed_SaveFilePlayerRecordsBlockRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1185 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the load 0x438579) |
| Returns | i32@eax 1 when the read succeeded, 0 when it failed |
| Reads | 0x47fb48:u32 player count (as already read back by the game header reader) |
| Writes | 0x4ed50c:player count x 0x1092 bytes into the player records (the 7 records of 0x25e bytes, slot p at 0x4ed50c + 0x25e x p, then (player count - 1) x 0x1092 bytes of the memory after them: the world cells 0x4ee59e and, with 5 or more players, the start of the territory array 0x4f241e) |
| Random | none |
| Calls | 0x465827 |
| Called by | 0x438579 SavedGameFileRead |
| Data | save_layout.json#records.player |
| Tests |  |

## What it does

Reads block 4 of the save file back into memory from 0x4ed50c: player count x 0x1092 bytes, so all 7 player records and (player count - 1) x 0x1092 bytes of the world cells and territory array after them, with one ReadFile call; returns 1 or 0.

## How it is used

Called by the load 0x438579 after the world seeds reader; the extra cell and territory bytes it puts back are overwritten later by the world cells and territories readers except cells outside the map.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx     # the 4-byte local bytes_read ; 0x4376ed-0x4376f0
u32 size = u32[0x47fb48] * 0x1092     # player count x 0x1092 (signed multiply, lower 32 bits kept); 0x1092 is all 7 records of 0x25e bytes, not one ; 0x4376f1-0x437701
i32 result = ReadFile 0x465827(argument 1 file, 0x4ed50c player records, size, address of u32 bytes_read, 0)     # bytes read not checked ; 0x437702-0x43770a
if result == 0                                                   ; 0x43770f-0x437711
    result = 0                                                   ; 0x437713-0x437715
else
    result = 1                                                   ; 0x437717
end
return result                                                    ; 0x43771e
frame pop ecx; pop ebp; ret 4     # returns result in eax: 1 when the read succeeded, else 0 ; 0x43771c-0x43771e
```
