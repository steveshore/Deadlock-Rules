# 0x42697a SkirineenResourceTradeDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42697a |
| Name | SkirineenResourceTradeDialogCommand |
| Range | 0x42697a-0x426b88 526 sha256:def13948040ad5dbe7840b002951c3249744357fce3e44eb9bcb1909769502e1 |
| System | 10 |
| File | 10_missions_events/0x42697a_SkirineenResourceTradeDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 864 |
| Rules | Formulas 14 .79735 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Black Market Resources dialog 13900); command_word:u32@[ebp+0xc] (the WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits) |
| Returns | none (eax is left as the last call left it; the caller 0x426b88 returns 0) |
| Reads | 0x4bf724:i32 working table of the trade dialog, 11 entries (entry 0 credits, entries 1 to 10 the territory's stock of resources 1 to 10, as changed in the dialog); 0x478014:i32 current territory number; 0x4f2458:i32 territory records + 0x3a stock of each resource (territory n, resource r at 0x4f241e + 0x6ce x n + 0x3a + 4 x r); 0x4781e8:i32 Skirineen purchase price by resource (11 entries); 0x47fa78:ptr local player record; 0x4dd8bc:u32 program handle; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1464:ptr text "You do not have enough money to buy these resources."; 0x4a1468:ptr text "The resources you are trying to sell must be in another territory. ..."; 0x481bec: picture record passed as the fifth argument of the message box 0x45a5fc (not read here); 0x481bbc: picture record passed as the fifth argument of the message box 0x45a5fc (not read here) |
| Writes | 0x4bf724:i32 working table of the trade dialog: entry 0 credits (less the cost of a purchase, plus the proceeds of a sale) and the traded resource's entry (plus the amount bought, less the amount sold) |
| Random | none |
| Calls | 0x4659a7; 0x446234 SendSkirineenResourceTrade; 0x44c27b ToolbarReadoutsRefresh; 0x43b9d9 HelpDialogOpenAtEntry; 0x465ab5; 0x4267b6 SkirineenResourceTradeAmountCut; 0x4266b9 SkirineenResourceTradeDialogRowTextSet; 0x426687 SkirineenDialogTreasuryTextSet; 0x45a5fc MessageBoxShow |
| Called by | 0x426b88 SkirineenResourceTradeDialogProcedure |
| Data | formula_tables.json#tables.skirineen_purchase_price |
| Tests |  |

## What it does

Handles the commands of the Black Market Resources dialog 13900 (spec .79735, UI .76292): OK sends command 41 (0x446234) for every resource whose working stock is below the territory's stock (the sales, resources 1 to 10), then for every one above it (the purchases), refreshes the local player's readouts and closes; Cancel closes; Advice opens help topic 9; Buy (controls 53 to 62) is refused when one unit at the purchase price costs more than the working credits, and Sell (63 to 72) when the working stock is exactly 0; otherwise either opens the amount dialog 13050, cuts the amount (0x4267b6) and moves the working credits and stock, then rewrites the row and the treasury text.

## How it is used

Called by the dialog procedure 0x426b88 for WM_COMMAND (0x111) with the dialog window and wParam.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # push ecx makes room for local_0x4 (cost) ; 0x42697a-0x426980
u32 command_word = argument 2     # the WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits ; 0x426981
ptr dialog = argument 1     # the dialog's window               ; 0x426984
i32 control = zx16(trunc16(command_word))     # the control id; the notification code is not looked at ; 0x426987
# switch over the control id: 1 OK, 2 Cancel, 9 Advice, 53 to 62 Buy, 63 to 72 Sell; any other id does nothing
if control <= 9 (signed)     # jg goes to the Buy and Sell tests ; 0x42698a-0x42698d
    if control == 9, go to advice     # je on the flags of the cmp with 9 ; 0x42698f
    if control - 1 == 0, go to ok     # dec; je              ; 0x426995-0x426996
    if control - 2 == 0, go to cancel     # dec; je          ; 0x426998-0x426999
    go to done                                                  ; 0x42699b
end
i32 row = control - 0x35 - 0xa     # add eax, -0x35; sub eax, 0xa ; 0x4269a0-0x4269a3
if control - 0x35 < 0xa (unsigned: the sub borrows; controls 53 to 62), go to buy     # jb ; 0x4269a6
row = row - 0xa; if control - 0x3f < 0xa (unsigned: the sub borrows; controls 63 to 72), go to sell     # jb ; 0x4269ac-0x4269af
go to done                                                      ; 0x4269b5
cancel: EndDialog 0x4659a7(dialog, command_word)     # Cancel: the working table is dropped ; 0x4269ba-0x4269bc
go to done                                                      ; 0x4269c1
ok: i32 resource = 1     # OK: first every sale, then every purchase ; 0x4269c6
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x426a17-0x426a1a
    ptr stocks = 0x4f2458 + i32[0x478014] * 0x6ce     # the current territory's record + 0x3a, its stock table (x 0x367, signed, lower 32 bits kept, then x 2) ; 0x4269cb-0x4269dc
    if i32[0x4bf724 + resource * 4] < i32[stocks + resource * 4] (signed)     # the working stock is below the territory's stock: a sale; jge skips ; 0x4269e3-0x4269e6
        SendSkirineenResourceTrade 0x446234(u32[0x47fa78], resource, i32[0x4bf724 + resource * 4] - i32[stocks + resource * 4], i32[0x478014])     # local player record; the difference, negative; the current territory number (the stock table address is formed again) ; 0x4269e8-0x426a11
    end
    resource = resource + 1                                     ; 0x426a16
end
resource = 1                                                    ; 0x426a1c
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x426a6d-0x426a70
    ptr stocks = 0x4f2458 + i32[0x478014] * 0x6ce     # as above ; 0x426a21-0x426a32
    if i32[0x4bf724 + resource * 4] > i32[stocks + resource * 4] (signed)     # the working stock is above the territory's stock: a purchase; jle skips ; 0x426a39-0x426a3c
        SendSkirineenResourceTrade 0x446234(u32[0x47fa78], resource, i32[0x4bf724 + resource * 4] - i32[stocks + resource * 4], i32[0x478014])     # the difference, positive ; 0x426a3e-0x426a67
    end
    resource = resource + 1                                     ; 0x426a6c
end
ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78])     # refresh the local player's readouts ; 0x426a72-0x426a78
EndDialog 0x4659a7(dialog, command_word)                         ; 0x426a7d-0x426a7f
go to done                                                      ; 0x426a84
advice: HelpDialogOpenAtEntry 0x43b9d9(dialog, 9, 0)     # help topic 9, entry 0 (Black Market: Buying/Selling Resources) ; 0x426a89-0x426a8e
go to done                                                      ; 0x426a93
buy: i32 resource = command_word - 0x35 + 1     # 1 to 10; taken from the whole command 16-bit value, not its low 16 bits ; 0x426a98-0x426a9d
if i32[0x4781e8 + resource * 4] <= i32[0x4bf724] (signed)     # one unit at the purchase price fits the working credits (entry 0); jg goes to the refusal ; 0x426a9e-0x426aab
    i32 asked = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x32fa, dialog, 0x426f99, zx16(trunc16(command_word)))     # Trading Materials 13050, procedure 0x426f99, the control id as its parameter; returns the amount asked ; 0x426aad-0x426ac2
    i32 bought = SkirineenResourceTradeAmountCut 0x4267b6(asked, 1, address of local_0x4)     # a purchase; local_0x4 receives the cost in credits ; 0x426ac7-0x426ace
    i32[0x4bf724] = i32[0x4bf724] - local_0x4     # working credits less the cost ; 0x426ad3-0x426ad6
    i32[0x4bf724 + resource * 4] = i32[0x4bf724 + resource * 4] + bought     # working stock ; 0x426adc
    SkirineenResourceTradeDialogRowTextSet 0x4266b9(dialog, resource)     # rewrite the resource's row text ; 0x426ae3-0x426ae5
    SkirineenDialogTreasuryTextSet 0x426687(dialog)     # rewrite the treasury text ; 0x426aea-0x426aeb
    go to done                                                  ; 0x426af0
