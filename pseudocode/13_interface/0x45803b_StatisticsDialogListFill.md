# 0x45803b StatisticsDialogListFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45803b |
| Name | StatisticsDialogListFill |
| Range | 0x45803b-0x45845d 1058 sha256:611a5d9fcc995b5f421d739a6f6596ec64ebdaa73e07838bd7e067c38f366d53 |
| System | 13 |
| File | 13_interface/0x45803b_StatisticsDialogListFill.md |
| Status | written |
| Build order | 2 |
| Tracker | 1936 |
| Rules | F23.6 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (the Statistics dialog window handle; never read) |
| Returns | none |
| Reads | 0x57eb58:u32 Statistics list window handle (control 6, kept by the dialog's initialization 0x45845d); 0x4af04c:u32 Statistics race filter (bit per race, boxes 10 to 16); 0x4af050:u32 Statistics view options (bit 0x1 View Territories, 0x2 View Buildings, 0x4 View Units, 0x10 View Research); 0x4af058:text "A" (address only: the placeholder text of each LB_ADDSTRING); 0x4dd920:u32 local player; 0x4d1d14:u32 developer see-all switch; 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c, players 0 to 6); 0x4ed50e:i8 player records + 2 race (read signed for the colony, unsigned for a unit's owner); 0x4ed546:i8 player records + 0x3a technology being researched; 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records, technologies 1 to 35); 0x4f2aec:territory record 1, the loop start (the address is used as a number); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number for the loop end); 0x47fb68:i16 territory count; territory + 0x1a (i16 territory number), + 0x20 (i8 owner, -1 none), + 0x66 + local player (i8 seen level 0 to 4), + 0x154 + 32 x square (ptr building held by square 0 to 35), + 0x15a + 32 x square (u8 remembered building type of step 7); unit + 0 (u16 unit id), + 0x8 (i8 owner) |
| Writes | none |
| Random | none |
| Calls | 0x465a73; 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition |
| Called by | 0x45845d StatisticsDialogInitialize; 0x45858f StatisticsDialogCommand |
| Data | strings.json#tables.one_character_texts |
| Tests |  |

## What it does

Empties the Statistics dialog's owner-drawn list and fills it again, one entry per line with its kind and numbers in the item data (placeholder text "A"): first, for the territories nobody owns, then for each player 0 to 6, a colony entry (0x80000000 | player) when the slot holds a colony whose race is ticked, followed, with View Research and only for the local player's colony or with the developer see-all switch, by its research entry (0x02000000 | technology being researched) and its known technologies two to an entry (0x04000000 | first << 8 | second, the odd one last with low byte 0). Then for each territory 1 to the territory count owned by that player (or by nobody): a territory entry (0x40000000 | territory number) when View Territories is on, the owner is a colony of a ticked race and the local player sees it at 2 or more; with View Units the units 0x430e4c returns there (the owner's units, then other colonies' units, each by stack category 0 to 4 and in unit-record order) whose owner's race is ticked, as 0x10000000 | unit id, adding the territory entry before the first one if it is still missing and View Territories is on; and with View Buildings, at seen level 3 or more and a ticked race, one entry 0x20000000 | square << 8 | territory number per square 0 to 35 that holds a building (at level 4 the building pointer, below 4 the type remembered at the last end-of-turn step 7).

## How it is used

