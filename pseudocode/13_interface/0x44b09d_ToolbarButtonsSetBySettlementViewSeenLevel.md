# 0x44b09d ToolbarButtonsSetBySettlementViewSeenLevel
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44b09d |
| Name | ToolbarButtonsSetBySettlementViewSeenLevel |
| Range | 0x44b09d-0x44b0d5 56 sha256:187dc49f248cbb1680f2257480a982f1b1cdcc3e7805bfad26618997d6c1220f |
| System | 13 |
| File | 13_interface/0x44b09d_ToolbarButtonsSetBySettlementViewSeenLevel.md |
| Status | written |
| Build order | 6 |
| Tracker | 1653 |
| Rules |  + F37.12 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left as the last callee left it, or as the caller left it when 0x577f7c is 0) |
| Reads | 0x577f7c:ptr territory of the settlement view (0 changes nothing); 0x4dd920:i32 local player; territory + 0x66 + local player (i8 seen level 0 to 4) |
| Writes | through 0x44c7df: toolbar record +0xc (u16 flags: 0x4000 disabled cleared) in all three lists, then the toolbar laid out and drawn; through 0x44c83a: settlement toolbar record +0xc (u16 flags: 0x4000 disabled set) of the items with id 99 and 12, without a new layout |
| Random | none |
| Calls | 0x44c7df ToolbarAllListsButtonsEnable; 0x44c83a ToolbarSettlementButtonsDisableByIdentifier |
| Called by | 0x4362ca AllPlayersOrdersGive; 0x44b0d5 SettlementViewSetUpAtWorldCell |
| Data | none |
| Tests |  |

## What it does

When the settlement view has a territory (0x577f7c) and the local player sees it at level 4, enables every button of the three toolbar lists and lays the toolbar out and draws it (0x44c7df); when it sees it at a lower level, disables Demolish Building (id 99) and then Start Construction (id 12) in the settlement list (0x44c83a), leaving every other button as it was; with no territory it does nothing.

## How it is used

Called at the start of each turn's orders by AllPlayersOrdersGive 0x4362ca (at 0x4362e8, in the tutorial too; that caller lays the toolbar out and draws it at 0x4362fd) and by the settlement view's opening 0x44b0d5 (at 0x44b12e, only after a territory was put into 0x577f7c and only outside the tutorial, 0x44b125-0x44b12c; the list pick 0x43be42(2) at 0x44b150 then lays it out). Spec F37.12 .414072, UI U2.2 .157365.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x44b09d-0x44b09e
if u32[0x577f7c] != 0     # territory of the settlement view; with none, nothing changes ; 0x44b0a0-0x44b0a7
{
    ptr territory = ptr[0x577f7c] ; 0x44b0a9
    i32 local_player = i32[0x4dd920]     # local player ; 0x44b0ae
    i32 seen_level = sx8(i8[territory + local_player + 0x66])     # the local player's seen level of the territory, 0 to 4 ; 0x44b0b4
    if seen_level == 4 ; 0x44b0b9-0x44b0bc
    {
        ToolbarAllListsButtonsEnable 0x44c7df()     # every button of the three lists enabled, then the toolbar laid out and drawn ; 0x44b0be
        frame pop ebp; ret ; 0x44b0c3-0x44b0c4
    }
    else
    {
        ToolbarSettlementButtonsDisableByIdentifier 0x44c83a(99)     # Demolish Building (and the other settlement items of id 99); no new layout ; 0x44b0c5-0x44b0c7
        ToolbarSettlementButtonsDisableByIdentifier 0x44c83a(12)     # Start Construction ; 0x44b0cc-0x44b0ce
    }
}
frame pop ebp; ret ; 0x44b0d3-0x44b0d4
```
