# 0x414af8 MinisterStatsDebugDialogFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414af8 |
| Name | MinisterStatsDebugDialogFill |
| Range | 0x414af8-0x414d99 673 sha256:07d03324ad655c0efafad70e2839e4a1c1421f5c99a911ae8348bdeea5cafc60 |
| System | 13 |
| File | 13_interface/0x414af8_MinisterStatsDebugDialogFill.md |
| Status | written |
| Build order | 1 |
| Tracker | 517 |
| Rules | Formulas 33 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (window of dialog 5000 Minister Stats) |
| Returns | none |
| Reads | 0x470ce4:i32 player shown in the computer debug dialogs (Minister Stats and AI Task Forces); 0x4ed566:minister slot records, player record + 0x5a + 0x56 x slot (0x25e-byte player records from 0x4ed50c): slot+0x1:i8 weight, slot+0xe:i16 granted amounts 0 to 10 (12 values), slot+0x26:i16 requested amounts (12 values; +0x3c amount 11, the energy upkeep request), slot+0x3e:i16 power share, slot+0x42:i16 labor (workers), slot+0x44:i16 wanted building type; 0x4979a4:ptr building table name text (40-byte records); 0x4ed50e:i8 player records + 2 race; 0x4a1068:ptr race name texts (one per race); 0x4ed54e:ptr player records + 0x42 personality name text; 0x4b5330:u32 enemy masks, one per player; 0x4ed518:i32 player records + 0xc credits; 0x4b51c4:i32 computer budget pool, credits (first of 11 amounts); 0x4b549c:i32 build-up script's count of workers placed this turn; 0x470c14:u32 debug value per player (7 x 20; read only here, written only by the dialog's OK); 0x470d7b:text ' ' (separator after each enemy race name) |
| Writes | none |
| Random | none |
| Calls | 0x461e8c; 0x465a55; 0x45f37c; 0x465a5b; 0x4435f8 ColonyStockTotalsSum |
| Called by | 0x414d99 MinisterStatsDebugDialogNextComputerPlayerShow; 0x414dea MinisterStatsDebugDialogProcedure |
| Data | dialogs.json; buildings.csv; races.csv; computer_players.json#tables.personalities |
| Tests |  |

## What it does

Fills dialog 5000 Minister Stats for player 0x470ce4: per minister slot 0 to 5 (Defense, War, Gov., Commerce, Tech., Labor) the granted/requested credits, labor and wanted building (controls 38 to 43), the granted/requested Food, Wood, Energy, power share/upkeep request, Iron, Anti-matter, Electronics and Art (controls 61 to 66) and the weight (edits 50 to 55); the title 'race: personality name' (control 14) and the Wars line (control 5) are rewritten on every slot pass. Then the Res./Stock column: pool credits, the player's credits and the workers placed by the build-up script (control 44), the colony's stock totals from 0x4435f8 with a blank Power line (control 67), and the per-player debug value 0x470c14 (edit 56).

## How it is used