else
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1464], 4, 0, 0x481bec)     # message box "Oolan's Advice": "You do not have enough money to buy these resources." ; 0x426af5-0x426b0a
    go to done                                                  ; 0x426b0f
end
sell: i32 resource = command_word - 0x3f + 1     # 1 to 10; taken from the whole command 16-bit value ; 0x426b11-0x426b16
if i32[0x4bf724 + resource * 4] != 0     # the working stock is not exactly 0; je goes to the refusal ; 0x426b17-0x426b1f
    i32 asked = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x32fa, dialog, 0x426f99, zx16(trunc16(command_word)))     # Trading Materials 13050 ; 0x426b21-0x426b36
    i32 sold = SkirineenResourceTradeAmountCut 0x4267b6(asked, 0, address of local_0x4)     # a sale; local_0x4 receives the credits it brings ; 0x426b3b-0x426b42
    i32[0x4bf724] = i32[0x4bf724] + local_0x4     # working credits plus the proceeds ; 0x426b47-0x426b4a
    i32[0x4bf724 + resource * 4] = i32[0x4bf724 + resource * 4] - sold     # working stock ; 0x426b50
    SkirineenResourceTradeDialogRowTextSet 0x4266b9(dialog, resource)     # rewrite the resource's row text ; 0x426b57-0x426b59
    SkirineenDialogTreasuryTextSet 0x426687(dialog)     # rewrite the treasury text ; 0x426b5e-0x426b5f
    go to done                                                  ; 0x426b64
else
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1468], 4, 0, 0x481bbc)     # message box "Oolan's Advice": "The resources you are trying to sell must be in another territory. ..." ; 0x426b66-0x426b7b
end
done: frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     # returns nothing; the caller 0x426b88 returns 0 ; 0x426b80-0x426b85
```
