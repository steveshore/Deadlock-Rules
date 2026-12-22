# 0x456cae BuildingProductionDialogDrawItem
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456cae |
| Name | BuildingProductionDialogDrawItem |
| Range | 0x456cae-0x456f35 647 sha256:dffac37dd79463d41a6aabb2ecdcb11bb40a7e244281ecc73e385f1c428c20d6 |
| System | 13 |
| File | 13_interface/0x456cae_BuildingProductionDialogDrawItem.md |
| Status | written |
| Build order | 7 |
| Tracker | 1920 |
| Rules | Assets: Buildings + B8; R1 |
| Arguments | stdcall ret 8; control_id:u16@[ebp+8] (WM_DRAWITEM wParam, low 16 bits: the control id); draw_item:ptr@[ebp+0xc] (WM_DRAWITEM long parameter: the draw-item record) |
| Returns | none (eax holds what the last call left) |
| Reads | draw_item+0x14:ptr control window; draw_item+0x18:ptr device context; draw_item+0x2c:i32 item data (queue place 0 to 3); 0x57eb40:ptr building record of the Building Production screen; building+0x4:i8 type; building+0x6:i8 race; building+0x23+place:i8 unit type queued; building+0x28+2 x place:i16 labor left of the queued unit (-1 while its materials are gathered); building+0x5c+0x2c x place+4 x resource:i32 materials gathered for the queued unit; 0x4979aa:i8 building table byte 6 portrait frame (40-byte rows from 0x4979a4); 0x48630c:group 000 portrait frame records, 16 bytes each (the address is used as a number); 0x498540:ptr unit table + 0 name text (24-byte rows, by unit type); 0x47fa78:ptr local player record (passed to 0x429547, which does not read it); 0x4a1098:ptr resource name texts (4 bytes per resource, read for 1 to 10); 0x57eb1c:i32 output of bar 4, the unit bar (bar outputs 0x57eb0c + 0x10); 0x4a11fc:ptr text 'No labor!'; 0x4a1200:ptr text 'turn'; 0x4a1204:ptr text 'turns'; 0x4a1208:ptr text 'Finished: No Room'; 0x4aeff7:text '%s\n'; 0x4aeffb:text '%d/%d %s'; 0x4aeffe:text '%d %s'; 0x4844ac:group 021 frame 0 record, minus button (+0x4 i16 width, +0x6 i16 height, +0x8 ptr pixels); 0x4844bc:group 021 frame 1 record, plus button (same fields) |
| Writes | none (local texts and the local price only) |
| Random | none |
| Calls | 0x43acea PaintingDrawInOwnerDrawnControl; 0x461e8c; 0x429547 PriceOfUnitType; 0x443684 MetalValueOfResourceAmounts; 0x45f37c; 0x456c74 UnitTypeListRowDraw; 0x43ade8 PanelPictureButtonDrawOnDeviceContext |
| Called by | 0x457aaa BuildingProductionDialogProcedure |
| Data | buildings.csv; units.csv |
| Tests |  |

## What it does

The WM_DRAWITEM step of Building Production (12500 and 12600): control 7 gets the building's portrait (building table byte 6, plus the race for Art Complex and City Center or 3 x race for the housing types), the minus buttons 53 to 57 and the plus buttons 63 to 67 their arrow pictures, and a Unit Queue row (control 6) the unit's icon with its name and a second line: for a unit still gathering materials the first of resources 1 to 10 whose gathered amount is below the unit's price, as 'have/need name' (iron as the metal value of all metal gathered, R1), else the turns left (B8), the labor left of this unit and of every unit ahead not still gathering, divided by the unit bar's output and rounded up: 'No labor!' at output 0, 'Finished: No Room' at 0 turns, '1 turn' or 'n turns'. Any other control is left alone.

## How it is used