Called by the dialog procedure 0x414dea when the dialog opens (WM_INITDIALOG, after the title is set), for whatever player 0x470ce4 holds, and by the Next AI button's routine 0x414d99 after it has moved 0x470ce4 to the next player whose type (player +1) is 3 or more, wrapping at the player count; when no such player is found it fills nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x434; push ebx; push esi; push edi     # 1,024-byte text at [ebp-0x404], eleven 32-bit stock totals at [ebp-0x434] ; 0x414af8-0x414b03
# argument 1 (u32 dialog) is the window of dialog 5000 Minister Stats
i32 player = i32[0x470ce4]     # player shown in the computer debug dialogs ; 0x414b04
i32 slot_number = 0     # kept at [ebp-0x4]; minister 0 Defense, 1 War, 2 Gov., 3 Commerce, 4 Tech., 5 Labor ; 0x414b0a-0x414b0c
while slot_number < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x414cd9-0x414cdd
    ptr slot = 0x4ed566 + player * 0x25e + slot_number * 0x56     # minister slot record: player record + 0x5a + 0x56 x slot (products signed, lower 32 bits kept) ; 0x414b0f-0x414b1b
    # top block, column of the slot: credits granted / requested, labor, name of the wanted building
    call 0x461e8c(address of text, 0x470d32 "%d/%d\n%d\n%s", sx16(i16[slot + 0xe]), sx16(i16[slot + 0x26]), sx16(i16[slot + 0x42]), u32[0x4979a4 + sx16(i16[slot + 0x44]) * 40])     # C runtime sprintf: granted Money, requested Money, labor (workers), building table name text of the wanted building; cdecl, caller removes 24 bytes ; 0x414b21-0x414b4f
    SetDlgItemTextA 0x465a55(argument 1, slot_number + 0x26, address of text)     # controls 38 to 43 ; 0x414b52-0x414b63
    # lower block, column of the slot: granted / requested of Food, Wood, Energy, Power, Metal, Anti-Matter, Electronics, Art
    call 0x461e8c(address of text, 0x470d3e "%d/%d\n%d/%d\n%d/%d\n%d/%d\n%d/%d\n%d/%d\n%d/%d\n%d/%d\n", sx16(i16[slot + 0x10]), sx16(i16[slot + 0x28]), sx16(i16[slot + 0x14]), sx16(i16[slot + 0x2c]), sx16(i16[slot + 0x12]), sx16(i16[slot + 0x2a]), sx16(i16[slot + 0x3e]), sx16(i16[slot + 0x3c]), sx16(i16[slot + 0x16]), sx16(i16[slot + 0x2e]), sx16(i16[slot + 0x20]), sx16(i16[slot + 0x38]), sx16(i16[slot + 0x1e]), sx16(i16[slot + 0x36]), sx16(i16[slot + 0x22]), sx16(i16[slot + 0x3a]))     # sprintf: Food grant/request, Wood, Energy, power share +0x3e / upkeep request +0x3c, Iron, Anti-matter, Electronics, Art; cdecl, caller removes 72 bytes ; 0x414b68-0x414bc9
    SetDlgItemTextA 0x465a55(argument 1, slot_number + 0x3d, address of text)     # controls 61 to 66 ; 0x414bcc-0x414bdd
    # title: race name, a colon and the personality's name
    call 0x461e8c(address of text, 0x470d6f "%s: %s", u32[0x4a1068 + sx8(i8[0x4ed50e + player * 0x25e]) * 4], u32[0x4ed54e + player * 0x25e])     # race name of player +2, personality name text at player +0x42; cdecl, caller removes 16 bytes ; 0x414be2-0x414c15
    SetDlgItemTextA 0x465a55(argument 1, 0xe, address of text)     # control 14 "Computer AI" ; 0x414c18-0x414c24
    call 0x461e8c(address of text, 0x470d76 "Wars: ")     # sprintf; cdecl, caller removes 8 bytes ; 0x414c29-0x414c3a
    if u32[0x4b5330 + player * 4] != 0     # enemy mask of the player ; 0x414c3d-0x414c45
        i32 other = 0                                            ; 0x414c47
        while other < 7 (signed)     # tested at the end of each pass; the first pass always runs; then jumps past the else part ; 0x414c94-0x414c99
            if (1 << other) & u32[0x4b5330 + player * 4] != 0     # at war with that player ; 0x414c49-0x414c59
                call 0x45f37c(address of text, u32[0x4a1068 + sx8(i8[0x4ed50e + other * 0x25e]) * 4])     # C runtime strcat: the enemy's race name; cdecl, caller removes 8 bytes ; 0x414c5b-0x414c7c
                call 0x45f37c(address of text, 0x470d7b " ")     # strcat a space after each name ; 0x414c7f-0x414c90
            end
            other = other + 1                                    ; 0x414c93
        end
    else
        call 0x45f37c(address of text, 0x470d7d "None")     # strcat; cdecl, caller removes 8 bytes ; 0x414c9b-0x414cac
    end
    SetDlgItemTextA 0x465a55(argument 1, 5, address of text)     # control 5 "Wars:"; written again on every pass ; 0x414caf-0x414cbb
    SetDlgItemInt 0x465a5b(argument 1, slot_number + 0x32, sx8(i8[slot + 0x1]), 0)     # controls 50 to 55 (Priority edits): the minister's weight, shown unsigned ; 0x414cc0-0x414cd1
    slot_number = slot_number + 1                                ; 0x414cd6
end
ColonyStockTotalsSum 0x4435f8(player, address of stock_totals)     # eleven 32-bit totals at [ebp-0x434]: Money, Food, Energy, Wood, Iron, Steel, Endurium, Triidium, Electronics, Anti-matter, Art ; 0x414ce3-0x414ceb
# Res./Stock column, top: pool credits / the player's credits, workers placed by the build-up script
call 0x461e8c(address of text, 0x470d82 "%d/%d\n%d", u32[0x4b51c4], u32[0x4ed518 + player * 0x25e], u32[0x4b549c])     # pool Money, player +0xc credits, workers placed this turn; cdecl, caller removes 20 bytes ; 0x414cf0-0x414d1a
SetDlgItemTextA 0x465a55(argument 1, 0x2c, address of text)     # control 44 ; 0x414d1d-0x414d29
# Res./Stock column, lower: stock totals of Food, Wood, Energy, a blank Power line, Iron, Anti-matter, Electronics, Art
call 0x461e8c(address of text, 0x470d8b "%d\n%d\n%d\n\n%d\n%d\n%d\n%d\n", stock_totals[1], stock_totals[3], stock_totals[2], stock_totals[4], stock_totals[9], stock_totals[8], stock_totals[10])     # [ebp-0x430], [ebp-0x428], [ebp-0x42c], [ebp-0x424], [ebp-0x410], [ebp-0x414], [ebp-0x40c]; cdecl, caller removes 36 bytes ; 0x414d2e-0x414d69
SetDlgItemTextA 0x465a55(argument 1, 0x43, address of text)     # control 67 ; 0x414d6c-0x414d78
SetDlgItemInt 0x465a5b(argument 1, 0x38, u32[0x470c14 + player * 4], 0)     # control 56 edit: the player's debug value (20 each), unsigned ; 0x414d7d-0x414d8b
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x414d90-0x414d96
```
