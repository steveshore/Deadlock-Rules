# 0x434904 StockpileDropOnWorldMapTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434904 |
| Name | StockpileDropOnWorldMapTerritory |
| Range | 0x434904-0x434b45 577 sha256:95d42a9a56cbfe7a2c48e15eadbb605b452b51d205abcce07a3ec1fd14db3fdd |
| System | 13 |
| File | 13_interface/0x434904_StockpileDropOnWorldMapTerritory.md |
| Status | written |
| Build order | 24 |
| Tracker | 1112 |
| Rules | R6; R7; UI U6.3 + F37.13 |
| Arguments | stdcall ret 8; x:i32@[ebp+8] (mouse x of the drop in the map-area window, passed by PointerPictureDrop 0x430a38); y:i32@[ebp+0xc] (mouse y of the drop) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4d1e84:i32 territory number the stockpile was picked up from (set by the world-map press 0x434bed); 0x4d1e80:u32 resource number of the stockpile on the pointer (1 to 10 from the stockpile slots; used unchecked as the index of the local amounts); 0x47faf4:u32 isometric world view switch; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells; 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, 400 a row); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the destination's owner; 3 or more a computer); 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x57e498:i32 price per unit offered (written by the dialog's OK 0x44fc4d); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x47fa78:ptr local player record; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a15a8:ptr text "You can only ship resources to territories that another colony owns."; 0x4a15ac:ptr text "Trade Completed!"; 0x4a15b0:ptr text "Your offer is accepted with enthusiasm.  More money is yours!"; 0x4a15b4:ptr text "They like your offer.  Unfortunately, they do not have enough money to pay your price."; 0x4a15b8:ptr text "This colony felt that your offer would cost too much.  They refuse to trade with you."; 0x481bbc: picture record passed as the fifth argument of the message box 0x45a5fc (group 014 frame 14; not read here); 0x481bec: picture record passed to the message box (group 014 frame 17; not read here); source + 0x20 (i8 owner, also compared as u8); destination + 0x1a (i16 territory number), + 0x20 (i8 owner, also compared as u8), + 0x66 + the source's owner (i8 seen level 0 to 4) |
| Writes | none (locals only: the 11 amounts, cleared and then the dropped resource's entry set to the dialog's amount; the move is written by 0x443bb7 through 0x445f7b and the sale by 0x443c1e through 0x44604e) |
| Random | none |
| Calls | 0x424ff8 MainWindowPartAtPoint; 0x431418 WorldMapViewTopDownPointToCell; 0x43238b WorldMapViewIsometricPointToCell; 0x45f34c; 0x45a5fc MessageBoxShow; 0x465ab5; 0x445f7b SendMoveResourcesByHand; 0x4461a4 SendSaleOffer; 0x44604e SendResourceSale; 0x425168 MapAreaRedraw; 0x44c27b ToolbarReadoutsRefresh |
| Called by | ptr in 0x434bed |
| Data | dialogs.json#dialogs.14100; dialogs.json#message_box; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Drops the stockpile resource carried on the pointer onto the territory under the drop point of the world map (spec R6, R7, F37.13): outside the map area, off the map or on the source territory nothing happens (no redraw); on a territory with no owner, or one the source's owner has seen at level 0, Oolan refuses; otherwise it asks the amount in Transfer Materials (14100) and, when both territories have one owner, sends the move by hand (0x445f7b, command 37), else, after making the two tests again, offers the sale (0x4461a4; on the host a computer buyer is taken as declining at once, with nothing sent), makes it on acceptance (0x44604e) and shows the outcome. Every path past those tests, the refusal and Cancel included, ends with the toolbar readouts refresh (0x44c27b) and a map redraw (0x425168), and an accepted sale redraws the map once more before that.

## How it is used