Called by the dialog procedure 0x457aaa on WM_DRAWITEM (0x457b1f-0x457b25) with the control id and the draw-item record; the procedure then returns 1. The unit bar's output 0x57eb1c is the one worked out at the screen's current shares (0x457093, 0x45692e), and 0x456810 redraws the Unit Queue when it changes.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1f8; push ebx; push esi; push edi     # locals: unit_type at ebp - 4, row_text (256 bytes) at ebp - 0x104, second_line (128 bytes) at ebp - 0x184, material_text (64 bytes) at ebp - 0x1c4, price (13 32-bit numbers) at ebp - 0x1f8 ; 0x456cae-0x456cb9
ptr draw_item = argument 2     # the WM_DRAWITEM record: + 0x14 control window, + 0x18 device context, + 0x2c item data ; 0x456cba
u16 control_id = u16 argument 1     # the control id (low 16 bits of the message's wParam) ; 0x456cbd
if control_id == 6, go to unit_queue_row     # Unit Queue list (12500 only) ; 0x456cc1-0x456cc5
if control_id == 7, go to building_portrait     # the building's portrait ; 0x456ccb-0x456cce
if trunc16(control_id - 53) < 5 (unsigned), go to minus_button     # minus buttons 53 to 57; the add on the whole of eax leaves the low 16 bits as a 16-bit subtraction would ; 0x456cd0-0x456cd7
if trunc16(control_id - 63) < 5 (unsigned), go to plus_button     # plus buttons 63 to 67 ; 0x456cdd-0x456ce4
go to done     # any other control: nothing is drawn ; 0x456cea

building_portrait: ptr building = u32[0x57eb40] building_production_building     # building record of the Building Production screen ; 0x456cef
i32 building_type = sx8(i8[building + 0x4])     # type 1 to 34 ; 0x456cf4
i32 frame = sx8(i8[0x4979aa + building_type * 40])     # building table byte 6: portrait frame ; 0x456cf8-0x456cfb
if building_type == 22 or building_type == 33     # Art Complex, City Center ; 0x456d03-0x456d0b
    frame = frame + sx8(i8[u32[0x57eb40] + 0x6])     # + the building's race ; 0x456d0d-0x456d17
end
if building_type == 1 or building_type == 2 or building_type == 3     # Housing, Apartment Complex, Luxury Housing ; 0x456d19-0x456d26
    frame = frame + sx8(i8[u32[0x57eb40] + 0x6]) * 3     # + 3 x the building's race ; 0x456d28-0x456d35
end
PaintingDrawInOwnerDrawnControl 0x43acea(u32[draw_item + 0x14], u32[draw_item + 0x18], 0x48630c + (frame << 4 (wraps)))     # group 000 portrait frame record, 16 bytes each ; 0x456d37-0x456d47
go to done ; 0x456d4c

unit_queue_row: i32 slot = u32[draw_item + 0x2c]     # item data: queue place 0 to 3 ; 0x456d51
i32 unit_type = sx8(i8[u32[0x57eb40] + slot + 0x23])     # building + 0x23 + place: unit type queued there ; 0x456d54-0x456d5e
call 0x461e8c(row_text, 0x4aeff7 "%s\n", u32[0x498540 + unit_type * 24])     # C runtime sprintf: the unit type's name (unit table + 0) and a line break; cdecl, caller removes 12 bytes ; 0x456d61-0x456d7f
u8 second_line[0] = 0     # the second line starts empty ; 0x456d82
if u16[u32[0x57eb40] + slot * 2 + 0x28] == 0xffff     # labor left -1: the unit's materials are still being gathered ; 0x456d89-0x456d94
    PriceOfUnitType 0x429547(u32[0x47fa78], unit_type, price)     # price + 4 + 4 x k: amount of resource k ; 0x456d9a-0x456daa
    i32 resource = 1     # resources 1 (Food) to 10 (Art); credits (0) are not shown ; 0x456daf
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x456e25-0x456e28
        if resource == 4     # iron ; 0x456db4-0x456db7
            i32 have = MetalValueOfResourceAmounts 0x443684(u32[0x57eb40] + slot * 0x2c + 0x5c)     # the metal value of all metal gathered for this place (iron + 5 x steel + 5 x endurium + 10 x triidium) ; 0x456db9-0x456dcb
        else
            have = i32[u32[0x57eb40] + slot * 44 + resource * 4 + 0x5c]     # building + 0x5c + 0x2c x place + 4 x resource: amount gathered ; 0x456dcd-0x456dd9
        end
        if have < i32[price + 4 + resource * 4] (signed)     # the first material still short ; 0x456ddd-0x456de4
            call 0x461e8c(material_text, 0x4aeffb "%d/%d %s", have, i32[price + 4 + resource * 4], u32[0x4a1098 + resource * 4])     # C runtime sprintf "have/need name", for example "20/50 Iron"; cdecl, caller removes 20 bytes ; 0x456de6-0x456e06
            call 0x45f37c(second_line, material_text)     # C runtime strcat onto the empty second line; cdecl, caller removes 8 bytes ; 0x456e09-0x456e1c
            go to row_draw     # leaves the loop: only the first short material is shown ; 0x456e1f
        end
        resource = resource + 1 ; 0x456e24
    end
    go to row_draw     # nothing short: the second line stays empty ; 0x456e2a
