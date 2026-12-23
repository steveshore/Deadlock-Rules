# 0x4578e6 BuildingProductionDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4578e6 |
| Name | BuildingProductionDialogInitialize |
| Range | 0x4578e6-0x457aaa 452 sha256:366955ad611cd337e15e0d3da160568865e206f65e0dd36e3c8a264892a2996f |
| System | 13 |
| File | 13_interface/0x4578e6_BuildingProductionDialogInitialize.md |
| Status | written |
| Build order | 4 |
| Tracker | 1927 |
| Rules | B5 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window handle of Building Production 12500 or 12600); building:ptr@[ebp+0xc] (building record, the WM_INITDIALOG parameter) |
| Returns | none |
| Reads | building+0x2:u16 flags (0x2 all materials received, 0x4 switched on, 0x8 circular queue); building+0x3:u8 lock bits of bars 0 to 4 (bits 0x1 to 0x10, the flag value's 0x100 << bar); building+0x4:i8 type; building+0x5:i8 family; building+0x7:i8 anchor square 0 to 35; building+0x8:i16 territory number; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4a123c:ptr format text "%s Production" (0x4a2131); 0x4979a4:ptr building table name text (40-byte rows by type); 0x4979b0:u8 building table + 0xc energy upkeep, low byte; 0x57eb40:ptr building record of the Building Production screen (read back after it is set); 0x57e9d0:u32 running bit of the dialog (read back for Shut Down) |
| Writes | 0x499c38:u32 dialog open for the tutorial (2 Building Production); 0x4aef8c:u32 bar button held, for the bar control 0x456b03 (0); 0x57eb34:u32 window handle of the open Building Production dialog; 0x57eb40:ptr building record of the Building Production screen; 0x57eb38:i32 square of that building; 0x57eb3c:ptr territory record of that building; 0x57e9f8-0x57eb0c:snapshot of the building record (0x114 bytes, put back by Cancel); 0x57e9d0:u32 running bit of the dialog (flags & 0x4: 4 switched on, 0 shut down); 0x57e9e8-0x57e9f8:client rectangle of bar control 38 (right edge 0x57e9f0); the dialog's title, lock boxes 73 to 77, Shut Down 78 and Circular Queue 13 through the Windows calls |
| Random | none |
| Calls | 0x45f2dc; 0x461e8c; 0x465aaf; 0x4659e3; 0x45719c BuildingProductionDialogLaborAndEnergyTextShow; 0x465a61; 0x465989; 0x4659c5; 0x457093 BuildingProductionDialogBarRowsFill; 0x456f53 BuildingProductionDialogUnitQueueListFill; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x457aaa BuildingProductionDialogProcedure |
| Data | buildings.csv |
| Tests |  |

## What it does

Initializes the Building Production dialog (12500 or 12600, spec B5): keeps the building, its square and territory record and a 0x114-byte snapshot for Cancel, notes the tutorial dialog (2) and the running bit (flags 0x4), sets the title "<building> Production", the lock boxes 73 to 77, text 10, the bar rows and the Unit Queue list, removes Shut Down for a switched-on, paid, no-upkeep building and Set Port.. for a building outside family 7, ticks Shut Down while the building is switched off and Circular Queue from flag 0x8, and places the dialog centered in the upper third.

## How it is used

Called by the procedure 0x457aaa on WM_INITDIALOG with the building record as the parameter (the dialog is opened by 0x433f8f).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xffffff00; push ebx; push esi     # 256 bytes of locals: title_text ; 0x4578e6-0x4578f0
u32 dialog = argument 1     # window handle of Building Production (12500 or 12600) ; 0x4578f1
u32[0x499c38] = 2     # dialog open for the tutorial: 2 Building Production ; 0x4578f9
u32[0x4aef8c] = 0     # bar button held, for the bar control 0x456b03: not held ; 0x457903-0x457905
u32[0x57eb34] = dialog     # window handle of the open Building Production dialog ; 0x45790a
ptr building = argument 2     # building record, the dialog's initialization parameter ; 0x457910
u32[0x57eb40] = building     # building record of the Building Production screen; read back through esi = 0x57eb40 at each use below ; 0x4578f4, 0x457913
u32[0x57eb38] = sx8(i8[u32[0x57eb40] + 0x7])     # square of that building: +7 anchor square 0 to 35 ; 0x457915-0x45791b
u32[0x57eb3c] = 0x4f241e + sx16(i16[u32[0x57eb40] + 0x8]) * 0x6ce     # territory record of that building: +8 territory number, records of 0x6ce bytes (signed, lower 32 bits kept) ; 0x457920-0x457932
call 0x45f2dc(0x57e9f8, u32[0x57eb40], 0x114)     # C runtime memory copy (destination, source, count): snapshot of the 0x114-byte building record, put back by Cancel ; 0x457937-0x457948
u32[0x57e9d0] = u16[u32[0x57eb40] + 0x2] & 4     # running bit of the dialog: flags 0x4 switched on (4), or 0 when shut down ; 0x45794b-0x457954
call 0x461e8c(address of title_text, u32[0x4a123c], u32[0x4979a4 + sx8(i8[u32[0x57eb40] + 0x4]) * 40])     # C runtime sprintf: "%s Production" with the name of building type +4 (building table rows of 40 bytes) ; 0x457959-0x45797b
SetWindowTextA 0x465aaf(dialog, address of title_text)       ; 0x45797e-0x457986
# lock boxes 73 to 77 from the lock bits of bars 0 to 4 (flags byte +3 bits 0x1 to 0x10, the flag value's 0x100 << bar)
CheckDlgButton 0x4659e3(dialog, 0x49, 1 if (u8[u32[0x57eb40] + 0x3] & 1) != 0 else 0)     # box 73, bar 0 ; 0x45798b-0x45799d
CheckDlgButton 0x4659e3(dialog, 0x4a, 1 if (u8[u32[0x57eb40] + 0x3] & 2) != 0 else 0)     # box 74, bar 1 ; 0x4579a2-0x4579b4
CheckDlgButton 0x4659e3(dialog, 0x4b, 1 if (u8[u32[0x57eb40] + 0x3] & 4) != 0 else 0)     # box 75, bar 2 ; 0x4579b9-0x4579cb
CheckDlgButton 0x4659e3(dialog, 0x4c, 1 if (u8[u32[0x57eb40] + 0x3] & 8) != 0 else 0)     # box 76, bar 3 ; 0x4579d0-0x4579e2
CheckDlgButton 0x4659e3(dialog, 0x4d, 1 if (u8[u32[0x57eb40] + 0x3] & 0x10) != 0 else 0)     # box 77, bar 4 ; 0x4579e7-0x4579f9
BuildingProductionDialogLaborAndEnergyTextShow 0x45719c(u32[0x57eb40], dialog)     # text 10 ; 0x4579fe-0x457a01
u32 bar_control = GetDlgItem 0x465a61(dialog, 0x26)     # bar control 38 ; 0x457a0b-0x457a0e
GetClientRect 0x465989(bar_control, 0x57e9e8)     # client rectangle of bar control 38 (its right edge 0x57e9f0 gives the bar width) ; 0x457a06, 0x457a13-0x457a14
if u32[0x57e9d0] != 0 and (u8[u32[0x57eb40] + 0x2] & 2) != 0 and u8[0x4979b0 + sx8(i8[u32[0x57eb40] + 0x4]) * 40] == 0     # switched on, all materials received, and the type's energy upkeep (building table +0xc, low byte) 0 ; 0x457a19-0x457a3b
    u32 shut_down_box = GetDlgItem 0x465a61(dialog, 0x4e)     # Shut Down, 78 ; 0x457a3d-0x457a40
    DestroyWindow 0x4659c5(shut_down_box)                    ; 0x457a45-0x457a46
end
BuildingProductionDialogBarRowsFill 0x457093(dialog)         ; 0x457a4b-0x457a4c
if sx8(i8[u32[0x57eb40] + 0x5]) != 7     # +5 family; 7 Shipyard and Hydroport ; 0x457a51-0x457a5a
    u32 set_port_button = GetDlgItem 0x465a61(dialog, 0xe)     # Set Port.., 14 ; 0x457a5c-0x457a5f
    DestroyWindow 0x4659c5(set_port_button)                  ; 0x457a64-0x457a65
end
BuildingProductionDialogUnitQueueListFill 0x456f53(dialog)   ; 0x457a6a-0x457a6b
u32 shut_down_ticked = 1 if u32[0x57e9d0] == 0 else 0     # compare with 1, unsigned borrow, negated: ticked while shut down ; 0x457a70-0x457a7a
CheckDlgButton 0x4659e3(dialog, 0x4e, shut_down_ticked)     # Shut Down, 78 (no box when it was removed above) ; 0x457a7c-0x457a80
CheckDlgButton 0x4659e3(dialog, 0xd, 1 if (u8[u32[0x57eb40] + 0x2] & 8) != 0 else 0)     # Circular Queue, 13: flags 0x8 ; 0x457a85-0x457a97
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x457a9c-0x457a9d
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8         ; 0x457aa2-0x457aa7
```
