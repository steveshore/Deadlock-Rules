# 0x45cef6 SendMessageDialogRecipientBoxesFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45cef6 |
| Name | SendMessageDialogRecipientBoxesFill |
| Range | 0x45cef6-0x45cfc0 202 sha256:b8ee46d39702b67cfd2974a9fd05ff5d88ee670b4e0a97db398743b08943f2ec |
| System | 13 |
| File | 13_interface/0x45cef6_SendMessageDialogRecipientBoxesFill.md |
| Status | written |
| Build order | 0 |
| Tracker | 2017 |
| Rules | F37.9 (.407192) |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Send Message dialog window); mask:u32@[ebp+0xc] (recipients mask, bit n = player n; the callers pass 0x47fb74) |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c, players 0 to 6; 0 not in the game); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x57f5f4-0x57f610:u32 recipient slot table (7 player numbers, one per box 15 to 21) |
| Writes | 0x57f5f4-0x57f610:u32 recipient slot table (7 player numbers, one per box 15 to 21: cleared, then the in-game players other than the local one in player-number order); 0x57f60c:u32 recipient slot 6, box 21 View Sent Messages (set to the local player) |
| Random | none |
| Calls | 0x45f34c; 0x465a61; 0x465aaf; 0x4659e3; 0x4659c5 |
| Called by | 0x45cfc0 SendMessageDialogInitialize; 0x45d02e SendMessageDialogCommand |
| Data | none |
| Tests |  |

## What it does

Fills the Send Message recipient boxes: each player other than the local one whose player type is not 0 takes the next box from 15, in player-number order, which shows its race name, and its number goes into the recipient slot table 0x57f5f4; slot 6 (box 21, View Sent Messages) holds the local player. Boxes 15 to 21 are then ticked or cleared by their player's bit of the mask, and the boxes 15 to 20 that no player took are destroyed (a box slot left at 0 is ticked by player 0's bit before it goes).

## How it is used

Called by the dialog's initialization 0x45cfc0 and again by the commands 0x45d02e after Select All (0x45d1a3) and Clear (0x45d1c6) change the mask; those calls name and tick the same boxes again and repeat the destroying on boxes already gone, which changes nothing. The commands map boxes 15 to 21 to players through the slot table.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x45cef6-0x45cefb
ptr dialog = argument 1     # the Send Message dialog window     ; 0x45cefc
i32 slot = 0     # next free recipient box slot                  ; 0x45ceff
call 0x45f34c(0x57f5f4, 0, 0x1c)     # memset: clear the 7 slots of the recipient slot table to player 0 ; 0x45cf01-0x45cf0f
i32 player = 0                                                   ; 0x45cf12
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45cf5a-0x45cf5d
    if player != u32[0x4dd920]     # not the local player       ; 0x45cf14-0x45cf1a
        if u8[0x4ed50d + player * 0x25e] != 0     # player record + 1 player type: 0 is not in the game ; 0x45cf1c-0x45cf2a
            ptr race_name = u32[0x4a1068 + sx8(i8[0x4ed50e + player * 0x25e]) * 4]     # name of the race in player record + 2 ; 0x45cf2c-0x45cf3a
            SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(dialog, slot + 15), race_name)     # box 15 + slot shows the race name ; 0x45cf41-0x45cf4c
            u32[0x57f5f4 + slot * 4] = player     # the box's player ; 0x45cf51
            slot = slot + 1                                      ; 0x45cf58
        end
    end
    player = player + 1                                          ; 0x45cf59
end
u32[0x57f60c] = u32[0x4dd920]     # slot 6 (box 21, View Sent Messages) holds the local player ; 0x45cf5f-0x45cf64
i32 box_slot = 0                                                 ; 0x45cf69
while box_slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45cf99-0x45cf9c
    u32 box_player = u32[0x57f5f4 + box_slot * 4]                ; 0x45cf6b
    if ((1 << (box_player & 31)) & argument 2) != 0     # the player's bit of the recipients mask ; 0x45cf72-0x45cf7c
        CheckDlgButton 0x4659e3(dialog, box_slot + 15, 1)     # tick; then jumps past the else ; 0x45cf7e-0x45cf8a
    else
        CheckDlgButton 0x4659e3(dialog, box_slot + 15, 0)     # untick ; 0x45cf8c-0x45cf93
    end
    box_slot = box_slot + 1                                      ; 0x45cf98
end
if slot < 6 (signed)                                             ; 0x45cf9e-0x45cfa1
    while slot < 6 (signed)     # tested at the end of each pass; destroys boxes 15 + slot to 20, the ones no player took ; 0x45cfb4-0x45cfb7
        DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, slot + 15)) ; 0x45cfa3-0x45cfae
        slot = slot + 1                                          ; 0x45cfb3
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x45cfb9-0x45cfbd
```
