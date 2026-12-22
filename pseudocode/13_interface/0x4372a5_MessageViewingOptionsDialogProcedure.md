# 0x4372a5 MessageViewingOptionsDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4372a5 |
| Name | MessageViewingOptionsDialogProcedure |
| Range | 0x4372a5-0x4373ba 277 sha256:cfad533d2bde25beaba4175960f6907f05e80099cc6805cb74e81031564c0cfa |
| System | 13 |
| File | 13_interface/0x4372a5_MessageViewingOptionsDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 1176 |
| Rules | Appendix: Event messages |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Message Viewing Options dialog, template 14500); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: control id in the low 16 bits; WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORBTN and WM_CTLCOLORSTATIC: the control) |
| Returns | i32@eax 1 for WM_INITDIALOG and WM_ERASEBKGND; the brush of 0x43b1b7 for WM_CTLCOLORBTN and of 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_COMMAND and every other message |
| Reads | 0x47fafc:i32 Message Viewing Options switches (16, one per category: 0 ignore, 1 log and show, 2 log only); 0x4d1e8c:i32 copy of the 16 switches kept at the opening (64 bytes, copied back by Cancel); 0x4dd8e0:u32 background tile bitmap |
| Writes | 0x47fafc:i32 Message Viewing Options switches (16, one per category: 0 ignore, 1 log and show, 2 log only); 0x4d1e8c:i32 copy of the 16 switches, made at the opening (64 bytes) |
| Random | none |
| Calls | 0x45f2dc; 0x4659e3; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x4659a7 |
| Called by | ptr in 0x4373ba; export @MessageFilterDialog$qpvuiuil |
| Data | dialogs.json#dialogs.14500; setup.json#tables.message_switches |
| Tests |  |

## What it does

Dialog procedure of Message Viewing Options (14500): on opening it keeps a copy of the 16 message switches and sets the boxes from them, and a click on box 10 to 23 steps that switch 0, 1, 2, 0. OK closes and keeps the switches; Cancel puts the copy back and closes.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x4372a5-0x4372a9
ptr dialog = argument 1                                      ; 0x4372aa
u32 message = argument 2     # Windows message number        ; 0x4372ad
if message > 0x111 (signed)                                  ; 0x4372b0-0x4372b5
    if message == 0x135     # WM_CTLCOLORBTN                 ; 0x4372ce-0x4372d3
        return DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3, argument 4)     # device context, control; returns the brush; jumps to the frame exit ; 0x43733f-0x43734a
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x135 - 3); any other message above 0x111 returns 0 below ; 0x4372d5-0x4372da
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0] background_tile_bitmap)     # device context, control, bitmap; returns the brush; jumps to the frame exit ; 0x43732c-0x43733d
    end
else if message == 0x111     # WM_COMMAND                    ; 0x4372b7
    u16 command = u16 argument 3     # the low 16 bits: the control id ; 0x43734c
    if command == 1     # OK                                 ; 0x437350-0x437353
        EndDialog 0x4659a7(dialog, argument 3)     # closes and keeps the switches ; 0x437365-0x43736e
    else if command == 2     # Cancel                        ; 0x437355-0x437358
        memcpy 0x45f2dc(0x47fafc, 0x4d1e8c, 0x40)     # destination, source, 64 bytes: the 16 switches kept at the opening are put back; C runtime, cdecl ; 0x437370-0x437381
        EndDialog 0x4659a7(dialog, argument 3)               ; 0x437384-0x43738d
    else if command >= 10 and command <= 23     # the 14 boxes; the code tests trunc16(command - 10) < 14 (unsigned) ; 0x43735a-0x437363
        i32 switch_number = zx16(u16 argument 3) - 10     # the message category, 0 to 13 ; 0x43738f-0x437393
        i32[0x47fafc + switch_number * 4] = i32[0x47fafc + switch_number * 4] + 1     # 0 ignore, 1 log and show, 2 log only ; 0x437396
        if i32[0x47fafc + switch_number * 4] > 2 (signed)    ; 0x43739d-0x4373a7
            i32[0x47fafc + switch_number * 4] = 0            ; 0x4373a9-0x4373ab
        end
    end
    # every command returns 0 below
else if message == 0x14     # WM_ERASEBKGND                  ; 0x4372bd-0x4372c0
    DialogBackgroundErase 0x43b1e0(dialog)     # paints the tiled background ; 0x43731c-0x43731d
    return 1     # jumps to the frame exit                   ; 0x437322-0x437327
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0xfc); any other message returns 0 below ; 0x4372c2-0x4372c9
    memcpy 0x45f2dc(0x4d1e8c, 0x47fafc, 0x40)     # destination, source, 64 bytes: keeps a copy of the 16 switches for Cancel; C runtime, cdecl ; 0x4372df-0x4372f0
    i32 box = 0                                              ; 0x4372f3
    while box < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x437307-0x43730a
        CheckDlgButton 0x4659e3(dialog, box + 10, i32[0x47fafc + box * 4])     # 0 unchecked, 1 checked, 2 gray; the template has no controls 24 and 25 ; 0x4372f5-0x437301
        box = box + 1                                        ; 0x437306
    end
    DialogPlaceCenteredUpperThird 0x441339(dialog)           ; 0x43730c-0x43730d
    return 1     # jumps to the frame exit                   ; 0x437312-0x437317
end
return 0                                                     ; 0x4373b2
frame pop esi; pop ebx; pop ebp; ret 0x10                    ; 0x4373b4-0x4373b7
```
