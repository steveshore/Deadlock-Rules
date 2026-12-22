# 0x44c899 ToolbarUnitsStockpilesToggleReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c899 |
| Name | ToolbarUnitsStockpilesToggleReset |
| Range | 0x44c899-0x44c8c2 41 sha256:189dfecdbd13db8181394a82171562099f7f440bbff8cd26dd3effbd6768f08c |
| System | 13 |
| File | 13_interface/0x44c899_ToolbarUnitsStockpilesToggleReset.md |
| Status | written |
| Build order | 0 |
| Tracker | 1688 |
| Rules | UI U4.4 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x480c84:toolbar list of the world view (48-byte records); toolbar record + 0x6 (u16 button id), + 0x8 (u16 kind, 0 ends the list), + 0xc (u16 flags) |
| Writes | 0x47fa98:u32 stockpile display switch (0 units); toolbar record + 0xc (u16 flags: 1 pressed cleared) of the world list's items with id 99 |
| Random | none |
| Calls | none |
| Called by | 0x4362ca AllPlayersOrdersGive |
| Data | menus_keys.json#toolbars |
| Tests |  |

## What it does

Sets the map back to showing units (0x47fa98 = 0) and shows Toggle Units/Stockpiles on Map released: clears the pressed flag, bit 1, on every item of the world toolbar list (0x480c84) with button id 99. The toolbar is not laid out again.

## How it is used

Run at the start of each turn's orders (0x4362ca).

## Pseudocode

```
u32[0x47fa98] stockpile_display_switch = 0     # units are shown on the map ; 0x44c899-0x44c89b
ptr item = 0x480c84     # world toolbar list, 48-byte records; then the jump to the loop test ; 0x44c8a0-0x44c8a5
while item != 0 and u16[item + 0x8] != 0     # tested before each pass; kind 0 ends the list ; 0x44c8b6-0x44c8bf
    if u16[item + 0x6] == 99     # Toggle Units/Stockpiles on Map ; 0x44c8a7-0x44c8ac
        u16[item + 0xc] = u16[item + 0xc] & 0xfffe     # clears flag bit 1: released ; 0x44c8ae
    end
    item = item + 0x30                                           ; 0x44c8b3
end
frame ret                                                        ; 0x44c8c1
```
