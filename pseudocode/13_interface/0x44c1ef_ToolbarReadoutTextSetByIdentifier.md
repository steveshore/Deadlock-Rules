# 0x44c1ef ToolbarReadoutTextSetByIdentifier
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c1ef |
| Name | ToolbarReadoutTextSetByIdentifier |
| Range | 0x44c1ef-0x44c23b 76 sha256:4756e1eba90db91e15b17d1e71ddb004ddd6235274293b1193b5e28f53ba22f2 |
| System | 13 |
| File | 13_interface/0x44c1ef_ToolbarReadoutTextSetByIdentifier.md |
| Status | written |
| Build order | 5 |
| Tracker | 1672 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 0xc; list:ptr@[ebp+8] (a toolbar list: world 0x480c84 or settlement 0x4810a4); id:i32@[ebp+0xc] (button id of the readout, 1 treasury or 2 turn); text:ptr@[ebp+0x10] (text ended by a 0 byte) |
| Returns | none |
| Reads | 0x4816d4:ptr current toolbar list; toolbar record + 0x6 (i16 button id), + 0x8 (u16 kind, 0 ends the list) |
| Writes | toolbar record + 0x1c (readout text, 15 bytes: at most 15 characters, a shorter text padded with 0) of the first record with the id |
| Random | none |
| Calls | 0x45f4c4; 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x44c27b ToolbarReadoutsRefresh |
| Data | none |
| Tests |  |

## What it does

Copies a readout text (at most 15 characters, strncpy 0x45f4c4) into the first record of a toolbar list whose button id matches, and lays out and redraws the toolbar (0x44bf9e) when that list is the one shown.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x44c1ef-0x44c1f3
ptr text = argument 3                                            ; 0x44c1f4
i32 id = argument 2                                              ; 0x44c1f7
ptr list = argument 1                                            ; 0x44c1fa
ptr item = list     # then the jump to the loop test             ; 0x44c1fd-0x44c1ff
while item != 0 and u16[item + 0x8] != 0     # kind 0 ends the list ; 0x44c21d-0x44c226
    if id == sx16(i16[item + 0x6])     # the item's button id     ; 0x44c201-0x44c207
        call 0x45f4c4(item + 0x1c, text, 15)     # strncpy: at most 15 characters into the readout text, a shorter text padded with 0 to 15; cdecl ; 0x44c209-0x44c215
        break     # only the first item with this id gets the text ; 0x44c218
    end
    item = item + 0x30     # the next 48-byte record             ; 0x44c21a
end
if list == u32[0x4816d4] current_toolbar_list     # the list on show ; 0x44c228-0x44c22e
    ToolbarLayoutAndDraw 0x44bf9e()                              ; 0x44c230
end
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x44c235-0x44c238
```
