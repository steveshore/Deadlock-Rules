# 0x4266b9 SkirineenResourceTradeDialogRowTextSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4266b9 |
| Name | SkirineenResourceTradeDialogRowTextSet |
| Range | 0x4266b9-0x42670a 81 sha256:129125a269e0f9994c2639ce508ab7031d225f833aa8d3b8e28a28074d3f3403 |
| System | 13 |
| File | 13_interface/0x4266b9_SkirineenResourceTradeDialogRowTextSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 861 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of Black Market Resources 13900); resource:i32@[ebp+0xc] (resource code 1 to 10) |
| Returns | none (eax is left as SetDlgItemTextA's result) |
| Reads | 0x4a1480:ptr text 'Sell For : %d / Buy For : %d / Stock : %d' (three lines); 0x4781bc:i32 Skirineen sale price by resource (11 entries); 0x4781e8:i32 Skirineen purchase price by resource (11 entries); 0x4bf724:i32 working table of the trade dialog, 11 entries (entry 0 the credits, entries 1 to 10 the territory's stock of resources 1 to 10, as changed in the dialog) |
| Writes | the 256-byte local text (ebp-0x100) |
| Random | none |
| Calls | 0x461e8c; 0x465a55 |
| Called by | 0x42670a SkirineenResourceTradeDialogInitialize; 0x42697a SkirineenResourceTradeDialogCommand |
| Data | formula_tables.json#tables.skirineen_sale_price; formula_tables.json#tables.skirineen_purchase_price; strings.json#tables.string_pointers; dialogs.json#dialogs.13900 |
| Tests |  |

## What it does

Writes one resource's row of Black Market Resources 13900: text control 79 + resource (80 to 89) gets 'Sell For : n', 'Buy For : n' and 'Stock : n' on three lines, from the Skirineen sale price, purchase price and the stock in the dialog's working table.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx     # local_0x100 is the 256-byte text ; 0x4266b9-0x4266c2
i32 resource = argument 2     # resource code 1 to 10        ; 0x4266c3
call 0x461e8c(address of local_0x100, u32[0x4a1480] "Sell For : %d\nBuy For : %d\nStock : %d", i32[0x4781bc + resource * 4] sale_price, i32[0x4781e8 + resource * 4] purchase_price, i32[0x4bf724 + resource * 4] working_stock)     # C runtime sprintf; cdecl, the caller removes 20 bytes ; 0x4266c6-0x4266ed
SetDlgItemTextA 0x465a55(argument 1, resource + 79, address of local_0x100)     # text controls 80 to 89 for resources 1 to 10 (79 = 0x4f) ; 0x4266f0-0x4266fe
frame pop ebx; mov esp, ebp; pop ebp; ret 8                  ; 0x426703-0x426707
```
