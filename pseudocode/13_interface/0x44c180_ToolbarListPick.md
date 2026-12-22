# 0x44c180 ToolbarListPick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c180 |
| Name | ToolbarListPick |
| Range | 0x44c180-0x44c1ef 111 sha256:f2b9cffff7b5ca4ffb46eaa12cfa794c4da22964dd3331450b1959e694b1d2d8 |
| System | 13 |
| File | 13_interface/0x44c180_ToolbarListPick.md |
| Status | written |
| Build order | 6 |
| Tracker | 1671 |
| Rules | UI U2.2 + F37.12 |
| Arguments | stdcall ret 4; toolbar_list:ptr@[ebp+8] (the world 0x480c84, settlement 0x4810a4 or battle 0x4814f4 toolbar list; 48-byte records) |
| Returns | none (eax is left as the last callee left it) |
| Reads | 0x577f8c:i32 toolbar height (0x20 picks the 22 x 22 icons); 0x48368c:group 4 frame list (16-byte frame records, + 0x8 ptr loaded picture), used when the toolbar is 0x20 high; 0x48188c:group 5 frame list (the same form), used otherwise; 0x499c20:u32 tutorial runs; toolbar record + 0x8 (u16 kind, 0 ends the list), + 0xa (i16 icon frame, -1 none) |
| Writes | 0x4816d4:ptr current toolbar list; toolbar record + 0x18 (ptr icon picture, set in every record whose icon frame is not -1); through 0x44c7a0 (tutorial): toolbar record + 0xc (u16 flags: 0x4000 disabled set on every item) |
| Random | none |
| Calls | 0x44c7a0 ToolbarButtonsEnableOnlyByIdentifier; 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x43be42 ToolbarListAndSpriteSetLoadForView |
| Data | sprite_groups.json |
| Tests |  |

## What it does

Makes the given toolbar list the current one: first gives every record whose icon frame (+0xa) is not -1 the loaded picture of that frame (+0x18), from group 4 (frame list 0x48368c, 22 x 22) when the toolbar is 32 high or else from group 5 (0x48188c, 30 x 30), frame 0's picture when that frame has none; then sets 0x4816d4 and, in the tutorial, disables every item (0x44c7a0(999), which no item's id matches), else just lays the toolbar out and draws it (0x44bf9e).

## How it is used

Called only by 0x43be42, the toolbar's list pick by view: view 1 the world list (at 0x43be58), 2 the settlement list (0x43be69), 3 the battle list (0x43be7a); so in the tutorial every view change disables every toolbar button (spec F37.12 .414072).

## Pseudocode

```
frame push ebp; mov ebp, esp; push esi ; 0x44c180-0x44c183
ptr toolbar_list = argument 1     # world 0x480c84, settlement 0x4810a4 or battle 0x4814f4 toolbar list ; 0x44c184
if u32[0x577f8c] == 0x20     # toolbar height ; 0x44c187-0x44c18e
{
    ptr frame_list = 0x48368c     # group 4 frame list, 22 x 22 icons ; 0x44c190-0x44c195
}
else
{
    ptr frame_list = 0x48188c     # group 5 frame list, 30 x 30 icons ; 0x44c197
}
ptr record = toolbar_list ; 0x44c19c
while record != 0 and u16[record + 0x8] != 0     # tested before each pass (the jump at 0x44c19e goes to the test first); the pointer is never 0, so only kind 0 ends the list ; 0x44c19e, 0x44c1bf-0x44c1c8
{
    if u16[record + 0xa] != 0xffff     # icon frame; -1 has no icon ; 0x44c1a0-0x44c1a5
    {
        i32 icon_frame = sx16(i16[record + 0xa]) ; 0x44c1a7
        ptr picture = ptr[frame_list + (icon_frame << 4) + 0x8]     # wraps; the frame record's (16 bytes) loaded picture ; 0x44c1ab-0x44c1ae
        if picture == 0 ; 0x44c1b2-0x44c1b4
        {
            picture = ptr[frame_list + 0x8]     # frame 0's picture ; 0x44c1b6
        }
        ptr[record + 0x18] = picture     # the record's icon picture ; 0x44c1b9
    }
    record = record + 0x30     # 48-byte toolbar records ; 0x44c1bc
}
ptr[0x4816d4] = toolbar_list     # current toolbar list ; 0x44c1ca
if u32[0x499c20] != 0     # tutorial runs ; 0x44c1d0-0x44c1d7
{
    ToolbarButtonsEnableOnlyByIdentifier 0x44c7a0(999)     # no item has id 999: every item disabled, then laid out and drawn ; 0x44c1d9-0x44c1e3
}
else
{
    ToolbarLayoutAndDraw 0x44bf9e() ; 0x44c1e5
}
frame pop esi; pop ebp; ret 4 ; 0x44c1ea-0x44c1ec
```
