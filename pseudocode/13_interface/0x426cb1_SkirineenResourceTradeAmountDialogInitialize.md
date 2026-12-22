# 0x426cb1 SkirineenResourceTradeAmountDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426cb1 |
| Name | SkirineenResourceTradeAmountDialogInitialize |
| Range | 0x426cb1-0x426de8 311 sha256:4d339a17fe4756d41381f13b54fcaa2709fd004e0914be0161bc4ccf5f3f8d86 |
| System | 13 |
| File | 13_interface/0x426cb1_SkirineenResourceTradeAmountDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 867 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of Trading Materials 13050); button:i32@[ebp+0xc] (id of the button pressed in Black Market Resources 13900: 53 to 62 Buy, 63 to 72 Sell) |
| Returns | none (eax is left as the last call left it; the caller 0x426f99 returns 0) |
| Reads | 0x4bf754:u32 resource being traded (read back); 0x4bf758:u32 amount to trade (read back); 0x4a10c4:ptr resource name strings by resource code; 0x4a146c:ptr text 'Purchasing %s'; 0x4a1470:ptr text 'How much %s are you willing to buy?'; 0x4a1474:ptr text 'Selling %s'; 0x4a1478:ptr text 'How much %s do you feel you can sell?' |
| Writes | 0x4bf750:u32 buying (1 a purchase, 0 a sale); 0x4bf754:u32 resource being traded (1 to 10); 0x4bf758:u32 amount to trade (0); the 64-byte local title (ebp-0x40); the 128-byte local question (ebp-0xc0) |
| Random | none |
| Calls | 0x461e8c; 0x4659a7; 0x465a5b; 0x465a55; 0x465aaf; 0x465a61; 0x465a1f; 0x4659f5; 0x426c33 SkirineenResourceTradeAmountDialogTextSet; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x426f99 SkirineenResourceTradeAmountDialogProcedure |
| Data | strings.json#tables.string_pointers; dialogs.json#dialogs.13050 |
| Tests |  |

## What it does

Sets up Trading Materials 13050 from the button pressed in Black Market Resources: Buy 53 to 62 or Sell 63 to 72 gives the direction and the resource, which the title and text 8 name; the amount in edit control 10 starts at 0, selected and focused, text 80 is filled and the dialog is centered. Any other id closes the dialog with 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc0; push ebx     # local_0x40 is the 64-byte title, local_0xc0 the 128-byte question ; 0x426cb1-0x426cba
i32 button = argument 2     # id of the Buy or Sell button pressed in Black Market Resources 13900 ; 0x426cbb
ptr dialog = argument 1                                      ; 0x426cbe
u32[0x4bf758] amount = 0     # amount to trade               ; 0x426cc1-0x426cc3
if button >= 53 (signed) and button <= 62 (signed)     # a Buy button ; 0x426cc9-0x426cd1
    u32[0x4bf750] buying = 1                                 ; 0x426cd3
    u32[0x4bf754] resource = button - 52     # resource 1 to 10 ; 0x426cdd-0x426ce0
    call 0x461e8c(address of local_0x40, u32[0x4a146c] "Purchasing %s", u32[0x4a10c4 + u32[0x4bf754] * 4] resource_name)     # C runtime sprintf; cdecl, the caller removes 12 bytes ; 0x426ce5-0x426d00
    call 0x461e8c(address of local_0xc0, u32[0x4a1470] "How much %s are you willing to buy?", u32[0x4a10c4 + u32[0x4bf754] * 4])     # C runtime sprintf ; 0x426d03-0x426d24
else if button >= 63 (signed) and button <= 72 (signed)     # a Sell button ; 0x426d26-0x426d2e
    u32[0x4bf750] buying = 0                                 ; 0x426d30-0x426d32
    u32[0x4bf754] resource = button - 62     # resource 1 to 10 ; 0x426d38-0x426d3b
    call 0x461e8c(address of local_0x40, u32[0x4a1474] "Selling %s", u32[0x4a10c4 + u32[0x4bf754] * 4] resource_name)     # C runtime sprintf ; 0x426d40-0x426d5b
    call 0x461e8c(address of local_0xc0, u32[0x4a1478] "How much %s do you feel you can sell?", u32[0x4a10c4 + u32[0x4bf754] * 4])     # C runtime sprintf ; 0x426d5e-0x426d7f
else
    EndDialog 0x4659a7(dialog, 0)     # no such button: the dialog closes with amount 0 ; 0x426d81-0x426d84
    return     # jumps to the frame exit                     ; 0x426d89
end
SetDlgItemInt 0x465a5b(dialog, 10, u32[0x4bf758] amount, 0)     # edit control 10, the amount: 0; last argument 0 = unsigned ; 0x426d8b-0x426d96
SetDlgItemTextA 0x465a55(dialog, 8, address of local_0xc0)     # text control 8, the question ; 0x426d9b-0x426da5
SetWindowTextA 0x465aaf(dialog, address of local_0x40)     # the dialog's title ; 0x426daa-0x426daf
ptr amount_edit = GetDlgItem 0x465a61(dialog, 10)            ; 0x426db4-0x426db7
SetFocus 0x465a1f(amount_edit)                               ; 0x426dbc-0x426dbd
SendDlgItemMessageA 0x4659f5(dialog, 10, 0xb1, 0, -1)     # EM_SETSEL from 0 to -1: selects the whole text ; 0x426dc2-0x426dce
SkirineenResourceTradeAmountDialogTextSet 0x426c33(dialog, 0)     # unit price, stock and a total of 0 ; 0x426dd3-0x426dd6
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x426ddb-0x426ddc
frame pop ebx; mov esp, ebp; pop ebp; ret 8                  ; 0x426de1-0x426de5
```