The drop routine that the world-map press 0x434bed attaches to a stockpile's resource icon on the pointer (0x434d79); PointerPictureDrop 0x430a38 runs it with the mouse point on the next press or release in the map area (F37.13). Draw order: it draws no random number itself; MapAreaRedraw 0x425168 (0x434b37, and 0x434b0b after an accepted sale) in the isometric world view (0x47faf4 not 0) runs 0x432dfc, whose sound tick 0x44e7fa can make first-generator draws in its music tick 0x44f5a3 (at most one per tick, only when a track ends during the drawing), and draws nothing in the top-down view; the sends go through SendCommand 0x446945, which draws nothing and waits and applies received commands only for a computer player (0x446989), never for the local player here; the seller's waiting box SaleOfferSellerDialogProcedure 0x4551f4 draws nothing; while it or another modal box (DialogBoxParamA, 0x45a5fc) is open, its message loop lets the main window's timer step GameTimerStep 0x444445 run, with the draws that routine's file gives; 0x445f7b, 0x44604e (through 0x443bb7, 0x443c1e) and ToolbarReadoutsRefresh 0x44c27b (whose colony summary path 0x43f4b5 > 0x43f3b8 > 0x42a312 is only a forecast, spec .344005) draw none.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x3c; push ebx; push esi; push edi     # locals 0x3c bytes ; 0x434904-0x43490c
# i32 part_x, part_y (local_0x4, local_0x8): the drop point within the screen part; i32 column, row (local_0xc, local_0x10): the world cell under it
# i32 amounts[11] (local_0x3c, 0x2c bytes, ending where row begins): the amount of each resource 0 to 10 for the transfer
if MainWindowPartAtPoint 0x424ff8(argument 1, argument 2, address of part_x, address of part_y) != 0, return     # argument 1 mouse x, argument 2 mouse y of the drop; only screen part 0, the map area, goes on (-1: no part, or the battle view); jumps to the frame exit, no refresh ; 0x43490d-0x434922
if u32[0x47faf4] isometric_world_view == 0                       ; 0x434928-0x43492f
    WorldMapViewTopDownPointToCell 0x431418(part_x, part_y, address of column, address of row)     # its result is not read ; 0x434931-0x434944
else
    WorldMapViewIsometricPointToCell 0x43238b(part_x, part_y, address of column, address of row)     # its result is not read ; 0x434946-0x434954
end
if column < 0 or sx8(i8[0x47fb6a] world_width_in_cells) <= column or row < 0 or sx8(i8[0x47fb6b] world_height_in_cells) <= row (signed), return     # outside the map: nothing happens, no refresh ; 0x434959-0x434987
ptr source = 0x4f241e territory_records + u32[0x4d1e84] territory_the_stockpile_was_picked_up_from * 0x6ce     # product signed, lower 32 bits kept ; 0x43498d-0x434997
ptr destination = 0x4f241e + sx16(i16[0x4ee5a0 + row * 400 + column * 10]) * 0x6ce     # world cell + 2: the cell's territory number (row x 0x32 x 8, column x 5 x 2); products signed, lower 32 bits kept ; 0x43499d-0x4349b8
call 0x45f34c(address of amounts, 0, 0x2c)     # C runtime memset, cdecl (the caller removes 0xc bytes): every amount 0 ; 0x4349be-0x4349cb
if destination == source, return     # dropped on the territory it came from: nothing happens, no refresh ; 0x4349ce-0x4349d0
if sx8(i8[destination + 0x20]) == -1 or sx8(i8[destination + 0x66 + sx8(i8[source + 0x20])]) - 1 < 0 (signed)     # the destination has no owner, or the source's owner has seen it at level 0 ; 0x4349d6-0x4349e7
    MessageBoxShow 0x45a5fc(u32[0x4a1054] text_oolans_advice, u32[0x4a15a8] text_you_can_only_ship_resources, 4, 0, 0x481bbc)     # "Oolan's Advice": "You can only ship resources to territories that another colony owns."; buttons 4 (OK), help 0, picture record 0x481bbc; then the refresh below ; 0x4349e9-0x434a03
