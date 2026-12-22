# 0x45d955 GlobalProductionDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d955 |
| Name | GlobalProductionDialogInitialize |
| Range | 0x45d955-0x45da70 283 sha256:7f0384299b5bf41b1ed8874eeec7b529fdb9de7968f2cebe1a0180f942927bc3 |
| System | 13 |
| File | 13_interface/0x45d955_GlobalProductionDialogInitialize.md |
| Status | written |
| Build order | 2 |
| Tracker | 2031 |
| Rules | F37.9 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Global Production dialog's window) |
| Returns | none (the procedure 0x45db21 returns 1 itself) |
| Reads | 0x47fa78:ptr local player record; 0x4af3bc-0x4af41c control group table, 6 records of 16 bytes (+0 u8 building type, +2 i16 bar count, +6 i16 starting value of each bar, +0xc i16 first bar control id); 0x4af3b4:i32 Build Units bar starting value (50); 0x4af3b8:i32 Upgrade bar starting value (50); local building record +0x1f to +0x22:u8 kinds of bars 1 to 4 (set by 0x429ad6) |
| Writes | 0x4af3bc+0x4:u16 bars shown of each record (+ 16 x group); 0x4af3bc+0x6:i16 starting value of each removed bar, set to 0 (+ 16 x group + 2 x bar); local building record of 0x114 bytes (cleared, + 4 building type) |
| Random | none |
| Calls | 0x45f34c; 0x429ad6 BuildingBarKindsSet; 0x465a61; 0x465a31; 0x4659c5; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45db21 GlobalProductionDialogProcedure |
| Data | dialogs.json#control_calls.control_group_table; buildings.csv |
| Tests |  |

## What it does

Initializes the Global Production dialog (13700): for each of the six building kinds of the table 0x4af3bc it sets up a blank building of that type for the local colony (BuildingBarKindsSet 0x429ad6) and, for each bar control of the group, keeps it when the building's matching bar (bar n + 1) has a kind, giving it the bar window procedure 0x45d8fc and its starting value as user data, or destroys it and clears its starting value in the table; it stores each group's count of kept bars at +4. Controls 33 and 34 (Build Units, Upgrade) get the bar procedure with the values 0x4af3b4 and 0x4af3b8 (50 each), and the dialog is centered in the upper third.

## How it is used

Run on WM_INITDIALOG by the procedure 0x45db21; the dialog is opened only by command 351 (0x43366e), which nothing sends (UI .29026).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x11c; push ebx; push esi; push edi ; 0x45d955-0x45d960
# dialog = argument 1, the Global Production dialog's window (read at each call)
i32 group = 0     # local_0x4: record of the control group table ; 0x45d961-0x45d963
while group < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45da04-0x45da0b
{
    ptr record = 0x4af3bc + group * 16     # Global Production control groups, 16-byte records: + 0 building type (byte), + 2 bar count, + 4 bars shown, + 6 starting value of each bar (16-bit), + 0xc first bar control id ; 0x45d966-0x45d96c
    # u8 sample_building[0x114] at [ebp - 0x11c]: a blank building record
    call 0x45f34c(address of sample_building, 0, 0x114)     # C runtime memset (cdecl): the whole record to 0 ; 0x45d972-0x45d985
    u8[ebp - 0x118] = u8[record + 0x0]     # sample_building + 4, the building type, from the group ; 0x45d988-0x45d98a
    BuildingBarKindsSet 0x429ad6(u32[0x47fa78], address of sample_building)     # 0x47fa78 local player record; no labor left, so bars 1 to 4 take the building table's kinds, 0 where the colony lacks the technology ; 0x45d990-0x45d99d
    i32 shown = 0     # local_0x8 ; 0x45d9a2-0x45d9a4
    i32 bar = 0 ; 0x45d9a7-0x45d9a9
    while bar < sx16(i16[record + 0x2]) (signed)     # bar count of the group ; 0x45d9f4-0x45d9fa
    {
        ptr control = GetDlgItem 0x465a61(dialog, sx16(i16[record + 0xc]) + bar) ; 0x45d9ab-0x45d9ba
        if u8[ebp - 0xfd + bar] != 0     # sample_building + 0x1f + bar: the kind of bar bar + 1 ; 0x45d9bc-0x45d9c4
        {
            SetWindowLongA 0x465a31(control, -4, 0x45d8fc)     # GWL_WNDPROC: the bar's own window procedure ; 0x45d9c6-0x45d9ce
            SetWindowLongA 0x465a31(control, -21, sx16(i16[record + 6 + bar * 2]))     # GWL_USERDATA: the bar's starting value ; 0x45d9d3-0x45d9dc
            shown = shown + 1 ; 0x45d9e1-0x45d9e4
        }
        else
        {
            DestroyWindow 0x4659c5(control) ; 0x45d9e6-0x45d9e7
            u16[record + 6 + bar * 2] = 0     # the table's starting value is cleared ; 0x45d9ec
        }
        bar = bar + 1 ; 0x45d9f3
    }
    u16[record + 0x4] = trunc16(shown)     # bars shown ; 0x45d9fc-0x45da00
    group = group + 1 ; 0x45da04
}
ptr build_units_bar = GetDlgItem 0x465a61(dialog, 0x21)     # control 33, Build Units ; 0x45da11-0x45da1b
SetWindowLongA 0x465a31(build_units_bar, -4, 0x45d8fc)     # GWL_WNDPROC ; 0x45da1d-0x45da25
SetWindowLongA 0x465a31(build_units_bar, -21, u32[0x4af3b4])     # GWL_USERDATA: Build Units starting value (50) ; 0x45da2a-0x45da33
ptr upgrade_bar = GetDlgItem 0x465a61(dialog, 0x22)     # control 34, Upgrade ; 0x45da38-0x45da42
SetWindowLongA 0x465a31(upgrade_bar, -4, 0x45d8fc)     # GWL_WNDPROC ; 0x45da44-0x45da4c
SetWindowLongA 0x465a31(upgrade_bar, -21, u32[0x4af3b8])     # GWL_USERDATA: Upgrade starting value (50) ; 0x45da51-0x45da5a
DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x45da5f-0x45da62
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x45da67-0x45da6d
```
