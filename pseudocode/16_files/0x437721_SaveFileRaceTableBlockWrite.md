# 0x437721 SaveFileRaceTableBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x437721 |
| Name | SaveFileRaceTableBlockWrite |
| Range | 0x437721-0x437742 33 sha256:0b256873c4bd145bb656ceb8199bea339165f2c1104ddd2e1ee2d33c67178976 |
| System | 16 |
| File | 16_files/0x437721_SaveFileRaceTableBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1186 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the save file from CreateFileA, passed by the save 0x43846e) |
| Returns | i32@eax the WriteFile result: not 0 when the write succeeded, 0 when it failed |
| Reads | 0x4b8600-0x4b88f4:0x2f4 bytes working race table (54 rows of 7 i16, row r race k at 0x4b8600 + 14 x r + 2 x k) |
| Writes | none |
| Random | none |
| Calls | 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | save_layout.json#records.race_table; races.csv |
| Tests |  |

## What it does

Writes block 5 of the save file: the working race table 0x4b8600 (54 rows of 7 16-bit values, 0x2f4 bytes, as made at game start with the racial-abilities option) with one WriteFile call.

## How it is used

Called by the save 0x43846e after the player records block; a 0 result makes the save fail.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx     # the 4-byte local bytes_written ; 0x437721-0x437724
# 0x2f4 bytes = 54 rows x 7 values of the working race table
i32 result = WriteFile 0x465851(argument 1 file, 0x4b8600 working race table, 0x2f4, address of u32 bytes_written, 0)     # bytes written not checked ; 0x437725-0x437738
return result                                                    ; 0x43773f
frame pop ecx; pop ebp; ret 4     # returns result in eax: not 0 when the write succeeded ; 0x43773d-0x43773f
```
