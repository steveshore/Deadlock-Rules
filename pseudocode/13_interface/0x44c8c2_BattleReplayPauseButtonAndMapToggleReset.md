# 0x44c8c2 BattleReplayPauseButtonAndMapToggleReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c8c2 |
| Name | BattleReplayPauseButtonAndMapToggleReset |
| Range | 0x44c8c2-0x44c8eb 41 sha256:d91cbbd60fb4cb9a470fe79f7b39884221dd62e524ce091fbaa496efb8f21fc0 |
| System | 13 |
| File | 13_interface/0x44c8c2_BattleReplayPauseButtonAndMapToggleReset.md |
| Status | written |
| Build order | 0 |
| Tracker | 1689 |
| Rules | UI U9.1 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4814f4:toolbar list of the battle view (48-byte records); toolbar record + 0x6 (u16 button id), + 0x8 (u16 kind, 0 ends the list), + 0xc (u16 flags) |
| Writes | 0x47fa98:u32 stockpile display switch (0 units); toolbar record + 0xc (u16 flags: 1 pressed cleared) of the battle list's items with id 99 |
| Random | none |
| Calls | none |
| Called by | 0x452e86 BattleReplayStart |
| Data | menus_keys.json#toolbars |
| Tests |  |

## What it does

Sets the map back to showing units (0x47fa98 = 0) and shows Pause Battle released: clears the pressed flag, bit 1, on every item of the battle toolbar list (0x4814f4) with button id 99. The toolbar is not laid out again.

## How it is used

Run when a battle replay starts (0x452e86).

## Pseudocode

```
u32[0x47fa98] stockpile_display_switch = 0     # units are shown on the map ; 0x44c8c2-0x44c8c4
ptr item = 0x4814f4     # battle toolbar list, 48-byte records; then the jump to the loop test ; 0x44c8c9-0x44c8ce
while item != 0 and u16[item + 0x8] != 0     # tested before each pass; kind 0 ends the list ; 0x44c8df-0x44c8e8
    if u16[item + 0x6] == 99     # Pause Battle                  ; 0x44c8d0-0x44c8d5
        u16[item + 0xc] = u16[item + 0xc] & 0xfffe     # clears flag bit 1: released ; 0x44c8d7
    end
    item = item + 0x30                                           ; 0x44c8dc
end
frame ret                                                        ; 0x44c8ea
```
