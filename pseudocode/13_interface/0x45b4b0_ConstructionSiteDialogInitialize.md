# 0x45b4b0 ConstructionSiteDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b4b0 |
| Name | ConstructionSiteDialogInitialize |
| Range | 0x45b4b0-0x45b64b 411 sha256:ecf051b3ec0178286fdd5870c59b00a5cd01c6605ff75e860a0b7a96b38ee0c3 |
| System | 13 |
| File | 13_interface/0x45b4b0_ConstructionSiteDialogInitialize.md |
| Status | written |
| Build order | 2 |
| Tracker | 1978 |
| Rules | F37.9 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the construction-site box's window); building:ptr@[ebp+0xc] (the construction site's building record, the dialog parameter) |
| Returns | none (the procedure 0x45b64b returns 1 itself) |
| Reads | 0x47fa78:ptr local player record; 0x4979a4:ptr building table name text (40-byte rows, by type); 0x4a18c4:ptr text 'Materials Collected'; 0x4af1a0 text of two line breaks; 0x4af1a3 format text '%s\n%d/%d\n\n'; 0x4a1098:ptr resource name texts (4 bytes per resource, read for 1 to 10); 0x4a1058:ptr text 'OK'; 0x4a18c8:ptr text 'Shut Down'; 0x57f2bc:ptr construction-site building (read back after it is set); building+0x2:u8 flags (bit 0x4 switched on); building+0x4:i8 building type; building+0x8:i16 territory number; building+0x30:i32 delivered amounts, resource k at + 0x30 + 4 x k |
| Writes | 0x57f2bc:ptr construction-site building of the box; 0x57f2c0:ptr its territory record (0x4f241e + 0x6ce x territory number; 0x4f241e territory records, 0x6ce bytes each, the address used as a number); local text of 1,024 bytes; local price of 13 32-bit numbers; local line of 256 bytes |
| Random | none |
| Calls | 0x465aaf; 0x429641 PriceOfCityCenterByNumber; 0x4295cd PriceOfBuildingType; 0x45f37c; 0x443684 MetalValueOfResourceAmounts; 0x461e8c; 0x465a61; 0x4659c5; 0x465a55; 0x4412dd DialogDefaultButtonSet; 0x4659e3; 0x441339 DialogPlaceCenteredUpperThird; 0x4659a7 |
| Called by | 0x45b64b ConstructionSiteDialogProcedure |
| Data | buildings.csv; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Initializes the construction-site box (template 10400): keeps the building and its territory in 0x57f2bc and 0x57f2c0, titles the box with the building's name and fills text 8 with 'Materials Collected', an empty line, and for each of resources 1 to 10 that the price names the resource's name and 'collected/needed' (Iron collected as metal value, 0x443684; the price from PriceOfCityCenterByNumber 0x429641 for a City Center, else the local colony's PriceOfBuildingType 0x4295cd). It removes OK, relabels Cancel 'OK' and makes it the default, labels Shut Down (10) and checks it while the building's switched-on bit (+0x2 bit 0x4) is clear, then centers the box in the upper third; the code also has a branch that closes the box with 0 for a 0 building, but it reads the building's territory number (+0x8) before that test, so the branch cannot help.

## How it is used

Run on WM_INITDIALOG by the box's procedure 0x45b64b, which the building orders 0x433f8f open (0x43402c) with the building as the dialog parameter; the commands 0x45b3d0 and the portrait draw 0x45b442 read the building back from 0x57f2bc.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x534; push ebx; push esi; push edi ; 0x45b4b0-0x45b4bb
ptr dialog = argument 1     # the box's window ; 0x45b4bc
ptr site_slot = 0x57f2bc     # address of the box's building pointer ; 0x45b4bf
u32[0x57f2bc] construction_site_building = argument 2     # the building record the box shows ; 0x45b4c4-0x45b4c7
# building + 0x8 is read before the 0 test below
i32 territory_number = sx16(i16[u32[site_slot] + 0x8])     # the building's territory ; 0x45b4c9-0x45b4cb
u32[0x57f2c0] construction_site_territory = territory_number * 0x6ce + 0x4f241e     # territory records, 0x6ce bytes each; signed, lower 32 bits kept ; 0x45b4cf-0x45b4db
if u32[site_slot] != 0 ; 0x45b4e0-0x45b4e3
{
    ptr building = u32[site_slot] ; 0x45b4e9
    i32 type = sx8(i8[building + 0x4])     # building type ; 0x45b4eb
    SetWindowTextA 0x465aaf(dialog, u32[0x4979a4 + type * 40])     # the title: the building table's name text (40-byte rows) ; 0x45b4ef-0x45b4fa
    # i32 price[13] at [ebp - 0x434]: + 0 labor, + 4 + 4 x k amount of resource k for k 0 to 10, + 0x30 technology needed
    if sx8(i8[u32[site_slot] + 0x4]) == 0x21     # City Center (type 33) ; 0x45b4ff-0x45b508
    {
        PriceOfCityCenterByNumber 0x429641(u32[site_slot], address of price)     # the price paid when it was placed ; 0x45b50a-0x45b518
    }
    else
    {
        PriceOfBuildingType 0x4295cd(u32[0x47fa78], sx8(i8[u32[site_slot] + 0x4]), 1, address of price)     # 0x47fa78 local player record; terrain argument 1 (never read) ; 0x45b51a-0x45b530
    }
    u8 text[1024] at [ebp - 0x400] = the text u32[0x4a18c4] "Materials Collected", its 0 included     # inline string copy: scan for the 0, then 4 bytes at a time and the 0 to 3 left; esi and edi saved and restored around it ; 0x45b535-0x45b562
    call 0x45f37c(address of text, 0x4af1a0 "\n\n")     # C runtime strcat (cdecl): an empty line ; 0x45b563-0x45b574
    i32 resource = 1 ; 0x45b577
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45b5d7-0x45b5db
    {
        if i32[ebp - 0x434 + 4 + resource * 4] != 0     # the price's amount of this resource: only resources the building costs ; 0x45b57c-0x45b584
        {
            if resource == 4     # Iron: shown as metal value ; 0x45b586-0x45b589
            {
                i32 collected = MetalValueOfResourceAmounts 0x443684(u32[site_slot] + 0x30)     # the site's delivered amounts (building + 0x30 + 4 x resource) ; 0x45b58b-0x45b596
            }
            else
            {
                i32 collected = i32[u32[site_slot] + 0x30 + resource * 4]     # delivered amount of this resource ; 0x45b598-0x45b59a
            }
            # u8 line[256] at [ebp - 0x534]: one resource's lines
            call 0x461e8c(address of line, 0x4af1a3 "%s\n%d/%d\n\n", u32[0x4a1098 + resource * 4], collected, i32[ebp - 0x434 + 4 + resource * 4])     # C runtime sprintf (cdecl): resource name text, collected / needed ; 0x45b59e-0x45b5be
            call 0x45f37c(address of text, address of line)     # C runtime strcat (cdecl) ; 0x45b5c1-0x45b5d4
        }
        resource = resource + 1 ; 0x45b5d7
    }
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # the OK button is removed ; 0x45b5dd-0x45b5e6
    SetDlgItemTextA 0x465a55(dialog, 2, u32[0x4a1058])     # Cancel relabeled with the text "OK" ; 0x45b5eb-0x45b5f4
    SetDlgItemTextA 0x465a55(dialog, 8, address of text) ; 0x45b5f9-0x45b603
    SetDlgItemTextA 0x465a55(dialog, 10, u32[0x4a18c8])     # check box 10 labeled "Shut Down" ; 0x45b608-0x45b611
    DialogDefaultButtonSet 0x4412dd(dialog, 2) ; 0x45b616-0x45b619
    u32 shut_down_checked = 0 ; 0x45b61e
    if (u8[u32[site_slot] + 0x2] & 4) == 0     # building flags bit 0x4 (switched on) clear ; 0x45b620-0x45b626
    {
        shut_down_checked = 1 ; 0x45b628
    }
    CheckDlgButton 0x4659e3(dialog, 10, shut_down_checked) ; 0x45b629-0x45b62d
    DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x45b632-0x45b638
}
else
{
    EndDialog 0x4659a7(dialog, 0) ; 0x45b63a-0x45b63d
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x45b642-0x45b648
```
