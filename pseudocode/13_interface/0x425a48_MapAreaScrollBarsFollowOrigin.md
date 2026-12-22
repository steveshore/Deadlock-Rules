# 0x425a48 MapAreaScrollBarsFollowOrigin
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425a48 |
| Name | MapAreaScrollBarsFollowOrigin |
| Range | 0x425a48-0x425a5b 19 sha256:3547ae1cbd78dc5108fdce7b9c0c3ea1cc27278ece1933b2f6efa42d26bb6e68 |
| System | 13 |
| File | 13_interface/0x425a48_MapAreaScrollBarsFollowOrigin.md |
| Status | written |
| Build order | 12 |
| Tracker | 841 |
| Rules | UI U4.1 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x425940 MapAreaScrollBarHorizontalMessage; 0x425841 MapAreaScrollBarVerticalMessage |
| Called by | 0x43532a WorldMapViewCenterOnTerritoryAtCell |
| Data | none |
| Tests |  |

## What it does

Calls the horizontal and then the vertical scroll bar handler with -1 (0x425940(-1), 0x425841(-1)); code 0xffff has no case in either, so each only sets both thumbs from the view origin (0x4256e1): the thumbs are set twice and nothing is moved or redrawn.

## How it is used

Its only caller, the world-view centering 0x43532a, calls it last, after setting the origin (0x435171 or 0x435205) and the selected territory (0x435117), so the scroll bar thumbs show the new origin. Draw order: none; with -1 neither handler reaches 0x43544b or 0x425168, so nothing below it draws.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x425a48-0x425a49
MapAreaScrollBarHorizontalMessage 0x425940(-1)     # code 0xffff has no case: only the thumbs are set (0x4256e1) ; 0x425a4b-0x425a4d
MapAreaScrollBarVerticalMessage 0x425841(-1)     # the same again: both thumbs set a second time ; 0x425a52-0x425a54
frame pop ebp; ret                                               ; 0x425a59-0x425a5a
```