else
    i32 unit_output = u32[0x57eb1c]     # output of bar 4 (unit building) at the screen's current shares (bar outputs 0x57eb0c + 0x10) ; 0x456e2f
    if unit_output != 0 ; 0x456e35-0x456e37
        i32 labor_ahead = 0 ; 0x456e3d
        i32 place = 0 ; 0x456e3f
        while place < slot (signed) ; 0x456e41-0x456e43, 0x456e61-0x456e63
            if u16[u32[0x57eb40] + place * 2 + 0x28] != 0xffff     # a unit ahead still gathering materials is left out ; 0x456e45-0x456e51
                labor_ahead = labor_ahead + sx16(i16[u32[0x57eb40] + place * 2 + 0x28]) ; 0x456e53-0x456e5e
            end
            place = place + 1 ; 0x456e60
        end
        i32 turns = (sx16(i16[u32[0x57eb40] + slot * 2 + 0x28]) + labor_ahead + unit_output - 1) / unit_output     # signed division, rounds toward zero, remainder dropped: the labor left of this unit and of the units ahead divided by the output, rounded up ; 0x456e65-0x456e75
        if turns == 0 ; 0x456e77-0x456e79
            call 0x461e8c(second_line, u32[0x4a1208] "Finished: No Room")     # C runtime sprintf with the text as the format; cdecl, caller removes 8 bytes; then to row_draw ; 0x456e7b-0x456e90
        else
            if turns == 1 ; 0x456e92-0x456e95
                ptr unit_word = u32[0x4a1200] "turn" ; 0x456e97-0x456e9d
            else
                unit_word = u32[0x4a1204] "turns" ; 0x456e9f
            end
            call 0x461e8c(second_line, 0x4aeffe "%d %s", turns, unit_word)     # C runtime sprintf, for example "3 turns" (no thousands commas); cdecl, caller removes 16 bytes; then to row_draw ; 0x456ea5-0x456ebb
        end
    else
        call 0x461e8c(second_line, u32[0x4a11fc] "No labor!")     # no unit output: C runtime sprintf with the text as the format; cdecl, caller removes 8 bytes ; 0x456ebd-0x456ecf
    end
end
row_draw: call 0x45f37c(row_text, second_line)     # C runtime strcat: "<unit name>\n<second line>"; cdecl, caller removes 8 bytes ; 0x456ed2-0x456ee5
UnitTypeListRowDraw 0x456c74(draw_item, unit_type, row_text)     # the local race's 32 x 32 icon of the unit type and the text ; 0x456ee8-0x456ef3
go to done ; 0x456ef8

minus_button: PanelPictureButtonDrawOnDeviceContext 0x43ade8(draw_item, u32[0x4844ac + 0x8], sx16(i16[0x4844ac + 0x4]), sx16(i16[0x4844ac + 0x6]))     # group 021 frame 0 record: pixels, width, height ; 0x456efa-0x456f0d
go to done ; 0x456f12
plus_button: PanelPictureButtonDrawOnDeviceContext 0x43ade8(draw_item, u32[0x4844bc + 0x8], sx16(i16[0x4844bc + 0x4]), sx16(i16[0x4844bc + 0x6]))     # group 021 frame 1 record: pixels, width, height ; 0x456f14-0x456f27
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x456f2c-0x456f32
```
