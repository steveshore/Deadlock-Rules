# 0x4242c8 StatsBarResearchDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4242c8 |
| Name | StatsBarResearchDraw |
| Range | 0x4242c8-0x42455c 660 sha256:ad2b73fb4fd0008c3f79ff84a6c8013130545da1e575dfc1994f9e442ec87ef8 |
| System | 14 |
| File | 14_graphics/0x4242c8_StatsBarResearchDraw.md |
| Status | written |
| Build order | 17 |
| Tracker | 810 |
| Rules | UI U2.4 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 0x4543dc returned it, or as the test of 0x47faf0 left it) |
| Reads | 0x47faf0:u32 View Stats Bar off (stats bar hidden; nothing is drawn); 0x477f3c:i32 Research part left; 0x477f40:i32 Research part top; 0x477f44:i32 Research part width; 0x477f48:i32 Research part height (stats-bar part 3, record 0x477ed4 + 3 x 32, rectangle at + 8); 0x47807c-0x47808c: 16 bytes, all 0, copied into the local rectangle and then overwritten; 0x4dd920:u32 local player number; 0x4df1a8: 128 x 64 background picture (bitmap resource 2), passed as an address; 0x4836ac: SPRITELG.DAT frame record of the research icon (22 x 22), passed as an address; 0x478154: text 'A' used to measure the text height; 0x47fa78:ptr local player record, + 0 (i8 player number), + 0x3a (i8 current research, 0 = Nothing); 0x498be4: technology table (40-byte records), passed as record address; 0x498bea:i16 technology table + 6 points invested, value per player number (indexed); 0x498bf8:ptr technology table + 0x14 name text (indexed); technology record + 0x1e (i16 cost, through 0x44dd41); 0x478064-0x47807c:i32 six stripe shade steps 3, 2, 0, 1, 2, 4; summary + 0x10 (i32 research points this turn, from ColonySummaryBuild); 0x4dd8cc:u32 background (main) window |
| Writes | none (draws on the current drawing surface; its locals only) |
| Random | none |
| Calls | 0x43f4b5 ColonySummaryBuild; 0x439eda ClipBoxSetInsideSurface; 0x43b0c1 BoxFillWithTiledPicture; 0x42426d StatsBarIconReadAndDrawCentered; 0x44f95f TextVerticalCenteringOffset; 0x44faf7 TextDraw; 0x43a565 BoxFillByModeInClipBox; 0x44dd41 TechnologyResearchCost; 0x43a1b8 BoxOutlineDrawInClipBox; 0x465929; 0x4543dc MovieWindowInvalidate |
| Called by | 0x425361 StatsBarResearchRedraw; 0x4253ce MapAreaLayOutAgainAndRedraw; 0x45af0f ResearchDialogCommand |
| Data | technologies.csv |
| Tests |  |

## What it does

Draws the Research part of the stats bar, unless the stats bar is hidden: the background picture tiled over the part, the research icon centered in a 24-pixel box at the left, the current research's name 32 pixels in (palette 255, centered down the top 12 pixels; 'Nothing' when there is none), and below it a 12-pixel bar box filled with palette 0 holding two bars of six 2-pixel stripes: first the projected share min(100, invested x 100 / cost + points this turn x 100 / cost) in shades 0xe5 + 3, 2, 0, 1, 2, 4, then over it the invested share min(100, invested x 100 / cost) in shades 0xea + the same steps, each bar width = share x box width / 100 and left out when 0; then a sunken bevel round the bar box, and it invalidates the part and repaints the advisor window. Every division is signed and rounds toward zero; the products keep their lower 32 bits.

## How it is used

