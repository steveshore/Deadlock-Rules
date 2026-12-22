# 0x456535 UnitOrdersDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456535 |
| Name | UnitOrdersDialogCommand |
| Range | 0x456535-0x4567a7 626 sha256:fdd40ab68bbdd6f5f61c51c45071b4be7c0e68541b24e18fa4b95ba61d65dd5f |
| System | 13 |
| File | 13_interface/0x456535_UnitOrdersDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 1913 |
| Rules | U10 + F37.12; F37.7; F12.2 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window of the Unit Orders dialog 12900); command:u32@[ebp+0xc] (the WM_COMMAND wParam: the control id in the lower 16 bits, which alone is tested: 1 OK, 2 Cancel, 9 Advice; the whole value is passed to EndDialog as the result) |
| Returns | none (eax holds what the last call left; the procedure 0x4567a7 returns 1) |
| Reads | 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step (27 is the step that takes Build Settlement); 0x57e9c8:u32 group orders flag (set by 0x4564a2); 0x57e9cc:ptr orders dialog's unit record (set by 0x4564a2); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a18bc:ptr text "You can rename your units and give them battle orders and missions. ..." (the Advice text); 0x481b6c: picture record of the Oolan's Advice boxes (its address is passed); unit+0x3c:ptr territory; unit+0x8:u8 owner (player number); unit+0x54:ptr next unit of the list; territory+0x21:i8 terrain (0 ocean); territory+0x76:ptr first defender; territory+0x7a:ptr first invader; dialog controls 23 (Mission list: selected entry and its item data), 25 (Battle Orders list: the same), 16 (Retreat at, read as an unsigned whole number), 10 (name, one unit only) |
| Writes | 0x499c30:u32 tutorial step action done (1 when OK is pressed at step 27 with Build Settlement); unit+0xb:text name (25 bytes, one unit only); unit+0x24:u8 battle order; unit+0x25:u8 mission; unit+0x26:u8 retreat setting (percent, 0 to 100); in group orders the same three bytes of every unit of the clicked unit's list with the same owner and stack category |
| Random | none |
| Calls | 0x4659f5; 0x44d4b6 TutorialLastMessageShowAgain; 0x465977; 0x465971; 0x4463e1 SendUnitOrdersAndName; 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit; 0x42277d UnitListContainsUnit; 0x4659a7; 0x45a5fc MessageBoxShow |
| Called by | 0x4567a7 UnitOrdersDialogProcedure |
| Data | dialogs.json#dialogs.12900; strings.json#tables.string_pointers |
| Tests |  |

## What it does

The Unit Orders dialog's buttons: OK reads the selected mission and battle order (the entries' item data, -1 when nothing is selected) and the retreat setting held to 0 to 100, writes them (and, for one unit, the typed name) into the unit and sends them (0x4463e1), or in group orders writes and sends them for every unit of the clicked unit's list in its territory (invaders when it is there, else defenders) with the same owner and stack category (sea categories 0x430b7a on ocean, else land 0x430dea), then closes the box; Cancel closes it; Advice shows a message box. In the tutorial OK is refused (the current message again, box left open) unless the step is 27 and the mission is Build Settlement (8), which also sets the step's action-done flag, and Cancel is always refused.

## How it is used

