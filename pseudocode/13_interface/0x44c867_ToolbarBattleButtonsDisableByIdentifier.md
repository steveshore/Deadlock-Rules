# 0x44c867 ToolbarBattleButtonsDisableByIdentifier
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c867 |
| Name | ToolbarBattleButtonsDisableByIdentifier |
| Range | 0x44c867-0x44c899 50 sha256:db2e026ce3ef5a2172ae9240eccefdb7db35c90477cd1e8ce14f28ec86217a0e |
| System | 13 |
| File | 13_interface/0x44c867_ToolbarBattleButtonsDisableByIdentifier.md |
| Status | written |
| Build order | 5 |
| Tracker | 1687 |
| Rules | UI U2.2 |
| Arguments | stdcall ret 4; button_id:i32@[ebp+8] |
| Returns | none |
| Reads | 0x4814f4:toolbar list of the battle view (48-byte records); toolbar record + 0x6 (u16 button id), + 0x8 (u16 kind, 0 ends the list), + 0xc (u16 flags) |
| Writes | toolbar record + 0xc (u16 flags: 0x4000 disabled set) of the battle list's items with that id |
| Random | none |
| Calls | 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x452e86 BattleReplayStart |
| Data | menus_keys.json#toolbars |
| Tests |  |

## What it does

Sets the disabled flag 0x4000 on every item of the battle toolbar list (0x4814f4) whose button id equals the given id, then lays out and draws the toolbar again.

## How it is used

BattleReplayStart 0x452e86 calls it with 1 (Previous Battle) when there is no earlier battle and with 2 (Next Battle) when there is no later one, after enabling every button (0x44c7df).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c867-0x44c868
i32 button_id = argument 1                                       ; 0x44c86a
ptr item = 0x4814f4     # battle toolbar list, 48-byte records; then the jump to the loop test ; 0x44c86d-0x44c872
while item != 0 and u16[item + 0x8] != 0     # tested before each pass; kind 0 ends the list ; 0x44c885-0x44c88e
    if button_id == sx16(i16[item + 0x6])                        ; 0x44c874-0x44c87a
        u16[item + 0xc] = u16[item + 0xc] | 0x4000     # disabled ; 0x44c87c
    end
    item = item + 0x30                                           ; 0x44c882
end
ToolbarLayoutAndDraw 0x44bf9e()                                  ; 0x44c890
frame pop ebp; ret 4                                             ; 0x44c895-0x44c896
```
