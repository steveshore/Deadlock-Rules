# 0x424174 PlayerTurnBoxesDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x424174 |
| Name | PlayerTurnBoxesDraw |
| Range | 0x424174-0x42426d 249 sha256:6f783bbab68a00e78f03d3ecfcc416d8812b1e1d1812594d4261ee12ea278371 |
| System | 13 |
| File | 13_interface/0x424174_PlayerTurnBoxesDraw.md |
| Status | written |
| Build order | 2 |
| Tracker | 808 |
| Rules | UI U2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4dd918:u32 quit flag; 0x47fab0:i32 connection kind (-1 no network); 0x47fb48:i32 player count; 0x4dd8ec:i32 screen width; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4ed514:i8 player records + 8 turn done (0x25e-byte records from 0x4ed50c); 0x478030:i16 box palette entry by race, 7 values (ChCht 214, Cyth 206, Human 212, Maug 239, Re'lu 217, Tarth 218, Uva Mosk 219); 0x478054-0x478064: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4dd8cc:u32 map-area window handle (class XenoBackground) |
| Writes | none (its local rectangle; the pixels of screen surface 1, and the current surface and clip box through 0x439f66) |
| Random | none |
| Calls | 0x439f66 ScreenSurfaceSelectAsCurrent; 0x43a565 BoxFillByModeInClipBox; 0x43a1b8 BoxOutlineDrawInClipBox; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x4253ce MapAreaLayOutAgainAndRedraw; 0x4362ca AllPlayersOrdersGive; 0x445380 TakeBackEndTurnApply; 0x446463 ReceiveEndTurn; 0x4464b1 SendEndTurn |
| Data | none |
| Tests |  |

## What it does

In a network game, unless the program is quitting, draws on surface 1 a row of 12 x 8 boxes at the top right of the map area, one for each player slot in use, 16 pixels apart and filled with the race color; the bevel is raised while the player has not ended the turn and sunken once it has. Then it marks the strip of the map-area window for repainting and repaints the movie window (0x4543dc).

## How it is used

Runs after every layout of the map area (0x4253ce), at the start of each pass of the orders step (0x43631b) and at its end (0x43641b), and whenever an end of turn is sent, received or taken back (0x4464b1, 0x446463, 0x445380), so the boxes follow the players' state.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi     # locals: rectangle (16 bytes at [ebp-0x1c]) ; 0x424174-0x42417c
if u32[0x4dd918] quit_flag != 0, return     # jumps to the frame exit ; 0x42417d-0x424184
if i32[0x47fab0] connection_kind == -1, return     # no network game; jumps to the frame exit ; 0x42418a-0x424191
i32 row_width = i32[0x47fb48] player_count << 4     # 16 pixels a player ; 0x424197-0x42419f
i32 box_height = 8                                           ; 0x4241a2
i32 row_left = i32[0x4dd8ec] screen_width - row_width - 4    ; 0x4241a9-0x4241b4
i32 box_top = 1                                              ; 0x4241b7
ScreenSurfaceSelectAsCurrent 0x439f66(1)     # surface 1, the map picture; the clip box becomes the whole surface ; 0x4241bc-0x4241be
i32 player = 0     # player slot                             ; 0x4241c3
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x424220-0x424223
    if i8[0x4ed50d + player * 0x25e] > 0 (signed)     # player type; 0 or below: slot not in use ; 0x4241c5-0x4241d3
        i32 box_left = row_left + player * 16     # placed by the slot, not by a count of the slots in use ; 0x4241d5-0x4241da
        i32 race = sx8(i8[0x4ed50e + player * 0x25e])        ; 0x4241dd-0x4241e3
        i32 color = sx16(i16[0x478030 + race * 2])     # palette entry of the race: 214, 206, 212, 239, 217, 218, 219 ; 0x4241eb
        BoxFillByModeInClipBox 0x43a565(box_left, box_top, 12, box_height, color, 1)     # mode 1: plain fill ; 0x4241f3-0x4241fd
        i32 turn_done = sx8(i8[0x4ed514 + player * 0x25e])   ; 0x424204-0x42420a
        BoxOutlineDrawInClipBox 0x43a1b8(box_left, box_top, 12, box_height, turn_done, 2)     # mode 2: a bevel, raised when turn_done is 0, sunken otherwise ; 0x424202, 0x424212-0x42421a
    end
    player = player + 1                                      ; 0x42421f
end
copy 16 bytes from 0x478054 to rectangle     # rep movsd of 4 32-bit values, all 0; every field is overwritten next; esi is saved round the copy ; 0x424225-0x424235
i32[rectangle + 0] = row_left     # left                     ; 0x424236-0x424239
i32[rectangle + 4] = box_top     # top                       ; 0x42423c
i32[rectangle + 8] = row_left + row_width + 1     # right    ; 0x42423f-0x424246
i32[rectangle + 0xc] = box_top + box_height + 1     # bottom, 10 ; 0x424249-0x42424d
InvalidateRect 0x465929(u32[0x4dd8cc] map_area_window, rectangle, 0)     # no erase ; 0x424250-0x42425c
MovieWindowInvalidate 0x4543dc()     # repaints the movie window 0x4a75fc when it is open ; 0x424261
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret  ; 0x424266-0x42426c
```
