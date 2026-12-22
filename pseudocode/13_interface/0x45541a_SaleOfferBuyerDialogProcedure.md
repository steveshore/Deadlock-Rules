# 0x45541a SaleOfferBuyerDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45541a |
| Name | SaleOfferBuyerDialogProcedure |
| Range | 0x45541a-0x4556e5 715 sha256:8943dc1af06c666547d7a7b4be228b0e457c6112b943b8e60b16daa2f84b914c |
| System | 13 |
| File | 13_interface/0x45541a_SaleOfferBuyerDialogProcedure.md |
| Status | written |
| Build order | 23 |
| Tracker | 1891 |
| Rules | R7; Diplomacy; UI U6.2 + F37.4 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the buyer's sale offer box, template 10400); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_CTLCOLORSTATIC: the device context; WM_COMMAND: the command id in the low 16 bits; WM_TIMER: the timer id, not read); long_parameter:ptr@[ebp+0x14] (WM_INITDIALOG: the command 38 record, from ReceiveSaleOffer 0x4460d7; WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record, + 0x14 the control's window, + 0x18 its device context) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_DRAWITEM, WM_COMMAND and WM_TIMER; the label brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_DESTROY and every other message. The box's end code (EndDialog): 0 declined (Cancel or Esc) or no timer, 1 once the seller's cell holds 3 or 4 (not used by its caller) |
| Reads | offer + 0x12 (u16 source territory number << 8 \| target territory number), + 0x14 (u16 amount), + 0x16 (u16 resource << 8 \| price per unit); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); source territory + 0x20 (i8 owner, the seller); target territory + 0 (name text, address passed to sprintf); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name texts (one per race); 0x4a111c:ptr resource name texts with units by resource number (1 to 10 read); 0x4a1388:ptr text "An offer to you" (title); 0x4a138c:ptr text "The %s offer to transfer %d %s to %s for %d credits per unit. ... It would cost us an additional %d credits to transfer the materials. ... The total cost would be %d credits."; 0x4a1390:ptr text "You sell resources by clicking and dragging them onto another colony's territory. ..." (Advice); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4dd920:u32 local player (the buyer); 0x57e9a0:u32 seller answer cells (0x57e9a0 + 4 x player, the seller's read on each tick); 0x57e9bc:u32 timer id of the buyer's box; 0x57e9c0:i32 seller of the open offer; 0x4dd8e0:u32 background tile bitmap; 0x481bbc frame 14 of sprite group 014 (list 0x481adc), the box's picture and the Advice box's picture (address passed on); 0x4aec27 text "Couldn't get system timer to receive message." (address passed on); draw-item record + 0x14 (u32 control window), + 0x18 (u32 device context); the window's GWL_USERDATA (timer id in the low byte, seller << 8) |
| Writes | 0x57e9a0:u32 seller answer cells (the seller's, 0x57e9a0 + 4 x seller, set to 0 on opening); 0x57e9bc:u32 timer id of the buyer's box (SetTimer's result on opening, GWL_USERDATA's low byte on WM_DESTROY); 0x57e9c0:i32 seller of the open offer (the source territory's owner on opening, then GWL_USERDATA >> 8 on each command and tick); 0x480120:u32 capsule being applied (0 on opening); the window's GWL_USERDATA (seller << 8 \| timer id, on opening); the 512-byte local text of text 8 (ebp-0x20c) and the locals ebp-4 (target territory), ebp-8 (resource), ebp-0xc (price); what the command receiver 0x44717a changes for the commands applied on each tick (through 0x446b9e) |
| Random | none |
| Calls | 0x43acea PaintingDrawInOwnerDrawnControl; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465935; 0x465941; 0x465aaf; 0x465a61; 0x4659c5; 0x443f34 ShippingPriceBetweenTerritories; 0x461e8c; 0x465a55; 0x465a37; 0x430287 DebugLogMessageWrite; 0x4659a7; 0x441339 DialogPlaceCenteredUpperThird; 0x465a31; 0x4460ba SendSaleOfferAnswer; 0x446aaa NetworkSendQueueWaitUntilEmpty; 0x45a5fc MessageBoxShow; 0x446b9e NetworkCapsuleQueueApplyNext |
| Called by | ptr in 0x4460d7; export @QuerryBuyDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10400; strings.json#tables.string_pointers; strings.json#tables.code_literals; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Dialog procedure of the buyer's sale offer box (template 10400, exported as QuerryBuyDialog; spec R7): on opening it titles the box "An offer to you", removes Shut Down, writes the offer into text 8 (seller's race, amount, resource, target territory, price per unit, shipping = 0x443f34 per-unit price x amount, total = amount x price + shipping, all 32-bit signed and wrapping), keeps the seller in 0x57e9c0, clears the seller's answer cell, starts a 500-millisecond timer and clears the guard 0x480120. OK sends command 39 answer 2 (accepted) and leaves the box open, Cancel or Esc sends answer 1 (declined) and closes with 0, Advice shows Oolan's Advice; each tick first applies every waiting received command (0x446b9e), then closes the box with 1 once the seller's cell holds 3 (withdrawn) or 4 (completed).

## How it is used

Opened by ReceiveSaleOffer 0x4460d7 (DialogBoxParamA, lParam the command 38 record) when the local player owns the target territory. That runs inside command 38's apply (0x446b9e > 0x44717a, with 0x480120 set, usually under the per-tick work 0x444445, whose own guard 0x5728c0 then keeps the main window's timer from applying anything), so the box clears 0x480120 and applies the received commands itself on each tick. Its end code is not used: ReceiveSaleOffer reads the seller's answer cell after it closes (3 'Offer Withdrawn.', 4 'Sale Completed.'). It draws no random number itself; the commands it applies on each tick go through the command receiver 0x44717a, so their draws are those of the commands applied.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20c; push ebx; push esi; push edi ; 0x45541a-0x455425
ptr dialog = argument 1     # the buyer's sale offer box (template 10400) ; 0x455426
u32 message = argument 2     # Windows message number         ; 0x455429
# local_0x20c is the 512-byte text buffer for text 8; local_0x4, local_0x8, local_0xc hold the target territory, the resource and the price
if message > 0x110 (signed)                                   ; 0x45542c-0x455431
    if message == 0x111, go to command     # WM_COMMAND (message - 0x111) ; 0x45544d-0x455452
    if message == 0x113, go to timer     # WM_TIMER (message - 0x111 - 2) ; 0x455458-0x45545b
    if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x113 - 0x25) ; 0x455461-0x455464
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush; jumps to the frame exit ; 0x45549b-0x4554ac
    end
    return 0     # any other message above 0x110; jumps to the shared exit ; 0x455466
else if message == 0x110, go to init     # WM_INITDIALOG       ; 0x455433
else if message == 2     # WM_DESTROY (message - 2)           ; 0x455439-0x45543c
    u32[0x57e9bc] = GetWindowLongA 0x465935(dialog, -21) & 0xff     # 0x57e9bc timer id of the buyer's box, from GWL_USERDATA's low byte ; 0x4554b1-0x4554be
    KillTimer 0x465941(dialog, u32[0x57e9bc])                 ; 0x4554c3-0x4554ca
    return 0     # jumps to the shared exit                   ; 0x4554cf-0x4554d1
else if message == 0x14     # WM_ERASEBKGND (message - 2 - 0x12) ; 0x45543e-0x455441
    DialogBackgroundErase 0x43b1e0(dialog)                    ; 0x45548b-0x45548c
    return 1     # jumps to the frame exit                    ; 0x455491-0x455496
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any owner-drawn control, no control id test ; 0x455443-0x455446
    # argument 4 is the draw-item record: + 0x14 the control's window, + 0x18 its device context
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481bbc)     # frame 14 of sprite group 014 (list 0x481adc); argument 4 is read again for each field ; 0x45546b-0x45547c
    return 1     # jumps to the frame exit                    ; 0x455481-0x455486