Built when the Statistics dialog opens (0x45845d, after the race and view boxes are ticked) and again by its command routine 0x45858f after each tick of a race box 10 to 16 (0x45863c) or a view box 18 to 22 (0x458661).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x45803b-0x458043
# argument 1 (the dialog window) is never read: the list window handle comes from 0x57eb58
SendMessageA 0x465a73(u32[0x57eb58] statistics_list_window, 0x184 LB_RESETCONTENT, 0, 0)     # empty the list ; 0x458044-0x458053
i32 player = -1     # -1 first: the territories nobody owns, then players 0 to 6 ; 0x458058
while player < 7 (signed)     # tested at the end of each pass, after player = player + 1; the first pass always runs ; 0x45844a-0x45844e
{
    i32 race_of_player = 0     # stays 0 (ChCh-t) for player -1 ; 0x45805f-0x458061
    if player != -1                                              ; 0x458064-0x458068
        race_of_player = sx8(i8[0x4ed50e + player * 0x25e])     # player records + 2 race ; 0x45806e-0x45807d
        if u8[0x4ed50d + player * 0x25e] != 0     # player records + 1 player type: 0 = no colony in this slot ; 0x458080-0x45808f
            if ((1 << race_of_player) & u32[0x4af04c]) != 0     # race filter (race boxes 10 to 16); shift count is the low 5 bits ; 0x458095-0x4580a5
                # colony entry
                i32 index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A"))     # placeholder text; the entry is drawn from its item data ; 0x4580ab-0x4580c2
                SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, player | 0x80000000)     # colony entry ; 0x4580c5-0x4580db
                if (u8[0x4af050] & 0x10) != 0     # view options: View Research (box 22) ; 0x4580e0-0x4580e7
                    if player == u32[0x4dd920] or u32[0x4d1d14] != 0     # the local player's own colony, or the developer see-all switch on ; 0x4580ed-0x4580ff
                        # research entry: the technology being researched
                        index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A")) ; 0x458105-0x45811c
                        SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, sx8(i8[0x4ed546 + player * 0x25e]) | 0x2000000)     # player records + 0x3a technology being researched ; 0x45811f-0x458141
                        # technologies the colony knows, two to an entry
                        u32 held_pair = 0     # 0, or the first technology of a pair in bits 8 to 15 ; 0x458146
                        i32 technology = 1                       ; 0x458148
                        while technology < 36 (signed)     # tested at the end of each pass, after technology = technology + 1; the first pass always runs ; 0x4581a8-0x4581ab
                        {
                            if ((1 << player) & sx16(i16[0x498be4 + technology * 0x28])) != 0     # technology table + 0 known-by-player bits ; 0x45814d-0x458164
                                if held_pair != 0                ; 0x458166-0x458168
                                    index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A")) ; 0x45816a-0x458181
                                    held_pair = held_pair | 0x4000000 | technology     # first technology in bits 8 to 15, second in the low byte ; 0x458184-0x45818a
                                    SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, held_pair)     # technologies entry ; 0x45818c-0x458199
                                    held_pair = 0                ; 0x45819e-0x4581a0
                                else
                                    held_pair = technology << 8  ; 0x4581a2-0x4581a4
                                end
                            end
                            technology = technology + 1          ; 0x4581a7
                        }
                        if held_pair != 0     # an odd technology left over: an entry with the low byte 0 ; 0x4581ad-0x4581af
                            index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A")) ; 0x4581b1-0x4581c8
                            SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, held_pair | 0x4000000) ; 0x4581cb-0x4581de
                        end
                    end
                end
            end
        end
    end
    # every territory the player (or nobody, for player -1) owns: territories 1 to the territory count
    ptr territory = 0x4f2aec     # territory record 1          ; 0x4581e3
    while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territory records; territory count ; 0x4581e8, 0x45842c-0x458441
    {
        i32 territory_entry_added = 0                            ; 0x4581ed-0x4581ef
        if sx8(i8[territory + 0x20]) == player     # owner       ; 0x4581f2-0x4581f9
            # territory entry
            if (u8[0x4af050] & 1) != 0     # View Territories (box 18) ; 0x4581ff-0x458206
                if sx8(i8[territory + 0x20]) + 1 != 0     # owned by a colony ; 0x458208-0x45820d
                    if ((1 << race_of_player) & u32[0x4af04c]) != 0 ; 0x45820f-0x45821f
                        if sx8(i8[territory + 0x66 + u32[0x4dd920]]) >= 2 (signed)     # local player's seen level ; 0x458221-0x45822e
                            index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A")) ; 0x458230-0x458247
                            SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, sx16(i16[territory + 0x1a]) | 0x40000000)     # territory number ; 0x45824a-0x458261
                            territory_entry_added = 1            ; 0x458266
                        end
                    end
                end
            end
            # units the local player sees there: the owner's units, then other colonies' units, by stack category
            if (u8[0x4af050] & 4) != 0     # View Units (box 20) ; 0x45826d-0x458274
                i32 others = 0                                   ; 0x45827a-0x45827c
                while others <= 1 (signed)     # tested at the end of each pass, after others = others + 1; the first pass always runs ; 0x458358-0x45835c
                {
                    i32 category = 0                             ; 0x45827f-0x458281
                    while category < 5 (signed)     # tested at the end of each pass, after category = category + 1; the first pass always runs ; 0x45834b-0x45834f
                    {
                        i32 position = 0                         ; 0x458284
                        while true     # left by the break below ; 0x458343
                        {
                            ptr unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(territory, category, position, others) ; 0x458286-0x458293
                            if unit == 0, break                  ; 0x458295-0x458297
                            if ((1 << u8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e]) & u32[0x4af04c]) != 0     # race of the unit's owner (player records + 2) in the race filter ; 0x45829d-0x4582bb
                                if territory_entry_added == 0 and (u8[0x4af050] & 1) != 0     # no territory entry yet, View Territories on ; 0x4582c1-0x4582ce
                                    index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A")) ; 0x4582d0-0x4582e7
                                    SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, sx16(i16[territory + 0x1a]) | 0x40000000)     # territory entry ; 0x4582ea-0x458301
                                    territory_entry_added = 1    ; 0x458306
                                end
                                index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A")) ; 0x45830d-0x458324
                                SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, zx16(u16[unit + 0]) | 0x10000000)     # unit entry: unit id ; 0x458327-0x45833d
                            end
                            position = position + 1              ; 0x458342
                        }
                        category = category + 1                  ; 0x458348
                    }
                    others = others + 1                          ; 0x458355
                }
            end
            # buildings
            if (u8[0x4af050] & 2) != 0     # View Buildings (box 19) ; 0x458362-0x458369
                if u32[0x4af04c] != -1     # always true in play: the race filter holds only bits 0 to 6 (set to 1 << local race at 0x458489, toggled by boxes 10 to 16 at 0x45862b)                           ; 0x45836f-0x458376
                    if ((1 << race_of_player) & u32[0x4af04c]) != 0 ; 0x45837c-0x45838c
                        if sx8(i8[territory + 0x66 + u32[0x4dd920]]) >= 3 (signed)     # local player's seen level ; 0x458392-0x45839f
                            i32 square = 0                       ; 0x4583a5
                            while square < 36 (signed)     # tested at the end of each pass, after square = square + 1; the first pass always runs ; 0x458421-0x458424
                            {
                                # seen level re-read for each test: below 4 the remembered type of step 7 (square + 0x1a), at 4 the building pointer (square + 0x14)
                                if (sx8(i8[territory + 0x66 + u32[0x4dd920]]) != 4 and u8[territory + 0x15a + square * 32] != 0) or (sx8(i8[territory + 0x66 + u32[0x4dd920]]) == 4 and u32[territory + 0x154 + square * 32] != 0) ; 0x4583a7-0x4583e1
                                    index = sx16(SendMessageA 0x465a73(u32[0x57eb58], 0x180 LB_ADDSTRING, 0, 0x4af058 "A")) ; 0x4583e3-0x4583fa
                                    SendMessageA 0x465a73(u32[0x57eb58], 0x19a LB_SETITEMDATA, index, (square << 8) | 0x20000000 | sx16(i16[territory + 0x1a]))     # building entry: square, territory number ; 0x4583fd-0x45841b
                                end
                                square = square + 1              ; 0x458420
                            }
                        end
                    end
                end
            end
        end
        territory = territory + 0x6ce                            ; 0x458426
    }
    player = player + 1                                          ; 0x458447
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x458454-0x45845a
```
