# 0x4586fe StatisticsDialogListRowDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4586fe |
| Name | StatisticsDialogListRowDraw |
| Range | 0x4586fe-0x458d43 1605 sha256:4afcaff229b46c6554a01a15c2076d45c8d7d626d55774c1943488f679bd0268 |
| System | 13 |
| File | 13_interface/0x4586fe_StatisticsDialogListRowDraw.md |
| Status | written |
| Build order | 17 |
| Tracker | 1941 |
| Rules | UI U6.3 + F37.9; F23.6 |
| Arguments | stdcall ret 0xc; dialog:u32@[ebp+8] (the Statistics dialog window; never read); control:u32@[ebp+0xc] (wParam, the control id; never read); item:ptr@[ebp+0x10] (the DRAWITEMSTRUCT of WM_DRAWITEM) |
| Returns | none (eax is left as the last call returned; the dialog procedure 0x458d61 returns 1 itself) |
| Reads | item+0x8:i32 itemID (-1: empty list, nothing drawn); item+0x10:u32 itemState (passed to 0x43a978: bit 0 selected); item+0x1c:i32 rcItem.left; item+0x24:i32 rcItem.right; item+0x2c:u32 itemData (kind bit and numbers set by 0x45803b: 0x80000000 colony, 0x40000000 territory, 0x20000000 building, 0x08000000 materials, 0x04000000 technologies, 0x02000000 research, 0x10000000 unit); 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x4ed50e:i8 player records + 2 race; 0x4ed517:i8 player records + 0xb colony-wide tax level; 0x4ed518:i32 player records + 0xc credits; 0x4ed546:i8 player records + 0x3a technology being researched; 0x57e854:i32 finished City Center count per player (7, 4 x player); 0x4a1068:ptr race name texts (one per race); 0x4a14ac:ptr text '%s commander\nCities Built: %d'; 0x4a14b0:ptr text '%s, %d Cr. %s Tax:%d'; 0x4a14b4:ptr text '%s %d/%d Pop. %d Morale'; 0x4a14b8:ptr text 'Construction Site'; 0x4a14bc:ptr text 'Stock :%d\nProduction:%+d'; 0x4a14c0:ptr text 'Never'; 0x4a14c4:ptr text 'No Project'; 0x4a14c8:ptr text 'Current Project: %s\nETA: %s'; 0x4a11f0:ptr text '1 turn' (used as the format); 0x4a11f4:ptr text '%s turns'; 0x4af05a:text '%s'; 0x4af05d:text '%s\n'; 0x4af061:text '%s\t%s\n%s\t%s'; 0x4af067:text '%s\t%s' (the tail of 0x4af061); 0x4d1d14:u32 developer see-all switch; 0x4dd920:u32 local player; 0x47fa78:ptr local player record (+ 0x3a i8 technology being researched); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number; record = 0x4f241e + 0x6ce x territory number); territory+0 name text; territory+0x20:i8 owner (-1 none); territory+0x27:i8 morale; territory+0x30:i16 population; territory+0x3a+4m:i32 stock of material m; territory+0x66+player:i8 seen level of the local player; territory+0x154+32 x square:ptr building on the square; territory+0x140+32 x square: the square as remembered at the last step 7: +0x19 i8 remembered race, +0x1a i8 remembered type, +0x1b u8 remembered labor (not 0: unfinished), +0x1d i8 remembered workers; building+0x4:i8 type; building+0x6:i8 race (picture variant); building+0x18:i8 workers; 0x4979a4:ptr building table + 0 name text (40-byte records, indexed by type); 0x4979aa:i8 building table byte 6 icon frame (indexed by type); 0x498bf8:ptr technology table + 0x14 name text (40-byte records, indexed by technology); 0x57eb5c:shared colony summary, 0x78 bytes (the address is used as a number); 0x57eba8:i32 shared colony summary + 0x4c + 4m net change of material m; 0x4af020-0x4af04c:u32 icon frame in group 8 of each material 0 to 10 (0, 2, 1, 0, 9, 7, 4, 3, 5, 8, 6); 0x48276c:frame records of sprite group 8, resource icons, 16 bytes each (the address is used as a number); 0x4844dc:frame records of sprite group 1, building icons and race portraits, 16 bytes each (the address is used as a number); 0x4848cc:group 1 frame 63, the first race portrait (0x4844dc + 63 x 16; the address is used as a number); 0x483fcc:frame 0 of the small event pictures (the frame list after group 17; the address is used as a number); 0x48401c:frame 5 of the small event pictures (the address is used as a number); unit+0x6:i8 type; unit+0x8:i8 owner; unit+0xb name text; unit+0x24:i8 battle order; unit+0x25:i8 mission; unit+0x2a:i16 experience level; 0x4a1834:ptr experience level names (by unit + 0x2a); 0x4aec58:ptr mission names (20, missions 0 to 19); 0x4aeca8:ptr battle order names (19, orders 0 to 18) |
| Writes | item+0x1c:i32 rcItem.left (+ 40 before the icon of a building, materials, technologies, research or unit entry; + half of what is left of the row before a second material; 0x45866a then moves it 40 further and the top (item + 0x20) 12 down); 0x57eb5c-0x57ebd4:shared colony summary of 0x78 bytes, cleared by memset 0x45f34c and filled by 0x43f3b8 for a territory or materials entry (read back only by the materials entry); stack: text[512] at local_0x218; summary[0x78] at local_0x290 (filled by 0x43f4b5, never read); turns_text[16] at local_0x2a0; number_text[16] at local_0x2b0; race at local_0x4; happy at local_0x8; unhappy at local_0xc; territory at local_0x10 and local_0x18; workers at local_0x14; through callees: territory+0x670 wanted levels and +0x69c forecasts (0x43f3b8, for the drawn territory, or every territory of the local colony through 0x43f4b5); the local player's +0x3c research points (0x43f4b5) |
| Random | none |
| Calls | 0x461e8c; 0x440114 HappyAndUnhappyColonistIcons; 0x45f34c; 0x43f3b8 ColonySummaryAddTerritory; 0x43f788 HousingRoomOfTerritory; 0x43a978 PanelPictureListItemDrawOnDeviceContext; 0x45866a StatisticsDialogColonistFiguresRowDraw; 0x45f37c; 0x43f4b5 ColonySummaryBuild; 0x44dd4f TechnologyResearchTurnsToComplete; 0x441405 NumberToTextWithThousandsCommas; 0x4454cd UnitFindByNumber; 0x430b24 UnitIconFrameRecord |
| Called by | 0x458d61 StatisticsDialogProcedure |
| Data | buildings.csv; technologies.csv; races.csv; units.csv; strings.json#tables.string_pointers; strings.json#tables.code_literals; strings.json#tables.pointer_tables; sprite_groups.json#groups; sprite_groups.json#lists_without_group_entry |
| Tests |  |

