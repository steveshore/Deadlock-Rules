# 0x446d37 NewGameMasterFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446d37 |
| Name | NewGameMasterFind |
| Range | 0x446d37-0x446d6c 53 sha256:be5285de49b879fc3b7827bc80e6b28362daf3987190d6d7d6558e9b1faf7244 |
| System | 2 |
| File | 02_turn_flow/0x446d37_NewGameMasterFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1575 |
| Rules |  + T8 |
| Arguments | cdecl; none |
| Returns | i32@eax the first slot 0 to 6, not the host, whose player type is not 0 and below 3 (signed); 0 when there is none |
| Reads | 0x47fab8:u32 host player; 0x4ed50c+0x1:i8 player type (player records, 7 of 0x25e bytes from 0x4ed50c; 0x4ed50c used as the base address) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x446dd6 NetworkSessionDropPlayer |
| Data | none |
| Tests |  |

## What it does

Picks the slot that becomes the new game master when the host leaves: the first slot from 0 to 6 that is not the old host and whose player type is not 0 and, as a signed byte, below 3 (1 local human, 2 remote human, or -1 unclaimed). It gives 0 when no slot qualifies, the same value as slot 0.

## How it is used

Called by the host change 0x446dd6 (at 0x446e8f) only when the leaving player is the host and more than 2 humans were counted.

## Pseudocode

```
ptr players = 0x4ed50c     # player records, 7 of 0x25e bytes   ; 0x446d37
i32 slot = 0                                                     ; 0x446d3c
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x446d64-0x446d67
    if slot != u32[0x47fab8] host_player     # the old host is skipped ; 0x446d3e-0x446d44
        if u8[players + slot * 0x25e + 1] != 0     # player type not 0 (none) ; 0x446d46-0x446d51
            if sx8(i8[players + slot * 0x25e + 1]) < 3 (signed)     # types 1, 2 and the negative ones (-1 unclaimed) ; 0x446d53-0x446d61
                return slot     # eax holds the slot ; 0x446d6b
            end
        end
    end
    slot = slot + 1                                              ; 0x446d63
end
return 0     # no slot found gives 0, the same as slot 0 ; 0x446d69
```