end
return 0     # any other message; jumps to the shared exit    ; 0x455448

init: SetWindowTextA 0x465aaf(dialog, u32[0x4a1388])     # title "An offer to you" ; 0x4554d6-0x4554dd
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 0xa))     # removes Shut Down (id 10) ; 0x4554e2-0x4554eb
ptr offer = argument 4     # the command 38 record from ReceiveSaleOffer 0x4460d7 ; 0x4554f0
ptr source = 0x4f241e + (zx16(u16[offer + 0x12]) >> 8) * 0x6ce     # the seller's territory: the high byte of the territory pair; territory records 0x6ce bytes from 0x4f241e ; 0x4554f3-0x455500
ptr destination = 0x4f241e + (u16[offer + 0x12] & 0xff) * 0x6ce     # local_0x4, the target territory (the local player's): the low byte ; 0x455506-0x45551c
i32 amount = zx16(u16[offer + 0x14])     # the amount offered ; 0x45551f
i32 resource = zx16(u16[offer + 0x16]) >> 8     # local_0x8, the resource number 1 to 10: the high byte ; 0x455523-0x45552a
i32 price = u16[offer + 0x16] & 0xff     # local_0xc, the price per unit (only 8 bits travel): the low byte ; 0x45552d-0x455536
i32 shipping_per_unit = ShippingPriceBetweenTerritories 0x443f34(source, destination)     # the shipping price per unit for the source's owner ; 0x455539-0x45553d
i32 shipping = lower32(shipping_per_unit * amount)     # signed 64-bit product, the upper half is not used ; 0x455542
i32 total = amount * price + shipping     # signed, lower 32 bits kept; wraps ; 0x455544-0x45554a
call 0x461e8c(address of local_0x20c, u32[0x4a138c], u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[source + 0x20]) * 0x25e]) * 4], amount, u32[0x4a111c + resource * 4], destination, price, shipping, total)     # C runtime sprintf: "The %s offer to transfer %d %s to %s for %d credits per unit. ... an additional %d credits ... The total cost would be %d credits." with the race name of the source's owner (player records + 2 race, index x 0x12f x 2), the resource name with its unit ('tons of food' ...) and the target territory's name (record + 0); cdecl, caller removes 36 bytes ; 0x45554c-0x45558a
SetDlgItemTextA 0x465a55(dialog, 8, address of local_0x20c)     # text 8 ; 0x45558d-0x455597
u32[0x57e9c0] = sx8(i8[source + 0x20])     # 0x57e9c0 the seller of the open offer: the source territory's owner ; 0x45559c-0x4555a0
u32[0x57e9a0 + u32[0x57e9c0] * 4] = 0     # the seller's answer cell: no answer yet ; 0x4555a5-0x4555ac
u32[0x57e9bc] = SetTimer 0x465a37(dialog, 1, 0x1f4, 0)     # timer 1, every 500 milliseconds; 0x57e9bc keeps its id ; 0x4555b3-0x4555c2
if u32[0x57e9bc] == 0     # tested from eax                ; 0x4555c7-0x4555c9
    DebugLogMessageWrite 0x430287(0x4aec27)     # DEBUG.TXT line "Couldn't get system timer to receive message." ; 0x4555cb-0x4555d0
    EndDialog 0x4659a7(dialog, 0)     # the box closes with 0 without sending command 39; the steps below still run; then jumps past the else ; 0x4555d5-0x4555dd
