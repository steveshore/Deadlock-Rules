# 0x41bf98 ComputerTaskForceSlotOfLowestWeightClaim
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41bf98 |
| Name | ComputerTaskForceSlotOfLowestWeightClaim |
| Range | 0x41bf98-0x41c00e 118 sha256:18d4e8a7e6135d01a98074a4fbb142e5461fefcf82a8abeaa7f9679b4b1f3989 |
| System | 12 |
| File | 12_computer_players/0x41bf98_ComputerTaskForceSlotOfLowestWeightClaim.md |
| Status | written |
| Build order | 1 |
| Tracker | 634 |
| Rules | F33.8 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); weight:i32@[ebp+0xc] (the new task force's weight) |
| Returns | i32@eax the slot 0 to 7 taken (its task force ended), or -1 when every slot's weight is above the given weight |
| Reads | 0x4b6912:i16 task-force record + 0xe weight (records 0x4b6904 + 0x420 x player + 0x84 x slot, 8 per player); 0x4b6904:task-force records of 0x84 bytes (the address is used as a number: the chosen record, passed to ComputerTaskForceEnd) |
| Writes | none |
| Random | none |
| Calls | 0x41cf43 ComputerTaskForceEnd |
| Called by | 0x41cec4 ComputerTaskForceCreate |
| Data | none |
| Tests | T3-0x41bf98-01 |

## What it does

Picks the player's task-force slot with the lowest weight (16-bit value + 0xe; signed; the first of equals) among those whose weight is not above the given one (the search starts from weight + 1, 32-bit, wraps), ends the task force in it (ComputerTaskForceEnd 0x41cf43: its units leave it and the record is cleared) and returns the slot, or returns -1 and changes nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x41bf98-0x41bf9d
i32 player = argument 1                                          ; 0x41bf9e
i32 lowest_weight = argument 2 + 1     # the new task force's weight + 1, wraps ; 0x41bfa1-0x41bfa4
i32 chosen_slot = -1                                             ; 0x41bfa5
i32 slot = 0                                                     ; 0x41bfa8
while slot < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41bfe1-0x41bfe4
    i32 weight = sx16(i16[0x4b6912 + player * 0x420 + slot * 0x84])     # task-force record + 0xe weight (records 0x4b6904 + 0x420 x player + 0x84 x slot); products low 32 bits ; 0x41bfaa-0x41bfbe
    if lowest_weight > weight (signed)     # lower than the lowest so far; the first of equals stays ; 0x41bfc2-0x41bfc4
        lowest_weight = sx16(i16[0x4b6912 + player * 0x420 + slot * 0x84])     # read again ; 0x41bfc6-0x41bfda
        chosen_slot = slot                                       ; 0x41bfde
    end
    slot = slot + 1                                              ; 0x41bfe0
end
if chosen_slot != -1                                             ; 0x41bfe6-0x41bfe9
    ComputerTaskForceEnd 0x41cf43(0x4b6904 + player * 0x420 + chosen_slot * 0x84)     # the task force in the slot ends: its units leave it, the record is cleared ; 0x41bfeb-0x41c000
end
return chosen_slot     # 0 to 7, or -1 when every slot holds a weight above argument 2 ; 0x41c005
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x41c007-0x41c00b
```
