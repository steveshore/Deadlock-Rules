# 0x44c7a0 ToolbarButtonsEnableOnlyByIdentifier
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c7a0 |
| Name | ToolbarButtonsEnableOnlyByIdentifier |
| Range | 0x44c7a0-0x44c7df 63 sha256:cc00fd55b5f21a20423fc4cd824abfadde0ecd8bc8662144edb56933bdebc92f |
| System | 13 |
| File | 13_interface/0x44c7a0_ToolbarButtonsEnableOnlyByIdentifier.md |
| Status | written |
| Build order | 5 |
| Tracker | 1684 |
| Rules | F37.6 |
| Arguments | stdcall ret 4; button_id:i32@[ebp+8] (the id of the items to enable; -1 enables every item; 999, which no item has, disables every item) |
| Returns | none (eax is left as ToolbarLayoutAndDraw 0x44bf9e left it) |
| Reads | 0x4816d4:ptr current toolbar list (48-byte records); toolbar record +0x6 (i16 button id), +0x8 (u16 kind, 0 ends the list) |
| Writes | toolbar record +0xc (u16 flags: 0x4000 disabled, cleared or set) |
| Random | none |
| Calls | 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x44c180 ToolbarListPick; 0x44d4c6 TutorialStepCheckAndAdvance |
| Data | none |
| Tests |  |

## What it does

On the current toolbar list only, enables every item whose button id equals the given id (or every item for -1) and disables every other item, gaps and readouts included, then lays out and draws the toolbar again.

## How it is used

The toolbar list pick 0x44c180 calls it with 999 in the tutorial (0x499c20 set), so each new toolbar starts with every item disabled; the tutorial step machine 0x44d4c6 calls it with 999 or with the id of the one button the step leaves enabled (11 Zoom In to Settlement, 12 Start Construction, 22 Zoom Out to World View, 23 End Turn, 30 View Territory Morale, 47 Research Report). No caller passes -1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c7a0-0x44c7a1
i32 button_id = argument 1     # -1 enables every item; 999 (no item has it) disables every item ; 0x44c7a3
ptr record = u32[0x4816d4] current_toolbar_list     # 48-byte records ; 0x44c7a6
while record != 0 and u16[record + 0x8] != 0     # the jump at 0x44c7ab enters at this test; kind 0 ends the list ; 0x44c7ab, 0x44c7cb-0x44c7d4
    if button_id == -1 or button_id == sx16(i16[record + 0x6])   ; 0x44c7ad-0x44c7b8
        u16[record + 0xc] = u16[record + 0xc] & 0xbfff     # flag 0x4000 cleared: enabled ; 0x44c7ba-0x44c7c0
    else
        u16[record + 0xc] = u16[record + 0xc] | 0x4000     # disabled, gaps and readouts included ; 0x44c7c2
    end
    record = record + 0x30                                       ; 0x44c7c8
end
ToolbarLayoutAndDraw 0x44bf9e()                                  ; 0x44c7d6
frame pop ebp; ret 4                                             ; 0x44c7db-0x44c7dc
```
