# 0x44fc4d TransferMaterialsDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44fc4d |
| Name | TransferMaterialsDialogCommand |
| Range | 0x44fc4d-0x44fd5f 274 sha256:9703da82a5e7567e275bea797019902abe41b784c4ff269c60a0494f4a5c59a6 |
| System | 13 |
| File | 13_interface/0x44fc4d_TransferMaterialsDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 1773 |
| Rules | R7 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Transfer Materials window, 14100); command:u16@[ebp+0xc] (the WM_COMMAND wParam from the procedure 0x44ff1b; its lower 16 bits, the control id, is read) |
| Returns | none |
| Reads | 0x57e49c:ptr source territory record (+0x3a + 4 x resource: i32 stock of the resource); 0x57e4a4:i32 resource number; 0x57e498:i32 price per unit offered (read back after it is set); 0x4a1054:ptr text "Oolan's Advice" (title); 0x4a1814:ptr text that no material may be bought or sold for more than 200 credits; 0x4a1818:ptr text of the dialog's advice; 0x481aec:picture record passed to MessageBoxShow for the price question; 0x481b6c:picture record passed to MessageBoxShow for the advice |
| Writes | 0x57e498:i32 price per unit offered (the price edit 11 read unsigned; 0 when the price question is answered No; 200 for any other answer) |
| Random | none |
| Calls | 0x465977; 0x45a5fc MessageBoxShow; 0x4659a7; 0x44fbec TransferMaterialsDialogTotalCostUpdate |
| Called by | 0x44ff1b TransferMaterialsDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Handles the Transfer Materials dialog's commands: OK reads the amount edit 10 and cuts it to the source territory's stock, reads the price edit 11 into 0x57e498 and, for a price above 200, asks Yes or No (No sets the price 0 and closes with 0, any other answer sets it 200), then closes the dialog returning the amount; Cancel closes with 0; Advice shows an Oolan's Advice box; a command from the amount or price edit (controls 10, 11, any notification) updates the total through TransferMaterialsDialogTotalCostUpdate 0x44fbec.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx          ; 0x44fc4d-0x44fc53
ptr dialog = argument 1                                        ; 0x44fc54
i32 amount = 0                                                 ; 0x44fc57-0x44fc59
u16 control = trunc16(argument 2)     # lower 16 bits of the WM_COMMAND wParam: the control id; the notification code is not looked at ; 0x44fc5c
if control == 1     # OK ; 0x44fc60-0x44fc63
    # local_0x8 (translated) receives GetDlgItemInt's success flag and is never read
    amount = GetDlgItemInt 0x465977(dialog, 10, address of local_0x8, 0)     # amount edit, read unsigned ; 0x44fc88-0x44fc96
    if i32[u32[0x57e49c] + 0x3a + u32[0x57e4a4] * 4] <= amount (signed), amount = i32[u32[0x57e49c] + 0x3a + u32[0x57e4a4] * 4]     # cut to the source territory's stock of the resource; signed compare of the unsigned amount; the value is picked through a pointer to the stock or to the local ; 0x44fc99-0x44fcc5
    u32[0x57e498] = GetDlgItemInt 0x465977(dialog, 11, address of local_0x8, 0)     # price edit, read unsigned (0 when the edit was removed or holds no number) ; 0x44fcc8-0x44fcd6
    if i32[0x57e498] > 200 (signed)                            ; 0x44fcdb-0x44fce5
        i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1814], 0x18, 0, 0x481aec)     # title "Oolan's Advice"; text: no material may be bought or sold for more than 200 credits; buttons Yes and No; no help; picture record 0x481aec ; 0x44fce7-0x44fcfc
        if answer == 2     # No: the sale is canceled ; 0x44fd01-0x44fd04
            u32[0x57e498] = 0                                  ; 0x44fd06-0x44fd08
            EndDialog 0x4659a7(dialog, 0)                      ; 0x44fd0d-0x44fd10
            go to done                                         ; 0x44fd15
        end
        u32[0x57e498] = 200     # any other answer: the price becomes 200 ; 0x44fd17
    end
    EndDialog 0x4659a7(dialog, amount)     # the dialog returns the amount ; 0x44fd21-0x44fd25
    go to done                                                 ; 0x44fd2a
end
if control == 2     # Cancel ; 0x44fc65-0x44fc68
    EndDialog 0x4659a7(dialog, 0)                              ; 0x44fd2c-0x44fd2f
    go to done                                                 ; 0x44fd34
end
if control == 9     # Advice ; 0x44fc6e-0x44fc72
    MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1818], 4, 0, 0x481b6c)     # title "Oolan's Advice"; the dialog's advice text; one button; no help; picture record 0x481b6c ; 0x44fd36-0x44fd4b
    go to done                                                 ; 0x44fd50
end
if trunc16(control - 10) < 2 (unsigned)     # the amount edit 10 or the price edit 11 (dec eax, then sub ax, 2) ; 0x44fc78-0x44fc7d
    TransferMaterialsDialogTotalCostUpdate 0x44fbec(dialog)    ; 0x44fd52-0x44fd53
else
    go to done     # any other control does nothing         ; 0x44fc83
end
done: frame pop ebx; pop ecx; pop ecx; pop ebp; ret 8     # returns nothing ; 0x44fd58-0x44fd5c
```
