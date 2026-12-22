# 0x427bbb SkirineenMercenaryDialogListFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427bbb |
| Name | SkirineenMercenaryDialogListFill |
| Range | 0x427bbb-0x427c82 199 sha256:8e8db391274b24c564c4c8bd2b531e86e73d6752c4d3814910001333ddc4a0b0 |
| System | 13 |
| File | 13_interface/0x427bbb_SkirineenMercenaryDialogListFill.md |
| Status | written |
| Build order | 0 |
| Tracker | 892 |
| Rules |  |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Skirineen mercenary dialog, template 12700) |
| Returns | none (eax is left as SendDlgItemMessageA's result) |
| Reads | 0x4bf890:u32 open mercenary offer list (8-byte entries): + 0 offer number, + 4 (i32 price); 0x4bf910:i32 open mercenary offer count; 0x47826c:u32 mercenary table + 4 unit type (36-byte records from 0x478268); 0x498540:ptr unit table, 24-byte records by unit type: + 0 name; 0x4a1404:ptr text '%s / %d cr.' (two lines) |
| Writes | the 80-byte local row text (ebp-0x54) |
| Random | none |
| Calls | 0x465a61; 0x465a73; 0x461e8c; 0x4659f5 |
| Called by | 0x427c82 SkirineenMercenaryDialogInitialize |
| Data | units.csv; strings.json#tables.name_tables.mercenary_offer_names; strings.json#tables.string_pointers; dialogs.json#dialogs.12700 |
| Tests |  |

## What it does

Fills list 6 of the Skirineen mercenary dialog 12700 with one row per open mercenary offer, in the order of the offer list: the unit type's name and, on a second line, the price, with the unit type as the row's item data. It then selects row 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54; push ebx; push esi; push edi     # local_0x54 is the 80-byte row text ; 0x427bbb-0x427bc3
ptr list_window = GetDlgItem 0x465a61(argument 1, 6)     # list control 6; local_0x4 ; 0x427bc4-0x427bce
SendMessageA 0x465a73(list_window, 0x184, 0, 0)     # LB_RESETCONTENT: empties the list ; 0x427bd1-0x427bdd
i32 row = 0                                                  ; 0x427be2
ptr offer_entry = 0x4bf890 + row * 8     # open mercenary offer list: + 0 offer number, + 4 price ; 0x427be4-0x427be9
while row < i32[0x4bf910] offer_count (signed)     # tested before each pass; the jump at 0x427bef enters the loop at this test ; 0x427bef, 0x427c5e-0x427c64
    call 0x461e8c(address of local_0x54, u32[0x4a1404] "%s\n%d cr.", u32[0x498540 + u32[0x47826c + u32[offer_entry] * 36] * 24] unit_type_name, i32[offer_entry + 4] price)     # C runtime sprintf; 0x47826c: mercenary table + 4 unit type; cdecl, the caller removes 16 bytes ; 0x427bf1-0x427c19
    i32 list_row = SendDlgItemMessageA 0x4659f5(argument 1, 6, 0x180, 0, address of local_0x54)     # LB_ADDSTRING: adds the row at the end (the list is not sorted) and returns its number ; 0x427c1c-0x427c31
    SendMessageA 0x465a73(list_window, 0x19a, list_row, u32[0x47826c + u32[offer_entry] * 36] unit_type)     # LB_SETITEMDATA: the unit type, for the row's icon ; 0x427c33-0x427c48
    if list_row != 0 and row > i32[0x4bf910] offer_count (signed)     # never true: inside the loop row is below the count ; 0x427c4d-0x427c57
        row = row + 1                                        ; 0x427c59
    end
    row = row + 1                                            ; 0x427c5a
    offer_entry = offer_entry + 8                            ; 0x427c5b
end
SendDlgItemMessageA 0x4659f5(argument 1, 6, 0x186, 0, 0)     # LB_SETCURSEL: selects row 0 ; 0x427c66-0x427c74
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x427c79-0x427c7f
```