## What it does

Draws one row of the Statistics dialog's owner-drawn list from its item data, a 40 x 40 icon with its text to the right (0x43a978, tabs expanded): a colony (race portrait, '<race> commander' and Cities Built, or with the developer see-all switch '<race>, n Cr. <technology> Tax:n'); a territory (owner's portrait or frame 5 of the small event pictures, '<name> population/housing room Pop. morale Morale' and its happy and unhappy colonists from 0x45866a); a building (group 1 icon by type plus race variant, or Construction Site below seen level 4 for a square remembered unfinished, its name and its workers); two materials of a territory (icon, stock and net change; no list entry of this kind is ever made); two technologies' names; a research entry ('Current Project: <technology>\nETA: <turns>', the turns of the local colony's own project: '1 turn', 'n turns', 'Never' at 0, 'No Project' below 0); or a unit (icon, name and experience, plus mission and battle order for the local player's own). Every row but a colony or territory row is moved 40 pixels right before its icon is drawn.

## How it is used

Called only by the Statistics dialog procedure 0x458d61 for WM_DRAWITEM (0x2b) with (dialog, control id, DRAWITEMSTRUCT), for each row Windows repaints; the procedure then returns 1. Draw order: the routine draws no random number itself, and 0x440114, 0x43f788, 0x43a978, 0x45866a, 0x44dd4f, 0x441405, 0x4454cd and 0x430b24 draw none; it reaches 0x42a312 (territory production) only as a forecast (second argument 0) through 0x43f3b8 ColonySummaryAddTerritory for a territory row with an owner and a materials row, and through 0x43f4b5 ColonySummaryBuild > 0x43f3b8 (once per territory of the local colony) for a research row: that forecast skips its only draw, the Art roll at 0x42a497 (0x440678 RandomBelowLimit, second generator; skipped at 0x42a47c), so that path draws no random number. A territory row never reads the summary it fills; the call only refreshes that territory's forecasts and wanted levels.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2b0; push ebx; push esi; push edi ; 0x4586fe-0x458709
# stack: u8 text[512] at local_0x218 (the row's text), u8 summary[0x78] at local_0x290 (research entry), u8 turns_text[16] at local_0x2a0, u8 number_text[16] at local_0x2b0
ptr item = argument 3     # the DRAWITEMSTRUCT of WM_DRAWITEM: + 0x8 itemID, + 0x10 itemState, + 0x1c rcItem.left, + 0x24 rcItem.right, + 0x2c itemData ; 0x45870a
ptr picture = 0     # frame record of the row's icon; 0 = no icon at the shared draw below ; 0x45870d
u32 item_data = u32[item + 0x2c]     # itemData set by 0x45803b: a kind bit and its numbers ; 0x45870f
u8 text[0] = 0     # empty text ; 0x458712
if u32[item + 0x8] == -1     # itemID -1: the list is empty, nothing to draw ; 0x458719
    return     # jumps to the frame exit                                  ; 0x45871d
end
if (item_data & 0x80000000) != 0     # colony entry, low byte = player ; 0x458723-0x458729
    i32 player = item_data & 0xff                                          ; 0x45872f-0x458731
    i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player records + 2 race; kept in local_0x4 ; 0x458736-0x458747
    picture = 0x4848cc + race * 16     # group 1 frame 63 + race: the race portrait ; 0x45874a-0x45874d
    sprintf 0x461e8c(address of text, u32[0x4a14ac] "%s commander\nCities Built: %d", u32[0x4a1068 + race * 4] race name, i32[0x57e854 + player * 4] finished City Centers)     # cdecl, caller removes 16 bytes ; 0x458753-0x458776
    if u32[0x4d1d14] != 0     # developer see-all switch  ; 0x458779-0x458780
        if u8[0x4ed50d + (item_data & 0xff) * 0x25e] != 0     # player records + 1 player type (never 0 for a listed colony) ; 0x458786-0x45879b
            # cdecl, caller removes 24 bytes; arguments read from the last to the first
            sprintf 0x461e8c(address of text, u32[0x4a14b0] "%s, %d Cr. %s Tax:%d", u32[0x4a1068 + sx8(i8[0x4ed50e + player * 0x25e]) * 4] race name, i32[0x4ed518 + player * 0x25e] credits, u32[0x498bf8 + sx8(i8[0x4ed546 + player * 0x25e]) * 40] name of the technology being researched, sx8(i8[0x4ed517 + player * 0x25e]) colony-wide tax level)     # then to the shared icon draw ; 0x4587a1-0x4587ff
        end
    end
else if (item_data & 0x40000000) != 0     # territory entry, low byte = territory number ; 0x458804-0x45880a
    ptr territory = 0x4f241e + (item_data & 0xff) * 0x6ce     # territory records, 0x6ce bytes each ; 0x458810-0x458822
    # i32 happy at local_0x8 and i32 unhappy at local_0xc are set only for an owned territory
    if sx8(i8[territory + 0x20]) + 1 != 0     # owner is not -1  ; 0x458824-0x458829
        picture = 0x4848cc + sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e]) * 16     # the owner's race portrait (group 1 frame 63 + race) ; 0x45882b-0x458840
        HappyAndUnhappyColonistIcons 0x440114(territory, address of happy, address of unhappy) ; 0x458846-0x45884f
        call 0x45f34c(0x57eb5c, 0, 0x78)     # C runtime memset: clear the shared colony summary; cdecl, caller removes 12 bytes ; 0x458854-0x458862
        ColonySummaryAddTerritory 0x43f3b8(territory, 0x57eb5c)     # the summary is not read here; the call refreshes the territory's wanted levels (+ 0x670) and forecasts (+ 0x69c) ; 0x458865-0x458870
    else
        picture = 0x48401c     # frame 5 of the small event pictures (list 0x483fcc) ; 0x458872
    end
    # cdecl, caller removes 24 bytes; the morale is read first, then the housing room
    sprintf 0x461e8c(address of text, u32[0x4a14b4] "%s %d/%d Pop. %d Morale", territory (the name text at + 0), sx16(i16[territory + 0x30]) population, HousingRoomOfTerritory 0x43f788(territory), sx8(i8[territory + 0x27]) morale) ; 0x458877-0x45889b
    PanelPictureListItemDrawOnDeviceContext 0x43a978(item, u32[item + 0x10] itemState, picture, address of text, 40 width, 40 height, 0x40 DT_EXPANDTABS) ; 0x45889e-0x4588b0
    StatisticsDialogColonistFiguresRowDraw 0x45866a(item, sx8(i8[territory + 0x20]) owner, happy, unhappy)     # nothing drawn when the owner is -1 ; 0x4588b5-0x4588c1
    return     # jumps to the frame exit                                  ; 0x4588c6
