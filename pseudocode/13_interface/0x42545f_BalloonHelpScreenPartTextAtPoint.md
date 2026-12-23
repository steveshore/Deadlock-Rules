# 0x42545f BalloonHelpScreenPartTextAtPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42545f |
| Name | BalloonHelpScreenPartTextAtPoint |
| Range | 0x42545f-0x42568e 559 sha256:8fdd13cbf785c8448e988f0d93af25d188b661e5fdd1e952ff9418b6cb525ff8 |
| System | 13 |
| File | 13_interface/0x42545f_BalloonHelpScreenPartTextAtPoint.md |
| Status | written |
| Build order | 2 |
| Tracker | 831 |
| Rules | F37.10 |
| Arguments | stdcall ret 4; cursor_point:ptr@[ebp+8] (the cursor's point in screen coordinates: i32 x at + 0, i32 y at + 4; the caller passes the GetCursorPos result 0x4bf6f0) |
| Returns | ptr@eax the balloon text for the screen part under the point: the text buffer 0x4e11a8 (satellite view, stockpile box) or a fixed text from the slots 0x4a1a7c-0x4a1a88 (population and technology bars); 0 for no text (no background window, no part or the map area, the battle view, the left 32 pixels of the two bars, a gap between stockpile icons, the unhappy end of the population bar when there are no unhappy colonists) |
| Reads | 0x4dd8cc:u32 background window (0: no text); 0x47810c:i32 and 0x478110:i32 a point (0, 0) copied into the local point and overwritten at once; 0x47fa9c:u32 view (the satellite text only in 0 world or 1 settlement); 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 400 a row); 0x4f241e: territory records, 0x6ce bytes each, + 0x20 i8 owner (-1 nobody), + 0x21 i8 terrain, + 0x66 i8 seen level by player number; 0x4dd920:u32 local player number; 0x4ed50e:i8 player records + 2 race (0x25e bytes each, indexed by the owner); 0x4a1068:ptr race name texts (by race); 0x4a1084:ptr terrain name texts (by terrain); 0x4a1098:ptr resource name texts (by resource number, 0 Money to 10 Art); 0x4a1a6c:ptr text '%s\nOwned by: Nobody'; 0x4a1a70:ptr text '%s\nOwned by: %s'; 0x4a1a74:ptr text '%s\nOwned by: Unknown'; 0x4a1a78:ptr text '%s stockpile'; 0x4a1a7c:ptr text 'Unhappy Colonists'; 0x4a1a80:ptr text 'Happy Colonists'; 0x4a1a84:ptr text 'Current Research Project'; 0x4a1a88:ptr text 'Research Progress'; 0x4bf6a0:i32 stockpile icon left edge inside the production part (10, by slot, kept by the part's drawing 0x4247b3); 0x4bf6c8:i32 stockpile icon top edge inside the part (10, by slot); 0x477f7c:u32 stockpile slot table 0x477f74 + 8 resource (16 bytes a slot, indexed); 0x47fa78:ptr local player record, + 0 (i8 player number); 0x477f48:i32 Research part height |
| Writes | 0x4e11a8:text text buffer (the satellite and stockpile texts, through the C runtime sprintf 0x461e8c) |
| Random | none |
| Calls | 0x465953; 0x424ff8 MainWindowPartAtPoint; 0x44b740 WorldMapViewSatellitePointToCell; 0x461e8c; 0x42455c PlayerHappyAndUnhappyColonistIconsTotal |
| Called by | 0x4261de BalloonHelpTextAtPoint |
| Data | strings.json#tables.string_pointers |
| Tests |  |

## What it does

Gives the balloon help text of the stats-bar or satellite part under the cursor: on the satellite view the cell's terrain name and 'Owned by:' Unknown (local seen level below 1), Nobody (owner -1) or the owner's race name; on the population (morale) bar, from 32 pixels in, 'Happy Colonists' before 92 pixels and 'Unhappy Colonists' from there only when the local player has unhappy colonists; on the technology bar, from 32 pixels in, 'Current Research Project' in the upper half and 'Research Progress' in the lower half (half the part height, rounded toward zero); on the stockpile box '<resource> stockpile' for the first slot whose 24 x 24 icon square holds the point. Anything else gives 0.

## How it is used

The balloon text routine 0x4261de calls it with the cursor point after the toolbar's tooltip names (0x44c701) give none, and goes on to the landing-site text (0x45cda6) when it returns 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20                 ; 0x42545f-0x425462
ptr cursor_point = argument 1     # the cursor's point in screen coordinates (x at + 0, y at + 4) ; 0x425465
if u32[0x4dd8cc] == 0     # background window not made yet ; 0x425468-0x42546f
    go to no_text                                             ; 0x42546f
end
i32 point_x = u32[0x47810c]     # 0: overwritten at once below; point_x at [ebp-8] and point_y at [ebp-4] are one 8-byte point ; 0x425475-0x42547b
i32 point_y = u32[0x478110]     # 0: overwritten at once below; point_x at [ebp-8] and point_y at [ebp-4] are one 8-byte point ; 0x42547e-0x425484
point_x = i32[cursor_point]                                   ; 0x425487-0x425489
point_y = i32[cursor_point + 4]                               ; 0x42548c-0x42548f
MapWindowPoints 0x465953(0, u32[0x4dd8cc], address of point_x, 1)     # from the screen into the background window's client coordinates ; 0x425492-0x4254a0
i32 part = MainWindowPartAtPoint 0x424ff8(point_x, point_y, address of i32 inside_x, address of i32 inside_y)     # inside_x, inside_y: the point less the part's left and top edges ; 0x4254a5-0x4254b3
if part > 4 (unsigned)     # -1 (no part, or the battle view) ; 0x4254b8-0x4254bb
    go to no_text                                             ; 0x4254bb
end
switch part (table 0x4254c8): case 0 -> no_text; case 1 -> satellite; case 2 -> population; case 3 -> research; case 4 -> stockpile ; 0x4254c1
# table 0x4254c8, 20 bytes (jump); the jmp 0x425686 right after the table (0x4254dc) is reached by nothing

# part 1, the satellite view: the territory's terrain and its owner
satellite: WorldMapViewSatellitePointToCell 0x44b740(inside_x, inside_y, address of i32 column, address of i32 row) ; 0x4254e1-0x4254ef
if u32[0x47fa9c] != 0 and u32[0x47fa9c] != 1     # view: only the world (0) or settlement (1) view ; 0x4254f4-0x425504
    go to no_text                                             ; 0x425504
end
ptr territory = 0x4f241e + sx16(i16[0x4ee5a0 + row * 400 + column * 10]) * 0x6ce     # the cell's territory number, then its record (0x6ce bytes each) ; 0x42550a-0x425525
i32 seen_level = sx8(i8[territory + 0x66 + u32[0x4dd920]])     # the local player's seen level of the territory ; 0x42552b-0x425531
if seen_level - 1 < 0 (signed)     # seen level 0 (or below) ; 0x425536-0x425537
    call 0x461e8c(0x4e11a8, u32[0x4a1a74], u32[0x4a1084 + sx8(i8[territory + 0x21]) * 4])     # C runtime sprintf(text_buffer, "%s\nOwned by: Unknown", terrain name of territory + 0x21) ; 0x425599-0x4255b4
else
    if sx8(i8[territory + 0x20]) + 1 == 0     # owner -1: nobody ; 0x425539-0x42553e
        call 0x461e8c(0x4e11a8, u32[0x4a1a6c], u32[0x4a1084 + sx8(i8[territory + 0x21]) * 4])     # C runtime sprintf(text_buffer, "%s\nOwned by: Nobody", terrain name) ; 0x425540-0x42555b
    else
        i32 owner_race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e])     # player record + 2 race of the owner ; 0x425560-0x42556a
        call 0x461e8c(0x4e11a8, u32[0x4a1a70], u32[0x4a1084 + sx8(i8[territory + 0x21]) * 4], u32[0x4a1068 + owner_race * 4])     # C runtime sprintf(text_buffer, "%s\nOwned by: %s", terrain name, race name) ; 0x425572, 0x425579-0x425594
    end
    go to text_buffer_made     # the two jumps of the owned branches ; 0x42555e, 0x425597
