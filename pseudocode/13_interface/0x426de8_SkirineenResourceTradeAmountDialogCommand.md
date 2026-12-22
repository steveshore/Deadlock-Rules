# 0x426de8 SkirineenResourceTradeAmountDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426de8 |
| Name | SkirineenResourceTradeAmountDialogCommand |
| Range | 0x426de8-0x426f31 329 sha256:15c1475566e1861f956a77e4ade2fe5c87c969ed8a76487db4e8a6a46fcdce41 |
| System | 13 |
| File | 13_interface/0x426de8_SkirineenResourceTradeAmountDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 868 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of Trading Materials 13050); command_word:u32@[ebp+0xc] (WM_COMMAND word parameter: control id in the low 16 bits, notification code in the high 16 bits) |
| Returns | none (eax is left as the last step left it; the caller 0x426f99 returns 0) |
| Reads | 0x4bf750:u32 buying (1 a purchase, 0 a sale); 0x4bf758:u32 amount to trade (read back) |
| Writes | 0x4bf758:u32 amount to trade; local_0x8 (ebp-0x8, the credits the trade costs or brings, filled by 0x4267b6); local_0x4 (ebp-0x4, GetDlgItemInt's success flag, not read) |
| Random | none |
| Calls | 0x465977; 0x4659a7; 0x4267b6 SkirineenResourceTradeAmountCut; 0x465a5b; 0x426c33 SkirineenResourceTradeAmountDialogTextSet |
| Called by | 0x426f99 SkirineenResourceTradeAmountDialogProcedure |
| Data | dialogs.json#dialogs.13050 |
| Tests |  |

## What it does

Handles the commands of Trading Materials 13050: OK closes it with the typed amount and Cancel with 0; the arrows 53 and 63 step the amount down or up by 1, cut it to what the trade allows (0x4267b6) and show it. Typing in edit control 10 cuts the amount and updates the total in text 80, but leaves the typed number.

## How it is used

The amount OK returns is the typed number, not cut here; the opener 0x42697a cuts it.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx          ; 0x426de8-0x426dee
u32 command_word = argument 2     # WM_COMMAND word parameter: control id in the low 16 bits, notification code in the high 16 bits ; 0x426def
ptr dialog = argument 1                                      ; 0x426df2
u32 control = zx16(trunc16(command_word))                    ; 0x426df5
# local_0x4 receives GetDlgItemInt's success flag (never read); local_0x8 receives the credits the trade costs or brings
if control > 10 (signed)                                     ; 0x426df8-0x426dfb
    if control == 53     # the minus arrow                   ; 0x426e0e-0x426e11
        u32[0x4bf758] amount = GetDlgItemInt 0x465977(dialog, 10, address of local_0x4, 0) - 1     # edit control 10 read as an unsigned number, less 1; 0 gives -1, which the cut below makes 0 ; 0x426e52-0x426e61
        u32[0x4bf758] amount = SkirineenResourceTradeAmountCut 0x4267b6(u32[0x4bf758] amount, u32[0x4bf750] buying, address of local_0x8)     # cut to what the trade allows ; 0x426e66-0x426e7b
        SetDlgItemInt 0x465a5b(dialog, 10, u32[0x4bf758] amount, 0)     # the cut amount back into the edit control ; 0x426e80-0x426e8b
        SkirineenResourceTradeAmountDialogTextSet 0x426c33(dialog, local_0x8)     # text 80 with the new total ; 0x426e90-0x426e99
    else if control == 63     # the plus arrow (control - 53 - 10); any other control above 10 does nothing ; 0x426e13-0x426e1c
        u32[0x4bf758] amount = GetDlgItemInt 0x465977(dialog, 10, address of local_0x4, 0) + 1     # the typed amount plus 1 ; 0x426e9e-0x426ead
        u32[0x4bf758] amount = SkirineenResourceTradeAmountCut 0x4267b6(u32[0x4bf758] amount, u32[0x4bf750] buying, address of local_0x8) ; 0x426eb2-0x426ec7
        SetDlgItemInt 0x465a5b(dialog, 10, u32[0x4bf758] amount, 0) ; 0x426ecc-0x426ed7
        SkirineenResourceTradeAmountDialogTextSet 0x426c33(dialog, local_0x8) ; 0x426edc-0x426ee5
    end
else if control == 10     # the amount edit control          ; 0x426dfd
    if trunc16(command_word >> 16 (unsigned)) == 0x400     # EN_UPDATE: the typed text has changed ; 0x426ee7-0x426ef2
        u32[0x4bf758] amount = GetDlgItemInt 0x465977(dialog, 10, address of local_0x4, 0) ; 0x426ef4-0x426f02
        u32[0x4bf758] amount = SkirineenResourceTradeAmountCut 0x4267b6(u32[0x4bf758] amount, u32[0x4bf750] buying, address of local_0x8)     # the edit control keeps the typed number ; 0x426f07-0x426f1c
        SkirineenResourceTradeAmountDialogTextSet 0x426c33(dialog, local_0x8) ; 0x426f21-0x426f25
    end
else if control == 1     # OK                                ; 0x426e03-0x426e04
    u32[0x4bf758] amount = GetDlgItemInt 0x465977(dialog, 10, address of local_0x4, 0)     # the typed number, not cut here ; 0x426e21-0x426e2f
    EndDialog 0x4659a7(dialog, u32[0x4bf758] amount)     # the dialog's result ; 0x426e34-0x426e40
else if control == 2     # Cancel; any other control below 10 does nothing ; 0x426e06-0x426e09
    EndDialog 0x4659a7(dialog, 0)                            ; 0x426e45-0x426e4d
end
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 8              ; 0x426f2a-0x426f2e
```
