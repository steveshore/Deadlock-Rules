# 0x4376a8 SaveFileWorldSeedsBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4376a8 |
| Name | SaveFileWorldSeedsBlockRead |
| Range | 0x4376a8-0x4376c6 30 sha256:f14f2f1e5c6333e7eaedf001df2d2af3a362743300edce71485cbd5f37ae4c59 |
| System | 16 |
| File | 16_files/0x4376a8_SaveFileWorldSeedsBlockRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1183 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the load 0x438579) |
| Returns | i32@eax the ReadFile result: not 0 when the read succeeded, 0 when it failed |
| Reads | none |
| Writes | 0x47fb60-0x47fb74:20 bytes world seeds block: 0x47fb60:u32 world seed 1; 0x47fb64:u32 world seed 2; 0x47fb68:u16 territory count; 0x47fb6a:u8 map width in cells; 0x47fb6b:u8 map height in cells; 0x47fb6c:u8 planet color (Terrain Color 0 to 4); 0x47fb6d:5 x u8 terrain percentages (oceans, plains, forests, marshes, mountains); 0x47fb72:u8 territory size; 0x47fb73:u8 unused |
| Random | none |
| Calls | 0x465827 |
| Called by | 0x438579 SavedGameFileRead |
| Data | save_layout.json#records.world_seeds |
| Tests |  |

## What it does

Reads block 3 of the save file back into the same 0x14 bytes at 0x47fb60 (world seeds, territory count, map size, planet color, terrain percentages, territory size) with one ReadFile call.

## How it is used

Called by the load 0x438579 after the game header reader; a 0 result makes the load fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx     # the 4-byte local bytes_read ; 0x4376a8-0x4376ab
# ReadFile(file, buffer 0x47fb60, 0x14 bytes, address of bytes_read, no overlapped); the bytes read are not checked
i32 result = ReadFile 0x465827(argument 1 file, 0x47fb60 world seeds block, 0x14, address of u32 bytes_read, 0) ; 0x4376ac-0x4376bc
return result                                                    ; 0x4376c3
frame pop ecx; pop ebp; ret 4     # returns result in eax: not 0 when the read succeeded ; 0x4376c1-0x4376c3
```