end
text_buffer_made: return 0x4e11a8     # text_buffer ; 0x4255b7-0x4255bc

# part 4, the stockpile box: the stockpile icon under the point
stockpile: i32 slot = 0                                       ; 0x4255c1
while slot < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x425624-0x425627
    if i32[0x4bf6a0 + slot * 4] <= inside_x (signed) and i32[0x4bf6a0 + slot * 4] + 0x18 > inside_x (signed) and i32[0x4bf6c8 + slot * 4] <= inside_y (signed) and i32[0x4bf6c8 + slot * 4] + 0x18 > inside_y (signed)     # inside the slot's 24 x 24 icon square ; 0x4255c3-0x4255f7
        i32 resource = u32[0x477f7c + slot * 16]     # the slot's resource ; 0x4255f9-0x4255fc
        call 0x461e8c(0x4e11a8, u32[0x4a1a78], u32[0x4a1098 + resource * 4])     # C runtime sprintf(text_buffer, "%s stockpile", resource name) ; 0x425602-0x425619
        return 0x4e11a8     # text_buffer ; 0x42561c-0x425621
    end
    slot = slot + 1                                           ; 0x425623
end
go to no_text                                                 ; 0x425629

# part 2, the population bar
population: if inside_x < 0x20 (signed)     # the left 32 pixels give no text ; 0x42562b-0x42562f
    go to no_text                                             ; 0x42562f
end
if inside_x < 0x5c (signed)                                   ; 0x425631-0x425635
    return u32[0x4a1a80]     # "Happy Colonists" ; 0x42565a-0x42565f
end
PlayerHappyAndUnhappyColonistIconsTotal 0x42455c(sx8(i8[u32[0x47fa78]]), address of i32 happy_total, address of i32 unhappy_total)     # the local player's totals over its territories ; 0x425637-0x425648
if unhappy_total == 0                                         ; 0x42564d-0x425651
    go to no_text                                             ; 0x425651
end
return u32[0x4a1a7c]     # "Unhappy Colonists" ; 0x425653-0x425658

# part 3, the technology (research) bar
research: if inside_x < 0x20 (signed)     # the left 32 pixels give no text ; 0x425661-0x425665
    go to no_text                                             ; 0x425665
end
i32 half_height = i32[0x477f48] / 2     # Research part height; rounds toward zero (sar, then the shifted-out bit added back when negative) ; 0x425667-0x425670
if half_height > inside_y (signed)     # the upper half ; 0x425673-0x425676
    return u32[0x4a1a84]     # "Current Research Project" ; 0x425678-0x42567d
end
return u32[0x4a1a88]     # "Research Progress" ; 0x42567f-0x425684

no_text: return 0                                             ; 0x425686
frame mov esp, ebp; pop ebp; ret 4                            ; 0x425688-0x42568b
```