else if (item_data & 0x20000000) != 0     # building entry: low byte territory number, byte 1 square ; 0x4588cb-0x4588d1
    ptr territory = 0x4f241e + (item_data & 0xff) * 0x6ce     # kept in local_0x10 ; 0x4588d7-0x4588ea
    i32 square = (item_data >> 8) & 0xff     # sar, then the low byte kept ; 0x4588ed-0x4588f2
    # set below: i32 building_type, i32 frame, ptr name_text, i32 variant (picture variant), i32 workers (local_0x14)
    if sx8(i8[territory + 0x66 + u32[0x4dd920]]) == 4     # the local player's seen level of the territory ; 0x4588f7-0x458908
        ptr building = u32[territory + 0x154 + square * 32]     # the building on the square ; 0x45890a-0x458910
        building_type = sx8(i8[building + 0x4])                            ; 0x458917
        workers = sx8(i8[building + 0x18])                                 ; 0x45891b-0x45891f
        variant = sx8(i8[building + 0x6])     # race byte (picture variant) ; 0x458922
        frame = sx8(i8[0x4979aa + building_type * 40])     # building table byte 6 icon frame ; 0x458926-0x458929
        name_text = u32[0x4979a4 + building_type * 40]     # building table + 0 name text ; 0x458931-0x45893b
    else
        ptr square_record = territory + 0x140 + square * 32     # the square as remembered at the last step 7 ; 0x45893d-0x458945
        if u8[square_record + 0x1b] != 0     # remembered labor: not finished ; 0x45894b-0x45894f
            building_type = 0                                              ; 0x458951
            frame = 71     # Construction Site icon                       ; 0x458953
            name_text = u32[0x4a14b8] "Construction Site"                  ; 0x458958-0x45895e
        else
            building_type = sx8(i8[square_record + 0x1a])     # remembered type ; 0x458960
            frame = sx8(i8[0x4979aa + building_type * 40])                 ; 0x458964-0x458967
            name_text = u32[0x4979a4 + building_type * 40]                 ; 0x45896f-0x458972
        end
        workers = sx8(i8[square_record + 0x1d])     # remembered workers  ; 0x458979-0x45897d
        variant = sx8(i8[square_record + 0x19])     # remembered race     ; 0x458980
    end
    if building_type == 1 or building_type == 2 or building_type == 3     # Housing, Apartment Complex, Luxury Housing ; 0x458984-0x458991
        frame = frame + variant * 3                                        ; 0x458993-0x458996
    end
    if building_type == 22 or building_type == 33     # Art Complex, City Center ; 0x458998-0x4589a0
        frame = frame + variant                                            ; 0x4589a2
    end
    if building_type == 34     # Native Shrine: 63 + 7, the frame after the race portraits ; 0x4589a4-0x4589a7
        frame = frame + 7                                                  ; 0x4589a9
    end
    picture = 0x4844dc + frame * 16     # group 1, building icons and race portraits ; 0x4589ac-0x4589b1
    u32[item + 0x1c] = u32[item + 0x1c] + 40     # rcItem.left: the row is drawn 40 pixels in ; 0x4589b7
    sprintf 0x461e8c(address of text, 0x4af05a "%s", name_text)     # cdecl, caller removes 12 bytes ; 0x4589bb-0x4589cd
    PanelPictureListItemDrawOnDeviceContext 0x43a978(item, u32[item + 0x10] itemState, picture, address of text, 40, 40, 0x40 DT_EXPANDTABS) ; 0x4589d0-0x4589e2
    StatisticsDialogColonistFiguresRowDraw 0x45866a(item, sx8(i8[territory + 0x20]) owner, workers, 0) ; 0x4589e7-0x4589f5
    return     # jumps to the frame exit                                  ; 0x4589fa
