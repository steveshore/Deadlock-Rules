# 0x43746c SaveFileIdentifierBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43746c |
| Name | SaveFileIdentifierBlockRead |
| Range | 0x43746c-0x4374c9 93 sha256:8fa11b29dd3d3a6d5237a6c650ccbd08b1c5f706d3b1826fc0bfc782fe6a6177 |
| System | 13 |
| File | 13_interface/0x43746c_SaveFileIdentifierBlockRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1179 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open saved-game file, from the load 0x438579) |
| Returns | i32@eax 1 when the block is right; 0 when the read fails or a check fails |
| Reads | the save file, block 1 (0x7a bytes): + 0 copyright text, + 0x36 version, + 0x3a must be 0, + 0x3e saved flag; 0x47d414:text 'Deadlock  (c)1996 Accolade Inc.  All Rights Reserved.' (0x36 bytes with its terminating 0); 0x47fb44:u32 save file version (0x131 in v1.31) |
| Writes | 0x4d2adc:u32 saved flag (only when every check passes) |
| Random | none |
| Calls | 0x465827; 0x45f44c |
| Called by | 0x438579 SavedGameFileRead |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Reads the 0x7a-byte identifier block of a saved game and returns 1 when the read succeeds and the copyright text, the 32-bit 0 and the version are right, storing the block's saved flag in 0x4d2adc. Otherwise it returns 0 and changes nothing.

## How it is used

The reader of the block that SaveFileIdentifierBlockWrite 0x4373dc writes.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80     # the identifier block is read to [ebp-0x80], 0x7a bytes ; 0x43746c-0x43746f
i32 read_result = ReadFile 0x465827(argument 1 file, address of identifier_block, 0x7a, address of bytes_read, 0)     # bytes_read is the local [ebp-0x4]; its value is never looked at, so a short read passes here ; 0x437472-0x437481
# the four failed checks all go to the one "return 0" at 0x4374b2
if read_result == 0     # the read failed                    ; 0x437486-0x437488
    return 0                                                 ; 0x4374b2-0x4374b4
end
if strncmp 0x45f44c(address of identifier_block, 0x47d414, 0x36) != 0     # C runtime, cdecl: the copyright text with its terminating 0, 54 bytes ; 0x43748a-0x43749f
    return 0                                                 ; 0x4374b2-0x4374b4
end
if u32[identifier_block + 0x3a] != 0     # local [ebp-0x46]  ; 0x4374a1-0x4374a5
    return 0                                                 ; 0x4374b2-0x4374b4
end
if u32[identifier_block + 0x36] != u32[0x47fb44] save_file_version     # local [ebp-0x4a]; 0x131 in version 1.31 ; 0x4374a7-0x4374b0
    return 0                                                 ; 0x4374b2-0x4374b4
end
u32[0x4d2adc] saved_flag = u32[identifier_block + 0x3e]     # local [ebp-0x42] ; 0x4374b6-0x4374b9
return 1                                                     ; 0x4374be
frame mov esp, ebp; pop ebp; ret 4                           ; 0x4374c3-0x4374c6
```
