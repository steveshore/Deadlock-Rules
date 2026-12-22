# 0x437742 SaveFileRaceTableBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437742 |
| Name | SaveFileRaceTableBlockRead |
| Range | 0x437742-0x437763 33 sha256:53e813825480eec98ed0c77ce0f43b978704a116d74cf76ed04f2c783c57e562 |
| System | 16 |
| File | 16_files/0x437742_SaveFileRaceTableBlockRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1187 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the load 0x438579) |
| Returns | i32@eax the ReadFile result: not 0 when the read succeeded, 0 when it failed |
| Reads | none |
| Writes | 0x4b8600-0x4b88f4:0x2f4 bytes working race table (54 rows of 7 i16, row r race k at 0x4b8600 + 14 x r + 2 x k) |
| Random | none |
| Calls | 0x465827 |
| Called by | 0x438579 SavedGameFileRead |
| Data | save_layout.json#records.race_table; races.csv |
| Tests |  |

## What it does

Reads block 5 of the save file back into the working race table 0x4b8600 (0x2f4 bytes) with one ReadFile call.

## How it is used

Called by the load 0x438579 after the player records reader; a 0 result makes the load fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx     # the 4-byte local bytes_read ; 0x437742-0x437745
# 0x2f4 bytes = 54 rows x 7 values of the working race table
i32 result = ReadFile 0x465827(argument 1 file, 0x4b8600 working race table, 0x2f4, address of u32 bytes_read, 0)     # bytes read not checked ; 0x437746-0x437759
return result                                                    ; 0x437760
frame pop ecx; pop ebp; ret 4     # returns result in eax: not 0 when the read succeeded ; 0x43775e-0x437760
```
