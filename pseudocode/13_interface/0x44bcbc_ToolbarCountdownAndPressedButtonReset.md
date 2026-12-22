# 0x44bcbc ToolbarCountdownAndPressedButtonReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44bcbc |
| Name | ToolbarCountdownAndPressedButtonReset |
| Range | 0x44bcbc-0x44bcce 18 sha256:ed77e3b1c1db5a0e01b8e5b8930f8fcf7ba4a3aebbbb1a4bc03403d7779a4d39 |
| System | 13 |
| File | 13_interface/0x44bcbc_ToolbarCountdownAndPressedButtonReset.md |
| Status | written |
| Build order | 0 |
| Tracker | 1665 |
| Rules | UI U2.2 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | none |
| Writes | 0x4816dc:u32 toolbar countdown seconds left (0); 0x4816d8:i32 pressed button id (-1 none) |
| Random | none |
| Calls | none |
| Called by | 0x44195c GameVariablesReset |
| Data | none |
| Tests | T3-0x44bcbc-01 |

## What it does

Clears the toolbar's turn countdown readout (seconds left 0x4816dc = 0) and marks no toolbar button as pressed (pressed button id 0x4816d8 = -1), at each game start.

## Pseudocode

```
u32[0x4816dc] countdown_seconds_left = 0     # no turn countdown shown ; 0x44bcbc-0x44bcbe
i32[0x4816d8] pressed_button_id = -1     # no toolbar button pressed ; 0x44bcc3
frame ret                                                        ; 0x44bccd
```
