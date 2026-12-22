# 0x448525 SkirineenDealLogClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448525 |
| Name | SkirineenDealLogClear |
| Range | 0x448525-0x448560 59 sha256:0dd003c9d34b1a3cafc198e413c020f890d411319b14f6a70298a3046e98769a |
| System | 10 |
| File | 10_missions_events/0x448525_SkirineenDealLogClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1603 |
| Rules | Formulas 14 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left as the last step left it) |
| Reads | none |
| Writes | 0x574c5c-0x5751d4:deal log (7 rows of 25 entries of 8 bytes) all set to 0, then + 0 (u16 player number, set to 0xffff, free, in each of the 175 entries) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x438579 SavedGameFileRead; 0x44195c GameVariablesReset; 0x448560 SkirineenScandalRoll |
| Data | events.json#tables.constants |
| Tests | T3-0x448525-01 |

## What it does

Empties the Skirineen deal log (spec Formulas 14 .59302): sets all 1,400 bytes at 0x574c5c to 0 (memset 0x45f34c), then marks each of the 7 x 25 entries free by setting its + 0 16-bit value to 0xffff.

## How it is used

Called after the scandal roll 0x448560 each turn, and by the game reset 0x44195c and the load 0x438579, so a new or loaded game starts with an empty log.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                     ; 0x448525-0x448528
ptr log = 0x574c5c     # deal log: 7 rows of 25 entries of 8 bytes ; 0x448529
call 0x45f34c(log, 0, 0x578)     # memset: the whole log (1,400 bytes) to 0; cdecl ; 0x44852e-0x44853b
i32 player = 0                                               ; 0x44853e
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x448557-0x44855b
{
    i32 entry = 0                                            ; 0x448540
    while entry < 25 (signed)     # tested at the end of each pass; the first pass always runs ; 0x448551-0x448555
    {
        u16[log + player * 200 + entry * 8] = 0xffff     # + 0 player 16-bit value: free ; 0x448542-0x44854b
        entry = entry + 1                                    ; 0x448551
    }
    player = player + 1                                      ; 0x448557
}
frame pop ebx; pop ebp; ret     # eax is left as the last step left it ; 0x44855d-0x44855f
```
