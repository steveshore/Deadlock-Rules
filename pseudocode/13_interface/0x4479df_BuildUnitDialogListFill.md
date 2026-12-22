# 0x4479df BuildUnitDialogListFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4479df |
| Name | BuildUnitDialogListFill |
| Range | 0x4479df-0x447ae4 261 sha256:3955f53ad722b99eae3ea1ace5aad6f03ce1f1989f01b4c4c1d3053ce1c1d07f |
| System | 13 |
| File | 13_interface/0x4479df_BuildUnitDialogListFill.md |
| Status | written |
| Build order | 11 |
| Tracker | 1583 |
| Rules |  + B8 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Build Unit dialog window 12700 in its unit-queue use); building:ptr@[ebp+0xc] (the building record whose unit queue is being filled: 0x57eb40 of the Building Production screen, passed on by 0x447ae4, or 0x57499c again when Show All Units is toggled) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57499c:ptr build_unit_building (read back after it is written); building+0x4:i8 building type; building+0x8:i16 territory number; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x574978:i32 build_unit_building_type (read back on each pass); 0x4979c1:i8 building table bytes 29 to 36, the 8 unit types the building type can make (0x4979a4 + 0x1d + 40 x building type + slot); 0x47fa78:ptr local player record (passed to 0x429547 and 0x4437dc); 0x574998:ptr build_unit_territory (passed to 0x4437dc, which does not read it); 0x480890:u32 build_unit_show_all, the Show All Units flag (0 when the program starts, changed only by 0x447aff); 0x48089e:text "A", the text given to each row (the rows are drawn by the owner, 0x447c37) |
| Writes | 0x57499c:ptr build_unit_building, the building record of the Build Unit dialog (read again by the Show All Units refill in 0x447aff); 0x574998:ptr build_unit_territory, the territory record of the building whose queue is being filled (read by 0x4477f8 and 0x447c7c); 0x574978:i32 build_unit_building_type, the building's type; local price:13 x i32 (filled by 0x429547 for each listed slot) |
| Random | none |
| Calls | 0x465a61; 0x465a73; 0x429547 PriceOfUnitType; 0x4437dc BuildingOrUnitPaymentCheck; 0x4659e3; 0x4477f8 BuildUnitDialogDetailsShow |
| Called by | 0x447ae4 BuildUnitDialogInitialize; 0x447aff BuildUnitDialogCommand |
| Data | buildings.csv; strings.json#tables.one_character_texts; dialogs.json#dialogs |
| Tests |  |

## What it does

Fills the unit type list (control 6) of Build Unit 12700 for a building: keeps the building, its territory and its type in globals, then goes through the building type's 8 unit slots (building table bytes 29 to 36, in that order, skipping empty slots) and lists each unit type whose technology the local colony knows (0x4437dc without bit 0x1000; short credits do not hide it), or every one when Show All Units (0x480890) is ticked, each row keeping its unit type as item data. Then it sets the check box 16 to the flag, selects row 0 and fills the details side for row 0's type (-1 when the list is empty, 0x4477f8).

## How it is used

Runs when the dialog opens (0x447ae4, WM_INITDIALOG, with the building of the Building Production screen 0x57eb40) and again each time Show All Units is toggled (0x447aff, with the kept building 0x57499c).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi     # locals: price (13 32-bit numbers: + 0 labor, + 4 credits, + 4 + 4k resource k, + 0x30 technology needed) at ebp - 0x34 ; 0x4479df-0x4479e7
ptr dialog = argument 1     # the Build Unit dialog window 12700 ; 0x4479ea
ptr list = GetDlgItem 0x465a61(dialog, 6)     # the unit type list, control 6 ; 0x4479e8-0x4479ed, 0x4479f2
ptr building = argument 2     # the building record whose unit queue is being filled (0x57eb40 of the Building Production screen) ; 0x4479f4
u32[0x57499c] build_unit_building = building ; 0x4479f7
u32[0x574998] build_unit_territory = 0x4f241e + sx16(i16[u32[0x57499c] + 0x8]) * 0x6ce     # territory record of the building's territory (building + 0x8 territory number; imul, lower 32 bits kept) ; 0x4479fc-0x447a11
u32[0x574978] build_unit_building_type = sx8(i8[u32[0x57499c] + 0x4])     # building + 0x4 building type ; 0x447a16-0x447a1f
SendMessageA 0x465a73(list, 0x184, 0, 0)     # LB_RESETCONTENT: empty the list ; 0x447a24-0x447a2e
i32 slot = 0     # building table bytes 29 to 36: the 8 unit types the building type can make ; 0x447a33
while slot < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x447a9f-0x447aa2
    i32 unit_type = sx8(i8[0x4979c1 + u32[0x574978] * 40 + slot])     # building table (0x4979a4, 40-byte records) byte 29 + slot ; 0x447a35-0x447a44
    if unit_type != 0     # an empty slot is skipped; the later slots are still read ; 0x447a48-0x447a4a
        PriceOfUnitType 0x429547(u32[0x47fa78], unit_type, address of price)     # local player record (not read by the callee) ; 0x447a4c-0x447a57
        u32 shortfall = BuildingOrUnitPaymentCheck 0x4437dc(u32[0x47fa78], u32[0x574998] build_unit_territory, address of price)     # 0 when payable; bit 0x1000 technology not known, the value 1 (bit 0) credits short; the territory is not read ; 0x447a5c-0x447a6c
        if u32[0x480890] build_unit_show_all != 0 or (shortfall & 0xf000) == 0     # Show All Units ticked, or the local colony knows the technology (short credits do not hide a type) ; 0x447a71-0x447a7d
            i32 row = SendMessageA 0x465a73(list, 0x180, 0, 0x48089e)     # LB_ADDSTRING: one row; 0x48089e is the one-letter text "A" (the rows are drawn by the owner, 0x447c37) ; 0x447a7f-0x447a8c
            SendMessageA 0x465a73(list, 0x19a, row, unit_type)     # LB_SETITEMDATA: the row keeps its unit type ; 0x447a91-0x447a99
        end
    end
    slot = slot + 1 ; 0x447a9e
end
CheckDlgButton 0x4659e3(dialog, 0x10, u32[0x480890] build_unit_show_all)     # tick Show All Units, control 16, as the flag stands ; 0x447aa4-0x447aaf
SendMessageA 0x465a73(list, 0x186, 0, 0)     # LB_SETCURSEL: select row 0 (none when the list is empty) ; 0x447ab4-0x447abe
i32 first_unit_type = SendMessageA 0x465a73(list, 0x199, 0, 0)     # LB_GETITEMDATA of row 0: its unit type, or -1 (LB_ERR) when the list is empty ; 0x447ac3-0x447acd
BuildUnitDialogDetailsShow 0x4477f8(dialog, first_unit_type)     # fill the details side for row 0 ; 0x447ad2-0x447ad6
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x447adb-0x447ae1
```
