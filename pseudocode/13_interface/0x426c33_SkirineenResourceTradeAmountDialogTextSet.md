# 0x426c33 SkirineenResourceTradeAmountDialogTextSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426c33 |
| Name | SkirineenResourceTradeAmountDialogTextSet |
| Range | 0x426c33-0x426cb1 126 sha256:135237a49f9500d6ee3062cf204f7909d15246d47a2cba7b80fcf02f749b07bc |
| System | 13 |
| File | 13_interface/0x426c33_SkirineenResourceTradeAmountDialogTextSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 866 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of Trading Materials 13050); total:i32@[ebp+0xc] (credits the trade costs or brings) |
| Returns | none (eax is left as SetDlgItemTextA's result) |
| Reads | 0x4bf750:u32 buying (1 a purchase, 0 a sale); 0x4bf754:u32 resource being traded (1 to 10); 0x4781bc:i32 Skirineen sale price by resource (11 entries); 0x4781e8:i32 Skirineen purchase price by resource (11 entries); 0x4bf724:i32 working table of the trade dialog, 11 entries (entry 0 the credits, entries 1 to 10 the territory's stock of resources 1 to 10, as changed in the dialog); 0x4a1484:ptr text '%d cr. / %d / empty line / %d' |
| Writes | the 128-byte local text (ebp-0x80) |
| Random | none |
| Calls | 0x461e8c; 0x465a55 |
| Called by | 0x426cb1 SkirineenResourceTradeAmountDialogInitialize; 0x426de8 SkirineenResourceTradeAmountDialogCommand |
| Data | formula_tables.json#tables.skirineen_sale_price; formula_tables.json#tables.skirineen_purchase_price; strings.json#tables.string_pointers; dialogs.json#dialogs.13050 |
| Tests |  |

## What it does

Sets text control 80 of Trading Materials 13050 to the unit price of the traded resource (the purchase price when buying, the sale price when selling), its stock in the working table and the given total.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80     # local_0x80 is the 128-byte text ; 0x426c33-0x426c36
i32 total = argument 2     # credits the trade costs or brings ; 0x426c39
# u32 resource below is u32[0x4bf754], the resource being traded (1 to 10), read again at each use
if u32[0x4bf750] buying != 0                                 ; 0x426c3c-0x426c43
    call 0x461e8c(address of local_0x80, u32[0x4a1484] "%d cr.\n%d\n\n%d", i32[0x4781e8 + resource * 4] purchase_price, i32[0x4bf724 + resource * 4] working_stock, total)     # C runtime sprintf; cdecl, the caller removes 20 bytes ; 0x426c45-0x426c70
else
    call 0x461e8c(address of local_0x80, u32[0x4a1484] "%d cr.\n%d\n\n%d", i32[0x4781bc + resource * 4] sale_price, i32[0x4bf724 + resource * 4] working_stock, total)     # the same with the sale price ; 0x426c72-0x426c9a
end
SetDlgItemTextA 0x465a55(argument 1, 80, address of local_0x80)     # text control 80 (0x50) ; 0x426c9d-0x426ca6
frame mov esp, ebp; pop ebp; ret 8                           ; 0x426cab-0x426cae
```