The WM_COMMAND step of the Unit Orders procedure 0x4567a7, opened by the world view's double-click on a unit 0x434fc5 and the Statistics dialog's double-click on a unit 0x4584b5. It draws no random number itself and its callees draw none of their own (TutorialMessageShow's clip draws nothing, 0x44d2cf); in a network game the send wait of 0x4463e1 may apply a received command (0x446b9e), whose draws are that command's.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x24; push ebx; push esi; push edi ; 0x456535-0x45653d
# u32[0x57e9cc] orders_unit is the unit record the dialog is for (set by 0x4564a2); the code reads the cell again at each use
u32 dialog = argument 1     # window of the Unit Orders dialog 12900 ; 0x45653e
u16 control = trunc16(argument 2)     # lower 16 bits of the WM_COMMAND wParam: the control id; the upper 16 bits (notification code) is not tested ; 0x456541
if control == 1     # OK (also Enter): trunc16(control - 1) == 0 ; 0x456545-0x456548
    i32 mission_entry = SendDlgItemMessageA 0x4659f5(dialog, 23, 0x147 CB_GETCURSEL, 0, 0)     # Mission list; -1 (CB_ERR) when no entry is selected ; 0x45656b-0x45657c
    i32 mission = sx16(trunc16(SendDlgItemMessageA 0x4659f5(dialog, 23, 0x150 CB_GETITEMDATA, mission_entry, 0)))     # the entry's mission number; entry -1 gives CB_ERR, -1 (spec U10) ; 0x45657f-0x456594
    if u32[0x499c20] tutorial_runs != 0                          ; 0x456597-0x45659e
        if u32[0x499c34] current_tutorial_step != 0x1b     # step 27 (choose Build Settlement); u32[0x499c34] - 0x1b != 0 ; 0x4565a0-0x4565a8
            TutorialLastMessageShowAgain 0x44d4b6()     # refused: the current message again ; 0x4565c6
            return     # the box stays open ; 0x4565cb
        end
        if mission != 8     # 8 Build Settlement ; 0x4565aa-0x4565ae
            TutorialLastMessageShowAgain 0x44d4b6()     # refused: the current message again ; 0x4565bc
            return     # the box stays open ; 0x4565c1
        end
        u32[0x499c30] tutorial_step_action_done = 1     # then on to the orders below ; 0x4565b0-0x4565ba
    end
    # u32 translated (local_0x8) is written by GetDlgItemInt and never read
    i32 retreat = GetDlgItemInt 0x465977(dialog, 16, address of translated, 0)     # Retreat at box; 0: read unsigned, so an empty box or a leading minus sign gives 0; a value above 2,147,483,647 would count as negative below ; 0x4565d0-0x4565de
    i32 lowest = 0     # local_0x18 ; 0x4565e1-0x4565e3
    if retreat <= lowest (signed), retreat = lowest     # the code picks the address of the larger and reads it back ; 0x4565e6-0x4565f8
    i32 highest = 100     # local_0x1c ; 0x4565fb
    if retreat >= highest (signed), retreat = highest     # retreat is now 0 to 100 ; 0x456602-0x456614
    i32 order_entry = SendDlgItemMessageA 0x4659f5(dialog, 25, 0x147 CB_GETCURSEL, 0, 0)     # Battle Orders list; -1 (CB_ERR) when no entry is selected ; 0x456617-0x456628
    i32 battle_order = SendDlgItemMessageA 0x4659f5(dialog, 25, 0x150 CB_GETITEMDATA, order_entry, 0)     # the entry's battle order number; entry -1 gives -1 ; 0x45662b-0x45663d
    if u32[0x57e9c8] group_orders == 0     # orders for this unit only ; 0x456640-0x456647
        GetDlgItemTextA 0x465971(dialog, 10, u32[0x57e9cc] + 0xb, 25)     # the name box into the unit's name: at most 24 characters and the ending zero ; 0x456649-0x456657
        u8[u32[0x57e9cc] + 0x25] mission = trunc8(mission)                ; 0x45665c-0x456665
        u8[u32[0x57e9cc] + 0x26] retreat_setting = trunc8(retreat)        ; 0x456668-0x456671
        u8[u32[0x57e9cc] + 0x24] battle_order = trunc8(battle_order)      ; 0x456674-0x45667d
        SendUnitOrdersAndName 0x4463e1(u32[0x57e9cc], 1)     # 1: the name is sent too; then to the close ; 0x456680-0x45668d
    else
        # group orders: every unit of the clicked unit's list in its territory with the same owner and stack category
        i32 terrain = sx8(i8[u32[u32[0x57e9cc] + 0x3c] + 0x21])     # unit + 0x3c territory; territory + 0x21 terrain, 0 ocean ; 0x456692-0x45669e
        if terrain == 0                                          ; 0x4566a1-0x4566a5
            i32 unit_category = SeaStackCategoryOfUnit 0x430b7a(u32[0x57e9cc])     # kept in local_0x24 ; 0x4566a7-0x4566b2, 0x4566bf
        else
            unit_category = LandStackCategoryOfUnit 0x430dea(u32[0x57e9cc])     # kept in local_0x24 ; 0x4566b4-0x4566bf
        end
        ptr next_unit = 0                                        ; 0x4566c2
        if UnitListContainsUnit 0x42277d(u32[0x57e9cc], u32[u32[0x57e9cc] + 0x3c] + 0x76) != 0     # the territory's defenders list ; 0x4566c4-0x4566dd
            next_unit = u32[u32[u32[0x57e9cc] + 0x3c] + 0x76]     # first defender ; 0x4566df-0x4566e7
        end
        if UnitListContainsUnit 0x42277d(u32[0x57e9cc], u32[u32[0x57e9cc] + 0x3c] + 0x7a) != 0     # the territory's invaders list (taken over the defenders when the unit is in both) ; 0x4566ea-0x456703
            next_unit = u32[u32[u32[0x57e9cc] + 0x3c] + 0x7a]     # first invader ; 0x456705-0x45670d
        end
        while next_unit != 0     # tested before the first pass, then at the end of each pass ; 0x456710-0x456712, 0x45675a-0x45675c
            ptr list_unit = next_unit                            ; 0x456714
            next_unit = u32[list_unit + 0x54]     # next unit of the list ; 0x456716
            if terrain == 0                                      ; 0x456719-0x45671d
                i32 category = SeaStackCategoryOfUnit 0x430b7a(list_unit) ; 0x45671f-0x456725
            else
                category = LandStackCategoryOfUnit 0x430dea(list_unit) ; 0x456727-0x456728
            end
            if u8[u32[0x57e9cc] + 0x8] == u8[list_unit + 0x8] and category == unit_category     # same owner and same stack category (the clicked unit itself included) ; 0x45672d-0x45673e
                u8[list_unit + 0x25] mission = trunc8(mission)   ; 0x456740-0x456743
                u8[list_unit + 0x26] retreat_setting = trunc8(retreat) ; 0x456746-0x456749
                u8[list_unit + 0x24] battle_order = trunc8(battle_order) ; 0x45674c-0x45674f
                SendUnitOrdersAndName 0x4463e1(list_unit, 0)     # 0: no name ; 0x456752-0x456755
            end
        end
    end
    EndDialog 0x4659a7(dialog, argument 2)     # the whole wParam is the result ; 0x45675e-0x456767
else if control == 2     # Cancel (also Esc and the close box): trunc16(control - 2) == 0 ; 0x45654a-0x45654d
    if u32[0x499c20] tutorial_runs != 0                          ; 0x456769-0x456770
        TutorialLastMessageShowAgain 0x44d4b6()     # refused: the current message again; the box stays open ; 0x456772-0x456777
    else
        EndDialog 0x4659a7(dialog, argument 2)     # the unit keeps the resets the opening wrote (spec U10) ; 0x456779-0x456782
    end
else if control == 9     # Advice: trunc16(control - 9) == 0 ; 0x456553-0x456557
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a18bc] "You can rename your units and give them battle orders and missions. ...", 4, 0, 0x481b6c)     # buttons 4: OK only; help place 0: none; picture record of the Oolan's Advice boxes ; 0x456784-0x456799
else
    if control == 10, return     # the name box's notifications: nothing ; 0x45655d-0x456560
    return     # any other id: nothing ; 0x456566
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8   ; 0x45679e-0x4567a4
```
