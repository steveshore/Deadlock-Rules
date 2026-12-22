# 0x4373dc SaveFileIdentifierBlockWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4373dc |
| Name | SaveFileIdentifierBlockWrite |
| Range | 0x4373dc-0x43746c 144 sha256:80323eb7f2387ad0cd8e6d4236851dc437afe0f59b8cf5f06a24136725546020 |
| System | 16 |
| File | 16_files/0x4373dc_SaveFileIdentifierBlockWrite.md |
| Status | written |
| Build order | 0 |
| Tracker | 1178 |
| Rules | Appendix Save file layout |
| Arguments | stdcall ret 4; file:u32@[ebp+8] (handle of the open save file, from CreateFileA in the save 0x43846e) |
| Returns | i32@eax the result of WriteFile: not 0 when the write succeeded, 0 when it failed |
| Reads | 0x47d414: text 'Deadlock  (c)1996 Accolade Inc.  All Rights Reserved.' (0x36 bytes with its terminating 0); 0x47d450: text 'If you read this...' (20 bytes with its 0; only on a path that never runs); 0x47fb44:u32 save file version (0x131 in v1.31); 0x4d2adc:u32 saved flag (the save 0x43846e sets it to 1 first) |
| Writes | none (the block is built in the stack and written to the file) |
| Random | none |
| Calls | 0x45f34c; 0x45f4c4; 0x465851 |
| Called by | 0x43846e SavedGameFileWrite |
| Data | none |
| Tests |  |

## What it does

Writes the id block, block 1 of the save file (spec .525338): 0x7a bytes built in the stack, the copyright text with its 0 at +0x00, the save file version 0x47fb44 at +0x36, 0 at +0x3a, the saved flag 0x4d2adc at +0x3e, -1 at +0x42 and 20 zero bytes at +0x46; the last 0x20 bytes (+0x5a to +0x79) are never set and carry whatever the stack held.

## How it is used

The first block the save 0x43846e writes, right after CreateFileA; a result of 0 makes the save fail. Its reader is 0x43746c.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push esi; push edi     # 0x80 bytes of locals ; 0x4373dc-0x4373e3
ptr id_block = address of local_0x80     # the 0x7a-byte block is built in the stack at [ebp-0x80] ; 0x4373e4
copy the text at 0x47d414 'Deadlock  (c)1996 Accolade Inc.  All Rights Reserved.' with its terminating 0 to id_block + 0x00     # inline string copy: repne scasb finds the length (0x36 bytes with the 0), rep movsd then rep movsb copy it; eax, ecx, edx, esi, edi are used up ; 0x4373e7-0x437407
u32[id_block + 0x36] = u32[0x47fb44]     # save file version (0x131 in v1.31) ; 0x437409-0x43740e
u32[id_block + 0x3a] = 0     # must be 0 when the block is checked ; 0x437411-0x437413
u32[id_block + 0x3e] = u32[0x4d2adc]     # the saved flag (the save routine 0x43846e has just set it to 1) ; 0x437416-0x43741b
u32[id_block + 0x42] = 0xffffffff     # a switch that is always -1 ; 0x43741e
if u32[id_block + 0x42] == 0xffffffff     # always true ; 0x437425-0x437429
    call 0x45f34c(id_block + 0x46, 0, 0x14)     # C runtime memset (cdecl): 20 bytes to 0; then jumps past the else part ; 0x43742b-0x43743b
else
    call 0x45f4c4(id_block + 0x46, 0x47d450, 0x14)     # C runtime strncpy: 'If you read this...' with its 0 (20 bytes); never runs ; 0x43743d-0x43744d
end
# id_block + 0x5a to + 0x79 (0x20 bytes) are never set: they hold whatever the stack held
i32 written = WriteFile 0x465851(file = argument 1, id_block, 0x7a, address of local_0x4 bytes_written, 0)     # nonzero on success; the count written is not checked ; 0x437450-0x43745f
return written                                                   ; 0x437469
frame pop edi; pop esi; mov esp, ebp; pop ebp; ret 4     # returns written in eax ; 0x437464-0x437469
```