else
    i32 amount = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x3714, u32[0x4dd8c4] main_window, 0x44ff1b, sx16(i16[destination + 0x1a]))     # Transfer Materials (14100), procedure TransferMaterialsDialogProcedure 0x44ff1b, parameter the destination's territory number; the result is the amount (0 for Cancel) ; 0x434a08-0x434a23
    amounts[u32[0x4d1e80] resource_on_the_pointer] = amount     # i32 at [ebp + resource x 4 - 0x3c]; the resource is not range-tested ; 0x434a28-0x434a2e
    if amount != 0                                               ; 0x434a32-0x434a34
        i32 outcome = 0     # 1 declined, 4 accepted; any other value shows nothing ; 0x434a3a
        if u8[source + 0x20] == u8[destination + 0x20]     # one owner: a move by hand (R6) ; 0x434a3c-0x434a42
            SendMoveResourcesByHand 0x445f7b(source, destination, address of amounts)     # its result (the fee, or -1 when the move is refused) is not read; outcome stays 0 ; 0x434a44-0x434a4f
        else if sx8(i8[destination + 0x20]) + 1 != 0 and sx8(i8[destination + 0x66 + sx8(i8[source + 0x20])]) - 1 >= 0 (signed)     # the two tests above made again after the dialog; when either fails outcome stays 0 ; 0x434a51-0x434a62
            if u32[0x4dd920] local_player == u32[0x47fab8] host_player and sx8(i8[0x4ed50d + sx8(i8[destination + 0x20]) * 0x25e]) > 2 (signed)     # this machine is the host and the buyer (the destination's owner) is a computer colony: player records + 1 player type 3 or more; index x 0x12f x 2 ; 0x434a64-0x434a86
                outcome = 1     # declined at once: no offer is sent ; 0x434aa8
            else
                outcome = SendSaleOffer 0x4461a4(source, destination, u32[0x4d1e80] resource_on_the_pointer, amounts[u32[0x4d1e80]], u32[0x57e498] price_per_unit_offered)     # command 38 and the seller's waiting box; the box's end code ; 0x434a88-0x434aa6
            end
        end
        if outcome - 1 == 0     # declined ; 0x434aad-0x434aae
            MessageBoxShow 0x45a5fc(u32[0x4a15ac] text_trade_completed, u32[0x4a15b8] text_offer_would_cost_too_much, 4, 0, 0x481bec)     # "Trade Completed!": "This colony felt that your offer would cost too much.  They refuse to trade with you." ; 0x434b12-0x434b27
        else if outcome - 1 - 3 == 0     # accepted (4) ; 0x434ab0-0x434ab3
            if SendResourceSale 0x44604e(source, destination, u32[0x4d1e80], amounts[u32[0x4d1e80]], u32[0x57e498]) != 0     # the sale on this machine and command 40; 1 made ; 0x434ab5-0x434ad3
                MessageBoxShow 0x45a5fc(u32[0x4a15ac] text_trade_completed, u32[0x4a15b0] text_offer_accepted, 4, 0, 0x481bec)     # "Trade Completed!": "Your offer is accepted with enthusiasm.  More money is yours!" ; 0x434ad5-0x434aef
            else
                MessageBoxShow 0x45a5fc(u32[0x4a15ac] text_trade_completed, u32[0x4a15b4] text_not_enough_money, 4, 0, 0x481bec)     # "Trade Completed!": "They like your offer.  Unfortunately, they do not have enough money to pay your price." ; 0x434af1-0x434b06
            end
            MapAreaRedraw 0x425168()     # the map is redrawn here and again below ; 0x434b0b-0x434b10
        end
    end
end
ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78] local_player_record) ; 0x434b2c-0x434b32
MapAreaRedraw 0x425168()                                         ; 0x434b37
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x434b3c-0x434b42
```
