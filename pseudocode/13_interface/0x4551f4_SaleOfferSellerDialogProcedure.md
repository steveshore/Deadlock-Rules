# 0x4551f4 SaleOfferSellerDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4551f4 |
| Name | SaleOfferSellerDialogProcedure |
| Range | 0x4551f4-0x45541a 550 sha256:0e2c0dd474145e808f84109e159c2c5cb2e62847490d9608ce4216e648c343a8 |
| System | 13 |
| File | 13_interface/0x4551f4_SaleOfferSellerDialogProcedure.md |
| Status | written |
| Build order | 23 |
| Tracker | 1890 |
| Rules | R7; Diplomacy; UI U6.2 + F37.4 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the seller's sale offer box, template 10400); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_CTLCOLORSTATIC: the device context; WM_COMMAND: the command id in the low 16 bits; WM_TIMER: the timer id, not read); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: the buyer's player number, from SendSaleOffer 0x4461a4; WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record, + 0x14 the control's window, + 0x18 its device context) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND, WM_DRAWITEM, WM_COMMAND and WM_TIMER; the label brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_DESTROY and every other message. The box's end code (EndDialog): 1 declined, 4 accepted and completed, 3 withdrawn (Cancel or Esc, or no timer) |
| Reads | 0x4dd920:u32 local player (the seller); 0x57e9a0:u32 seller answer cells (0x57e9a0 + 4 x player, the local player's read on each tick); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name texts (one per race); 0x4a137c:ptr text "Making an Offer" (title); 0x4a1380:ptr text "Making offer to the %s"; 0x4a1384:ptr text "This colony is considering your offer.  You can wait to see if they accept your price or you can cancel the sale." (Advice); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4dd8e0:u32 background tile bitmap; 0x481bbc frame 14 of sprite group 014 (list 0x481adc), the box's picture and the Advice box's picture (address passed on); 0x4aebfc text "Couldn't get system timer to send message." (address passed on); draw-item record + 0x14 (u32 control window), + 0x18 (u32 device context); the window's GWL_USERDATA (timer id in the low byte, buyer << 8) |
| Writes | 0x57e9a0:u32 seller answer cells (the local player's, 0x57e9a0 + 4 x local player, set to 0 on opening); the window's GWL_USERDATA (timer id \| buyer << 8, on opening); the 128-byte local text of text 8 (ebp-0x80) |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; 0x465935; 0x465941; 0x465aaf; 0x465a61; 0x4659c5; 0x461e8c; 0x465a55; 0x465a37; 0x430287 DebugLogMessageWrite; 0x4659a7; 0x441339 DialogPlaceCenteredUpperThird; 0x465a31; 0x4460ba SendSaleOfferAnswer; 0x446aaa NetworkSendQueueWaitUntilEmpty; 0x45a5fc MessageBoxShow |
| Called by | ptr in 0x4461a4; export @QuerrySellDialog$qpvuiuil |
| Data | dialogs.json#dialogs.10400; strings.json#tables.string_pointers; strings.json#tables.code_literals; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Dialog procedure of the seller's sale offer box (template 10400, exported as QuerrySellDialog; spec R7): on opening it titles the box "Making an Offer", shows "Making offer to the <buyer's race>", removes Shut Down and OK, clears the local player's answer cell 0x57e9a0 and starts a 500-millisecond timer; Cancel or Esc sends command 39 answer 3 (withdrawn, 0x4460ba) and closes with 3, Advice shows Oolan's Advice. On each tick answer 1 (declined) closes the box with 1, and answer 2 (accepted) sends command 39 answer 4 (sale completed) and closes with 4.

## How it is used

Opened by SendSaleOffer 0x4461a4 (DialogBoxParamA, lParam the buyer) right after command 38 is sent; its end code is SendSaleOffer's result, which the resource drop 0x434904 reads at 0x434aad: 1 shows the declined message, 4 runs the sale (SendResourceSale 0x44604e) and its message, 3 does nothing. The buyer's answer reaches the cell while the box is open through the main window: the modal loop dispatches the main window's WM_TIMER to 0x445199, whose per-tick work 0x444445 applies the received commands (0x446b9e, command 39 stored by 0x4460a1). It draws no random number, and its callees' cells list no draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx; push esi; push edi ; 0x4551f4-0x4551fc
ptr dialog = argument 1     # the seller's sale offer box (template 10400) ; 0x4551fd
u32 message = argument 2     # Windows message number         ; 0x455200
# local_0x80 is the 128-byte text buffer for text 8
if message > 0x110 (signed)                                   ; 0x455203-0x455208
    if message == 0x111, go to command     # WM_COMMAND (message - 0x111) ; 0x455224-0x455229
    if message == 0x113, go to timer     # WM_TIMER (message - 0x111 - 2) ; 0x45522f-0x455232
    if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x113 - 0x25) ; 0x455238-0x45523b
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush; jumps to the frame exit ; 0x455252-0x455263
    end
    return 0     # any other message above 0x110; jumps to the shared exit ; 0x45523d
else if message == 0x110, go to init     # WM_INITDIALOG       ; 0x45520a
else if message == 2     # WM_DESTROY (message - 2)           ; 0x455210-0x455213
    u32 timer_id = GetWindowLongA 0x465935(dialog, -21) & 0xff     # GWL_USERDATA: the low byte is the timer id ; 0x455288-0x455292
    KillTimer 0x465941(dialog, timer_id)                      ; 0x455298-0x45529a
    return 0     # jumps to the shared exit                   ; 0x45529f-0x4552a1
else if message == 0x14     # WM_ERASEBKGND (message - 2 - 0x12) ; 0x455215-0x455218
    DialogBackgroundErase 0x43b1e0(dialog)                    ; 0x455242-0x455243
    return 1     # jumps to the frame exit                    ; 0x455248-0x45524d
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any owner-drawn control, no control id test ; 0x45521a-0x45521d
    # argument 4 is the draw-item record: + 0x14 the control's window, + 0x18 its device context
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14], u32[argument 4 + 0x18], 0x481bbc)     # frame 14 of sprite group 014 (list 0x481adc); argument 4 is read again for each field ; 0x455268-0x455279
    return 1     # jumps to the frame exit                    ; 0x45527e-0x455283