else if (item_data & 0x8000000) != 0     # materials entry (0x45803b makes none) ; 0x4589ff-0x458a05
    ptr territory = 0x4f241e + ((item_data >> 8) & 0xff) * 0x6ce     # byte 1; kept in local_0x18 ; 0x458a0b-0x458a21
    i32 first_material = (item_data >> 8) & 0xff     # byte 1 again, the same byte as the territory ; 0x458a24-0x458a29
    i32 second_material = item_data & 0xff                                 ; 0x458a2f
    call 0x45f34c(0x57eb5c, 0, 0x78)     # C runtime memset: clear the shared colony summary ; 0x458a35-0x458a43
    ColonySummaryAddTerritory 0x43f3b8(territory, 0x57eb5c)                ; 0x458a46-0x458a4e
    sprintf 0x461e8c(address of text, u32[0x4a14bc] "Stock :%d\nProduction:%+d", i32[territory + 0x3a + first_material * 4] stock, i32[0x57eba8 + first_material * 4] net change from the summary) ; 0x458a53-0x458a73
    picture = 0x48276c + u32[0x4af020 + first_material * 4] * 16     # group 8 resource icons ; 0x458a76-0x458a86
    u32[item + 0x1c] = u32[item + 0x1c] + 40     # rcItem.left       ; 0x458a88
    PanelPictureListItemDrawOnDeviceContext 0x43a978(item, u32[item + 0x10] itemState, picture, address of text, 40, 40, 0x40 DT_EXPANDTABS) ; 0x458a8c-0x458a9e
    if second_material != 0                                                ; 0x458aa3-0x458aa5
        i32 half_width = (i32[item + 0x24] - i32[item + 0x1c]) / 2     # signed, rounds toward zero (sar 1, then the shifted-out bit added back when negative) ; 0x458aab-0x458ab5
        u32[item + 0x1c] = u32[item + 0x1c] + half_width     # the second sits halfway across what is left of the row ; 0x458ab8
        picture = 0x48276c + u32[0x4af020 + second_material * 4] * 16     ; 0x458abb-0x458ac5
        sprintf 0x461e8c(address of text, u32[0x4a14bc] "Stock :%d\nProduction:%+d", i32[territory + 0x3a + second_material * 4], i32[0x57eba8 + second_material * 4]) ; 0x458acb-0x458aeb
        PanelPictureListItemDrawOnDeviceContext 0x43a978(item, u32[item + 0x10] itemState, picture, address of text, 40, 40, 0x40 DT_EXPANDTABS) ; 0x458aee-0x458b00
    end
    return     # jumps to the frame exit                                  ; 0x458b05