Draws the same panel, the Research part (part 3) of the stats bar, for all three callers: 0x425361 (redraw of the Research part alone, which then invalidates the part and runs 0x4543dc once more), 0x4253ce (layout and redraw of the whole main window, only while the stats bar is shown) and 0x45af0f (the Research dialog's commands: on OK, after the chosen technology is set with 0x445e48, before EndDialog).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x308; push ebx; push esi; push edi     # locals: summary (0x78 bytes at [ebp-0x308]), rect (16 bytes at [ebp-0x290]), frame_buffer ([ebp-0x280]) ; 0x4242c8-0x4242d3
if u32[0x47faf0] != 0, return     # View Stats Bar off: jumps to the frame exit at 0x424555 ; 0x4242d4-0x4242db
i32 x = u32[0x477f3c]     # Research part rectangle (stats-bar part 3 record 0x477ed4 + 3 x 32, + 8): left ; 0x4242e1
i32 y = u32[0x477f40]     # top ; 0x4242e7
i32 width = u32[0x477f44]                                        ; 0x4242ed-0x4242f2
i32 height = u32[0x477f48]                                       ; 0x4242f5
copy 16 bytes from 0x47807c to rect     # rep movsd of 4 32-bit values, all 0; every field is overwritten next ; 0x4242fb-0x424310
u32[rect + 0] = x     # left ; 0x424311
u32[rect + 4] = y     # top ; 0x424317
u32[rect + 8] = width + x     # right ; 0x42431d-0x424322
u32[rect + 0xc] = height + y     # bottom ; 0x424328-0x42432b
ColonySummaryBuild 0x43f4b5(summary, u32[0x4dd920])     # local player number ; 0x424331-0x42433e
ClipBoxSetInsideSurface 0x439eda(x, y, width + 1, height + 1)     # set the drawing clip box ; 0x424343-0x42434e
BoxFillWithTiledPicture 0x43b0c1(0x4df1a8, rect, 0x80, 0x40)     # tile the 128 x 64 background picture over rect ; 0x424353-0x424366
StatsBarIconReadAndDrawCentered 0x42426d(x, y, 0x18, height, 0x4836ac, frame_buffer)     # SPRITELG.DAT frame record 0x4836ac (22 x 22) read into frame_buffer and drawn centered in a box 24 wide at the left edge ; 0x42436b-0x42437c
x = x + 0x20                                                     ; 0x424381
ptr player_record = u32[0x47fa78]     # local player record ; 0x424389
TextDraw 0x44faf7(x, y + TextVerticalCenteringOffset 0x44f95f(0xc, "A"), u32[0x498bf8 + sx8(i8[player_record + 0x3a]) * 0x28], 0xff)     # name (+0x14) of the current research (+0x3a; 0 gives "Nothing"), centered down a 12-pixel band, palette 255 ; 0x424384, 0x42438e-0x4243ac
y = y + 0xc                                                      ; 0x4243b1
width = width - 0x20                                             ; 0x4243b4
height = 0xc                                                     ; 0x4243b8
BoxFillByModeInClipBox 0x43a565(x, y, width, height, 0, 1)     # box fill mode 1: palette 0 ; 0x4243bd-0x4243c7
i32 technology = sx8(i8[u32[0x47fa78] + 0x3a])     # current research ; 0x4243cc-0x4243d5
if technology > 0 (signed)     # else no bars ; 0x4243d8-0x4243dc
    i32 cost = TechnologyResearchCost 0x44dd41(u32[0x47fa78], 0x498be4 + technology * 0x28)     # research cost: sx16 of technology record + 0x1e ; 0x4243e2-0x4243fd
    i32 invested = sx16(i16[0x498bea + technology * 0x28 + sx8(i8[u32[0x47fa78] + 0]) * 2])     # technology record + 6: points invested, 16-bit value per player number ; 0x4243ff-0x424418
    i32 points = i32[summary + 0x10]     # research points this turn ; 0x42441b-0x424421
    i32 done_percent = lower32(invested * 0x64) / cost     # signed, rounds toward zero; no test for cost 0 ; 0x424424-0x42442b
    i32 total_percent = lower32(points * 0x64) / cost + done_percent     # signed, rounds toward zero ; 0x42442e-0x424438
    if done_percent > 0x64 (signed), done_percent = 0x64     # through the locals [ebp-0x1c] and the address chosen ; 0x42443b-0x424454
    if total_percent > 0x64 (signed), total_percent = 0x64     # through [ebp-0x20] ; 0x424457-0x424470
    i32 total_width = lower32(total_percent * width) / 0x64     # signed, rounds toward zero (cdq drops the upper half of the product) ; 0x424473-0x424481
    i32 done_width = lower32(done_percent * width) / 0x64     # signed, rounds toward zero ; 0x424484-0x424492
    if total_width != 0                                          ; 0x424495-0x424499
        i32 stripe_height = (height + 5) / 6     # signed, rounds toward zero: 2 ; 0x42449b-0x4244a6
        i32 stripe = 0                                           ; 0x4244a9-0x4244ab
        i32 stripe_y = y                                         ; 0x4244ae
        while stripe < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4244db-0x4244df
            BoxFillByModeInClipBox 0x43a565(x, stripe_y, total_width, stripe_height, u32[0x478064 + stripe * 4] + 0xe5, 1)     # box fill mode 1: palette 0xe5 + 3, 2, 0, 1, 2, 4 ; 0x4244b1-0x4244cd
            stripe = stripe + 1                                  ; 0x4244d2
            stripe_y = stripe_y + stripe_height                  ; 0x4244d5-0x4244d8
        end
    end
    if done_width != 0                                           ; 0x4244e1-0x4244e5
        i32 done_stripe_height = (height + 5) / 6     # signed, rounds toward zero: 2 ; 0x4244e7-0x4244f2
        i32 done_stripe = 0                                      ; 0x4244f5-0x4244f7
        i32 done_stripe_y = y                                    ; 0x4244fa
        while done_stripe < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x424527-0x42452b
            BoxFillByModeInClipBox 0x43a565(x, done_stripe_y, done_width, done_stripe_height, u32[0x478064 + done_stripe * 4] + 0xea, 1)     # box fill mode 1: palette 0xea + 3, 2, 0, 1, 2, 4, over the first bar ; 0x4244fd-0x424519
            done_stripe = done_stripe + 1                        ; 0x42451e
            done_stripe_y = done_stripe_y + done_stripe_height   ; 0x424521-0x424524
        end
    end
end
BoxOutlineDrawInClipBox 0x43a1b8(x, y, width, height, 1, 2)     # rectangle outline mode 2, flag 1: sunken bevel round the bar box ; 0x42452d-0x424537
InvalidateRect 0x465929(u32[0x4dd8cc], rect, 0)     # background window, the whole part ; 0x42453c-0x42454b
MovieWindowInvalidate 0x4543dc()     # repaint the movie window 0x4a75fc when it is open ; 0x424550
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x424555-0x42455b
```
