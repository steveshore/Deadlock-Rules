# 0x44c83a ToolbarSettlementButtonsDisableByIdentifier
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c83a |
| Name | ToolbarSettlementButtonsDisableByIdentifier |
| Range | 0x44c83a-0x44c867 45 sha256:1ddfdc947fb197fd954a88f530331555e9d01e471a4011e60467e6cbcf7e27a7 |
| System | 13 |
| File | 13_interface/0x44c83a_ToolbarSettlementButtonsDisableByIdentifier.md |
| Status | written |
| Build order | 0 |
| Tracker | 1686 |
| Rules | UI U2.2 |
| Arguments | stdcall ret 4; button_id:i32@[ebp+8] |
| Returns | none |
| Reads | 0x4810a4:toolbar list of the settlement view (48-byte records); toolbar record + 0x6 (u16 button id), + 0x8 (u16 kind, 0 ends the list), + 0xc (u16 flags) |
| Writes | toolbar record + 0xc (u16 flags: 0x4000 disabled set) of the settlement list's items with that id |
| Random | none |
| Calls | none |
| Called by | 0x44b09d ToolbarButtonsSetBySettlementViewSeenLevel |
| Data | menus_keys.json#toolbars |
| Tests |  |

## What it does

Sets the disabled flag 0x4000 on every item of the settlement toolbar list (0x4810a4) whose button id equals the given id; the toolbar is not laid out again.

## How it is used

Called by 0x44b09d with 99 (Demolish Building), then 12 (Start Construction), when the local player sees the territory below level 4.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c83a-0x44c83b
i32 button_id = argument 1                                       ; 0x44c83d
ptr item = 0x4810a4     # settlement toolbar list, 48-byte records; then the jump to the loop test ; 0x44c840-0x44c845
while item != 0 and u16[item + 0x8] != 0     # tested before each pass; kind 0 ends the list ; 0x44c858-0x44c861
    if button_id == sx16(i16[item + 0x6])                        ; 0x44c847-0x44c84d
        u16[item + 0xc] = u16[item + 0xc] | 0x4000     # disabled ; 0x44c84f
    end
    item = item + 0x30                                           ; 0x44c855
end
frame pop ebp; ret 4                                             ; 0x44c863-0x44c864
```