else if (item_data & 0x4000000) != 0     # technologies entry: byte 1 first technology, low byte second (0 = none) ; 0x458b0a-0x458b10
    i32 first_technology = (item_data >> 8) & 0xff                         ; 0x458b12-0x458b17
    i32 second_technology = item_data & 0xff                               ; 0x458b1c
    sprintf 0x461e8c(address of text, 0x4af05d "%s\n", u32[0x498bf8 + first_technology * 40])     # technology table + 0x14 name text ; 0x458b22-0x458b3d
    if second_technology != 0                                              ; 0x458b40-0x458b42
        call 0x45f37c(address of text, u32[0x498bf8 + second_technology * 40])     # C runtime strcat; cdecl, caller removes 8 bytes ; 0x458b44-0x458b5a
    end
    picture = 0x483fcc     # frame 0 of the small event pictures      ; 0x458b5d
    u32[item + 0x1c] = u32[item + 0x1c] + 40     # rcItem.left; then to the shared icon draw ; 0x458b62-0x458b66
else if (item_data & 0x2000000) != 0     # research entry, low byte = the colony's technology being researched ; 0x458b6b-0x458b71
    i32 technology = item_data & 0xff                                      ; 0x458b77-0x458b79
    ColonySummaryBuild 0x43f4b5(address of summary, u32[0x4dd920] local player)     # the summary is not read here; the call sets the local player's research points (+ 0x3c) ; 0x458b7f-0x458b8c
    i32 turns = TechnologyResearchTurnsToComplete 0x44dd4f(u32[0x47fa78] local player record, sx8(i8[u32[0x47fa78] + 0x3a]) the local player's technology being researched) ; 0x458b91-0x458ba6
    if turns > 0 (signed)                                                  ; 0x458ba8-0x458baa
        if turns == 1                                                      ; 0x458bac-0x458baf
            sprintf 0x461e8c(address of turns_text, u32[0x4a11f0] "1 turn")     # the text is the format ; 0x458bb1-0x458bc6
        else
            sprintf 0x461e8c(address of turns_text, u32[0x4a11f4] "%s turns", NumberToTextWithThousandsCommas 0x441405(turns, address of number_text)) ; 0x458bcb-0x458bee
        end
    else if turns == 0     # no research points                          ; 0x458bf0-0x458bf2
        string copy into turns_text from u32[0x4a14c0] "Never"     # inline strcpy: length by repne scasb, then rep movsd of length / 4 and rep movsb of length & 3; edi kept on the stack meanwhile ; 0x458bf4-0x458c20
    else
        string copy into turns_text from u32[0x4a14c4] "No Project"     # inline strcpy as above ; 0x458c22-0x458c4d
    end
    sprintf 0x461e8c(address of text, u32[0x4a14c8] "Current Project: %s\nETA: %s", u32[0x498bf8 + technology * 40] technology name, address of turns_text) ; 0x458c4e-0x458c71
    picture = 0x483fcc     # frame 0 of the small event pictures      ; 0x458c74
    u32[item + 0x1c] = u32[item + 0x1c] + 40     # rcItem.left; then to the shared icon draw ; 0x458c79-0x458c7d
else if (item_data & 0x10000000) != 0     # unit entry, lower 16 bits = unit number ; 0x458c82-0x458c88
    ptr unit = UnitFindByNumber 0x4454cd(item_data & 0xffff)               ; 0x458c8e-0x458c9a
    if unit != 0     # else picture stays 0 and nothing is drawn         ; 0x458c9c-0x458c9e
        picture = UnitIconFrameRecord 0x430b24(sx8(i8[unit + 0x8]) owner, sx8(i8[unit + 0x6]) unit type) ; 0x458ca0-0x458caf
        if sx8(i8[unit + 0x8]) == u32[0x4dd920]     # the local player's own unit ; 0x458cb1-0x458cbb
            # cdecl, caller removes 24 bytes; arguments read from the last to the first
            sprintf 0x461e8c(address of text, 0x4af061 "%s\t%s\n%s\t%s", unit + 0xb name text, u32[0x4a1834 + sx16(i16[unit + 0x2a]) * 4] experience level name, u32[0x4aec58 + sx8(i8[unit + 0x25]) * 4] mission name, u32[0x4aeca8 + sx8(i8[unit + 0x24]) * 4] battle order name) ; 0x458cbd-0x458cf6
        else
            sprintf 0x461e8c(address of text, 0x4af067 "%s\t%s", unit + 0xb name text, u32[0x4a1834 + sx16(i16[unit + 0x2a]) * 4] experience level name)     # cdecl, caller removes 16 bytes ; 0x458cf8-0x458d18
        end
    end
    u32[item + 0x1c] = u32[item + 0x1c] + 40     # rcItem.left           ; 0x458d1b
end
# shared icon draw: colony, technologies, research and unit entries, and an entry of no known kind (picture 0)
if picture != 0                                                            ; 0x458d1f-0x458d21
    PanelPictureListItemDrawOnDeviceContext 0x43a978(item, u32[item + 0x10] itemState, picture, address of text, 40, 40, 0x40 DT_EXPANDTABS) ; 0x458d23-0x458d35
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc       ; 0x458d3a-0x458d40
```
