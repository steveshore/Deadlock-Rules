# 0x43768a SaveFileWorldSeedsBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43768a |
| Name | SaveFileWorldSeedsBlockWrite |
| Range | 0x43768a-0x4376a8 30 sha256:db595cac0887ca2906c5e80b3b49dece23301d5a080fb6b496e2396c4b149fa9 |
| System | 16 |
| File | 16_files/0x43768a_SaveFileWorldSeedsBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1182 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the save 0x43846e) |
| Returns | i32@eax the WriteFile result: not 0 when the write succeeded, 0 when it failed |
| Reads | 0x47fb60-0x47fb74:20 bytes world seeds block: 0x47fb60:u32 world seed 1; 0x47fb64:u32 world seed 2; 0x47fb68:u16 territory count; 0x47fb6a:u8 map width in cells; 0x47fb6b:u8 map height in cells; 0x47fb6c:u8 planet color (Terrain Color 0 to 4); 0x47fb6d:5 x u8 terrain percentages (oceans, plains, forests, marshes, mountains); 0x47fb72:u8 territory size; 0x47fb73:u8 unused |
| Writes | none |
| Random | none |
| Calls | 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | save_layout.json#records.world_seeds |
| Tests |  |

## What it does

Writes block 3 of the save file: the 0x14 bytes from 0x47fb60 (the two world seeds, territory count, map width and height, planet color, terrain percentages, territory size and one unused byte) as they are, with one WriteFile call.

## How it is used

Called by the save 0x43846e after the game header block; a 0 result makes the save fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx     # the 4-byte local bytes_written ; 0x43768a-0x43768d
# WriteFile(file, buffer 0x47fb60, 0x14 bytes, address of bytes_written, no overlapped); the bytes written are not checked
i32 result = WriteFile 0x465851(argument 1 file, 0x47fb60 world seeds block, 0x14, address of u32 bytes_written, 0) ; 0x43768e-0x43769e
return result                                                    ; 0x4376a5
frame pop ecx; pop ebp; ret 4     # returns result in eax: not 0 when the write succeeded ; 0x4376a3-0x4376a5
```
