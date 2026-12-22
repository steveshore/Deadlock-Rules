# 0x4252f4 StatsBarMoraleRedraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4252f4 |
| Name | StatsBarMoraleRedraw |
| Range | 0x4252f4-0x425361 109 sha256:a2353c5a9040d62a248c2213f6c69ec1427b0e60146e6eaa5b3e248ce1d20793 |
| System | 13 |
| File | 13_interface/0x4252f4_StatsBarMoraleRedraw.md |
| Status | written |
| Build order | 5 |
| Tracker | 828 |
| Rules | UI U2.4 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x4543dc returned it, or as the caller left it when View Stats Bar 0x47faf0 is not 0) |
| Reads | 0x47faf0:u32 View Stats Bar setting (not 0: nothing is done; 1 hidden, 2 battle replay); 0x477f1c:i32 Morale part left; 0x477f20:i32 Morale part top; 0x477f24:i32 Morale part width; 0x477f28:i32 Morale part height (stats-bar part 2, record 0x477ed4 + 2 x 32, rectangle at + 8); 0x4780ec-0x4780fc: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | none (its local rectangle only) |
| Random | none |
| Calls | 0x4245b5 StatsBarMoraleDraw; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x433690 SelectedUnitDisbandCommand; 0x4362ca AllPlayersOrdersGive; 0x444805 HousingFillCheat |
| Data | none |
| Tests |  |

## What it does

Unless the stats bar is off, draws the stats bar's Morale part again (0x4245b5), marks its rectangle of the map-area window for repainting without erasing and repaints the movie window (0x4543dc); 0x4245b5 has already done both for the same rectangle.

## How it is used

Called after a unit is disbanded (0x433690), at the start of each turn's orders (0x4362ca, after the Satellite Map and before the Research part 0x425361) and by the special code that fills the housing of the local player's territories (0x444805).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push esi; push edi     # locals: rectangle (16 bytes at [ebp-0x10]) ; 0x4252f4-0x4252fb
if u32[0x47faf0] != 0, return     # View Stats Bar off (1 hidden, 2 battle replay): jumps to the frame exit ; 0x4252fc-0x425303
copy 16 bytes from 0x4780ec to rectangle     # rep movsd of 4 32-bit values, all 0; every field is overwritten next ; 0x425305-0x425312
i32[rectangle + 0] = i32[0x477f1c]     # Morale part rectangle (stats-bar part 2 record 0x477ed4 + 2 x 32, + 8): left ; 0x425314-0x425319
i32[rectangle + 4] = i32[0x477f20]     # top                 ; 0x42531c-0x425321
i32[rectangle + 8] = i32[0x477f1c] + i32[0x477f24]     # right = left + width ; 0x425324-0x42532f
i32[rectangle + 0xc] = i32[0x477f20] + i32[0x477f28]     # bottom = top + height ; 0x425332-0x42533d
StatsBarMoraleDraw 0x4245b5()     # draws the part, invalidates the same rectangle and repaints the movie window itself ; 0x425340
InvalidateRect 0x465929(u32[0x4dd8cc] map_area_window, rectangle, 0)     # no erase ; 0x425345-0x425351
MovieWindowInvalidate 0x4543dc()     # repaints the movie window 0x4a75fc when it is open ; 0x425356
frame pop edi; pop esi; mov esp, ebp; pop ebp; ret           ; 0x42535b-0x425360
```