end
return 0     # any other message; jumps to the shared exit    ; 0x45521f

init: SetWindowTextA 0x465aaf(dialog, u32[0x4a137c])     # title "Making an Offer" ; 0x4552a6-0x4552ad
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 0xa))     # removes Shut Down (id 10) ; 0x4552b2-0x4552bb
i32 buyer = argument 4     # the buyer's player number (the target territory's owner, from SendSaleOffer 0x4461a4) ; 0x4552c0
call 0x461e8c(address of local_0x80, u32[0x4a1380], u32[0x4a1068 + sx8(i8[0x4ed50e + argument 4 * 0x25e]) * 4])     # C runtime sprintf: "Making offer to the %s" with the buyer's race name (player records + 2 race; argument 4 read again, index x 0x12f x 2); cdecl, caller removes 12 bytes ; 0x4552c3-0x4552e8
SetDlgItemTextA 0x465a55(dialog, 8, address of local_0x80)     # text 8 ; 0x4552eb-0x4552f2
u32[0x57e9a0 + u32[0x4dd920] * 4] = 0     # the local player's (the seller's) answer cell: no answer yet ; 0x4552f7-0x4552fe
u32 timer = SetTimer 0x465a37(dialog, 1, 0x1f4, 0)     # timer 1, every 500 milliseconds ; 0x455305-0x455314
if timer == 0                                                 ; 0x455316-0x455318
    DebugLogMessageWrite 0x430287(0x4aebfc)     # DEBUG.TXT line "Couldn't get system timer to send message." ; 0x45531a-0x45531f
    EndDialog 0x4659a7(dialog, 3)     # the box closes with 3 (withdrawn) without sending command 39; the steps below still run; then jumps past the else ; 0x455324-0x45532c
else
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # removes OK (id 1): the seller can only wait or cancel ; 0x45532e-0x455337
    DialogPlaceCenteredUpperThird 0x441339(dialog)            ; 0x45533c-0x45533d
end
SetWindowLongA 0x465a31(dialog, -21, timer | (buyer << 8))     # GWL_USERDATA: buyer << 8 (wraps) | timer id ; 0x455342-0x45534b
return 1     # jumps to the frame exit                        ; 0x455350-0x455355

command: u16 command_id = u16 argument 3     # the command id, the low 16 bits of the wParam; eax's upper half is 0 here (message - 0x111) ; 0x45535a
if trunc16(command_id - 1) < 2 (unsigned)     # ids 1 and 2 (OK, removed at opening, and Cancel or Esc); the decrement is 32-bit, the test 16-bit ; 0x45535e-0x455363
    i32 buyer_again = GetWindowLongA 0x465935(dialog, -21) >> 8 (signed, rounds toward minus infinity)     # GWL_USERDATA: the buyer ; 0x45536d-0x455377
    SendSaleOfferAnswer 0x4460ba(3, u32[0x4dd920], buyer_again)     # command 39: answer 3 (offer withdrawn) for the local player's (the seller's) cell ; 0x45537a-0x455383
    NetworkSendQueueWaitUntilEmpty 0x446aaa()                 ; 0x455388
    EndDialog 0x4659a7(dialog, 3)     # closes with 3 (withdrawn); then jumps to the return ; 0x45538d-0x455395
else if trunc16(command_id - 1 - 2 - 6) == 0     # id 9, Advice; any other id goes to the return (0x45536b) ; 0x455365-0x45536b
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1384], 4, 0, 0x481bbc)     # title "Oolan's Advice", text "This colony is considering your offer. ...", buttons 4 (OK), no help, picture frame 14 of group 014 ; 0x455397-0x4553ac
end
return 1     # jumps to the frame exit                        ; 0x4553b1-0x4553b6

timer: i32 buyer_now = GetWindowLongA 0x465935(dialog, -21) >> 8 (signed, rounds toward minus infinity)     # GWL_USERDATA: the buyer ; 0x4553b8-0x4553c2
u32 answer = u32[0x57e9a0 + u32[0x4dd920] * 4]     # the local player's (the seller's) answer cell, set by command 39 (0x4460a1) ; 0x4553c5-0x4553ca
if answer == 1     # declined (answer - 1 borrows for 0, which goes to the return at 0x4553d4) ; 0x4553d1-0x4553d6
    EndDialog 0x4659a7(dialog, 1)     # closes with 1 (declined); then jumps to the return ; 0x4553e3-0x4553eb
else if answer == 2     # accepted; 3 and 4 (the sub of 2 borrows at 0x4553df) and every other value go to the return without action ; 0x4553d8-0x4553e1
    SendSaleOfferAnswer 0x4460ba(4, u32[0x4dd920], buyer_now)     # command 39: answer 4 (sale completed) for the seller's cell ; 0x4553ed-0x4553f6
    NetworkSendQueueWaitUntilEmpty 0x446aaa()                 ; 0x4553fb
    EndDialog 0x4659a7(dialog, 4)     # closes with 4 (accepted): SendSaleOffer returns 4 and the drop 0x434904 makes the sale ; 0x455400-0x455403
end
return 1     # jumps to the frame exit                        ; 0x455408-0x45540d
return 0     # shared exit                                    ; 0x45540f
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x455411-0x455417
```