else
    DialogPlaceCenteredUpperThird 0x441339(dialog)            ; 0x4555df-0x4555e0
end
SetWindowLongA 0x465a31(dialog, -21, (u32[0x57e9c0] << 8) | u32[0x57e9bc])     # GWL_USERDATA: seller << 8 (wraps) | timer id ; 0x4555e5-0x4555f7
u32[0x480120] = 0     # 0x480120 capsule being applied: cleared, so that received commands are applied again while the box is open (the box opens inside command 38's apply) ; 0x4555fc-0x4555fe
return 1     # jumps to the frame exit                        ; 0x455603-0x455608

command: u32[0x57e9c0] = GetWindowLongA 0x465935(dialog, -21) >> 8 (signed, rounds toward minus infinity)     # GWL_USERDATA: the seller ; 0x45560d-0x455618
u16 command_id = u16 argument 3     # the command id, the low 16 bits of the wParam ; 0x45561d
if trunc16(command_id - 1) == 0     # id 1, OK: accept      ; 0x455621-0x455624
    SendSaleOfferAnswer 0x4460ba(2, u32[0x57e9c0], u32[0x4dd920])     # command 39: answer 2 (accepted) for the seller's cell, with the local player ; 0x455633-0x455641
    NetworkSendQueueWaitUntilEmpty 0x446aaa()     # the box stays open (OK and Cancel stay active); then jumps to the return ; 0x455646-0x45564b
else if trunc16(command_id - 1 - 1) == 0     # id 2, Cancel or Esc: decline ; 0x455626-0x455629
    SendSaleOfferAnswer 0x4460ba(1, u32[0x57e9c0], u32[0x4dd920])     # command 39: answer 1 (declined) for the seller's cell ; 0x45564d-0x45565b
    NetworkSendQueueWaitUntilEmpty 0x446aaa()                 ; 0x455660
    EndDialog 0x4659a7(dialog, 0)     # closes with 0; then jumps to the return ; 0x455665-0x45566d
else if trunc16(command_id - 1 - 1 - 7) == 0     # id 9, Advice; any other id goes to the return (0x455631) ; 0x45562b-0x455631
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1390], 4, 0, 0x481bbc)     # title "Oolan's Advice", text "You sell resources by clicking and dragging them onto another colony's territory. ...", buttons 4 (OK), no help, picture frame 14 of group 014 ; 0x45566f-0x455684
end
return 1     # jumps to the frame exit                        ; 0x455689-0x45568e

timer: while NetworkCapsuleQueueApplyNext 0x446b9e() != 0     # applies the received commands one by one until none waits (command 39 among them) ; 0x455690-0x455697
end
u32[0x57e9c0] = GetWindowLongA 0x465935(dialog, -21) >> 8 (signed, rounds toward minus infinity)     # GWL_USERDATA: the seller ; 0x455699-0x4556a4
u32 answer = u32[0x57e9a0 + u32[0x57e9c0] * 4]     # the seller's answer cell, set by command 39 (0x4460a1) ; 0x4556a9-0x4556ae
if answer == 3     # withdrawn by the seller (answer - 3 borrows for 0 to 2, which go to the return at 0x4556b8) ; 0x4556b5-0x4556ba
    EndDialog 0x4659a7(dialog, 1)     # closes with 1; then jumps to the return ; 0x4556c1-0x4556c9
else if answer == 4     # sale completed by the seller's machine; any other value goes to the return (0x4556bf) ; 0x4556bc-0x4556bf
    EndDialog 0x4659a7(dialog, 1)     # closes with 1          ; 0x4556cb-0x4556ce
end
return 1     # jumps to the frame exit                        ; 0x4556d3-0x4556d8
return 0     # shared exit                                    ; 0x4556da
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x4556dc-0x4556e2
```
