# 0x4477f8 BuildUnitDialogDetailsShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4477f8 |
| Name | BuildUnitDialogDetailsShow |
| Range | 0x4477f8-0x4479df 487 sha256:5030bff46ae2ff95a1af5128ec1c56a5dfcdbca4542dbbc2ac32a7727726e824 |
| System | 13 |
| File | 13_interface/0x4477f8_BuildUnitDialogDetailsShow.md |
| Status | written |
| Build order | 10 |
| Tracker | 1582 |
| Rules |  + B8 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Build Unit dialog window, 12700 in its unit-queue use); unit_type:i32@[ebp+0xc] (the selected list row's item data: unit type 1 to 24, or -1 with no row, shown as type 0 No Unit) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x498540:ptr unit table + 0 name text (24-byte rows, by unit type); 0x49854f:i8 unit table byte 15 technology needed (24-byte rows, by unit type); 0x47fa78:ptr local player record (passed to 0x429547, which does not read it); 0x574998:ptr build_unit_territory, the territory record of the building whose queue is being filled (set by the list fill 0x4479df); 0x4a18fc:ptr text '%s cr.'; 0x4a1900:ptr text '%d Labor'; 0x4dd920:u8 local player number; 0x4a111c:ptr resource amount names ('tons of food' and so on, 4 bytes per resource, read for 1 to 10); 0x574980:i32 build_unit_technology_needed (read back after it is written); 0x498bf8:ptr technology table + 0x14 name text (40-byte rows, by technology); 0x480898:text '%d %s' |
| Writes | 0x574984-0x574998:i32 need_row_resources, 5 slots, the resource shown on need line 24 + slot (all 5 cleared first; 0 for a line that shows no material); 0x480894:i32 build_unit_shown_type, the unit type shown; 0x57497c:i32 build_unit_technology_row, the need line (0 to 3, control 24 + row) showing the technology, or -1 for none; 0x574980:i32 build_unit_technology_needed, the unit type's technology (0 none); local unit_record+0x6:i8 type; local unit_record+0x8:i8 owner |
| Random | none |
| Calls | 0x45f34c; 0x465a55; 0x429547 PriceOfUnitType; 0x444316 MissingMaterialsShippingFeeEstimate; 0x441405 NumberToTextWithThousandsCommas; 0x461e8c; 0x455e35 UnitDetailsTextFill |
| Called by | 0x4479df BuildUnitDialogListFill; 0x447aff BuildUnitDialogCommand |
| Data | units.csv; technologies.csv; strings.json#tables.string_pointers; strings.json#tables.code_literals; dialogs.json#dialogs |
| Tests |  |

## What it does

Fills the details side of Build Unit for a unit type (-1 shows type 0): the price line 22 as the unit's credits plus the shipping estimate of the materials the building's territory lacks (0x444316, never below 0) with thousands commas, 'n cr.'; the stats text 15 through 0x455e35 for a blank map unit record of that type owned by the local player; 'n Labor' on line 23; then each needed material 1 to 10 as 'n tons of ...' on lines 24 up, then the needed technology's name, and blanks to line 27. It keeps the shown type, which material each line shows, the technology line and the technology needed in globals for the coloring step 0x447c7c (BuildUnitDialogNeedsColorSet), and also sets the name into control 14, which the template lacks.

## How it is used

The list fill 0x4479df calls it after selecting row 0, with row 0's item data (-1 when the list is empty); the command routine 0x447aff calls it on any notification of the list (control 6) other than a double-click, with the selected row's item data, or -1 with no row selected.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1d8; push ebx; push esi; push edi     # locals: shipping_fee at ebp - 4, zero at ebp - 8, line_text (260 bytes) at ebp - 0x108, number_text (64 bytes) at ebp - 0x148, price (13 32-bit numbers: + 0 labor, + 4 credits, + 4 + 4k resource k, + 0x30 technology needed) at ebp - 0x17c, unit_record (a 0x5c-byte map unit record) at ebp - 0x1d8 ; 0x4477f8-0x447803
ptr dialog = argument 1     # the Build Unit dialog window ; 0x447804
if argument 2 == -1     # the selected list row's item data: unit type 1 to 24, or -1 with no row selected ; 0x447807-0x44780b
    argument 2 = 0     # No Unit ; 0x44780d-0x44780f
end
call 0x45f34c(0x574984, 0, 0x14)     # C runtime memset: clears the 5 slots of need_row_resources; cdecl, caller removes 12 bytes ; 0x447812-0x447820
i32 unit_type = argument 2 ; 0x447823, 0x44782b
u32[0x480894] build_unit_shown_type = unit_type ; 0x447826
SetDlgItemTextA 0x465a55(dialog, 14, u32[0x498540 + unit_type * 24])     # unit table + 0 name text; the template has no control 14, so nothing shows it (UI .220149) ; 0x44782e-0x44783b
PriceOfUnitType 0x429547(u32[0x47fa78], unit_type, address of price)     # local player record (not read by the callee) ; 0x447840-0x447850
i32 shipping_fee = MissingMaterialsShippingFeeEstimate 0x444316(u32[0x574998] build_unit_territory, address of price + 4)     # the fee to ship the materials 1 to 10 the building's territory lacks, -1 if one cannot be shipped in full ; 0x447855-0x447867
i32 zero = 0 ; 0x44786a-0x44786c
if zero <= shipping_fee (signed) ; 0x44786f-0x447875
    ptr larger = address of shipping_fee ; 0x44787c
else
    larger = address of zero     # a fee of -1 counts as 0 ; 0x447877-0x44787a
end
i32 shown_credits = i32[larger] + i32[price + 4]     # max(0, fee) + the unit's credits ; 0x44787f, 0x447888
ptr number = NumberToTextWithThousandsCommas 0x441405(shown_credits, address of number_text) ; 0x447881-0x447887, 0x44788e-0x44788f
call 0x461e8c(address of line_text, u32[0x4a18fc] "%s cr.", number)     # C runtime sprintf; cdecl, caller removes 12 bytes ; 0x447894-0x4478a7
SetDlgItemTextA 0x465a55(dialog, 22, address of line_text)     # need line 22: the price with shipping ; 0x4478aa-0x4478b4
call 0x45f34c(address of unit_record, 0, 0x5c)     # C runtime memset: a blank map unit record; cdecl, caller removes 12 bytes ; 0x4478b9-0x4478c9
u8 unit_record[0x6] = trunc8(unit_type)     # map unit + 0x6 type ; 0x4478cc-0x4478cf
u8 unit_record[0x8] = u8[0x4dd920]     # map unit + 0x8 owner: the local player ; 0x4478d5-0x4478da
UnitDetailsTextFill 0x455e35(dialog, address of unit_record)     # the stats text of control 15 (attack, defense, speed, firing rate, range, move points, upkeep) for this new unit of the local colony ; 0x4478e0-0x4478e8
call 0x461e8c(address of line_text, u32[0x4a1900] "%d Labor", i32[price + 0])     # C runtime sprintf; cdecl, caller removes 12 bytes ; 0x4478ed-0x447905
SetDlgItemTextA 0x465a55(dialog, 23, address of line_text)     # need line 23: labor ; 0x447908-0x447912
u32[0x57497c] build_unit_technology_row = -1 ; 0x447917
i32 row = 0     # next free need line: control 24 + row ; 0x447921
i32 resource = 1     # resources 1 (Food) to 10 (Art) ; 0x447923
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x447969-0x44796c
    i32 amount = i32[price + 4 + resource * 4]     # [ebp + resource * 4 - 0x178] ; 0x447928
    if amount != 0 ; 0x44792f-0x447931
        u32[0x574984 + row * 4] need_row_resources = resource     # which resource need line 24 + row shows; only 5 slots are cleared ; 0x447933
        call 0x461e8c(address of line_text, 0x480898 "%d %s", amount, u32[0x4a111c + resource * 4])     # C runtime sprintf, for example "10 tons of wood" (resource amount names); cdecl, caller removes 16 bytes ; 0x44793a-0x447953
        SetDlgItemTextA 0x465a55(dialog, 24 + row, address of line_text) ; 0x447956-0x447962
        row = row + 1 ; 0x447967
    end
    resource = resource + 1 ; 0x447968
end
i32 technology = sx8(i8[0x49854f + unit_type * 24])     # unit table byte 15: technology needed ; 0x44796e-0x447974
u32[0x574980] build_unit_technology_needed = technology ; 0x44797c
if technology != 0 ; 0x447981-0x447983
    u32[0x57497c] build_unit_technology_row = row ; 0x447985
    SetDlgItemTextA 0x465a55(dialog, 24 + row, u32[0x498bf8 + u32[0x574980] * 40])     # technology table + 0x14 name text ; 0x44798b-0x447993, 0x44799a, 0x44799d-0x4479a2
    row = row + 1     # then on to the blank lines ; 0x44799c, 0x4479a7
else
    u32[0x57497c] build_unit_technology_row = -1 ; 0x4479a9
end
u8 line_text[0] = 0     # empty text ; 0x4479b3
while row < 4 (signed)     # blank the need lines left, up to control 27 ; 0x4479ba-0x4479bd, 0x4479d1-0x4479d4
    SetDlgItemTextA 0x465a55(dialog, 24 + row, address of line_text) ; 0x4479bf-0x4479cb
    row = row + 1 ; 0x4479d0
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4479d6-0x4479dc
```
