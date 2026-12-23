# 0x456810 BuildingProductionDialogBarReadoutSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456810 |
| Name | BuildingProductionDialogBarReadoutSet |
| Range | 0x456810-0x45692e 286 sha256:92a03a5455623edc0f30ee8c3b6e6bafd85c8872a9a3cc06185e46a63f68e755 |
| System | 13 |
| File | 13_interface/0x456810_BuildingProductionDialogBarReadoutSet.md |
| Status | written |
| Build order | 2 |
| Tracker | 1915 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; row:i32@[ebp+8] (bar row 0 to 4) |
| Returns | none (eax is left holding the result of SetDlgItemTextA) |
| Reads | 0x57eb0c:i32 outputs of bars 0 to 4 (5 x i32); 0x4aefa8:i32 output of bar 4 last seen (-1 in the data); 0x57eb34:u32 window handle of the open Building Production dialog; 0x57eb40:ptr building record of the Building Production screen; building + 0x14 (u16/i16 labor left), + 0x16 (i16 upgrade progress); 0x4aefef:text "%d"; 0x4a11ec:ptr text "Never"; 0x4a11f0:ptr text "1 turn"; 0x4a11f4:ptr text "%s turns"; 0x4a11f8:ptr text "Finished" |
| Writes | 0x4aefa8:i32 output of bar 4 last seen |
| Random | none |
| Calls | 0x461e8c; 0x465a61; 0x465929; 0x42864f UpgradeLaborOfBuilding; 0x441405 NumberToTextWithThousandsCommas; 0x465a55 |
| Called by | 0x45692e BarShareSetOnProductionScreen; 0x457093 BuildingProductionDialogBarRowsFill |
| Data | dialogs.json; strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests |  |

## What it does

Sets the readout (control 48 + row) of one bar of Building Production: the bar's output as a number, but for row 0 (construction or upgrade) the turns left, "Never" when the output is 0, else the labor still to do divided by the output, rounded up, as "Finished", "1 turn" or "n turns". When row 4's output differs from the last one seen it also redraws the Unit Queue list.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x50; push ebx; push esi     # locals: the 64-byte readout_text at [ebp-0x40] and the 16-byte number_text at [ebp-0x50] ; 0x456810-0x456817
i32 row = argument 1     # bar row 0 to 4 ; 0x456818
# the outputs of bars 0 to 4 are i32 numbers from 0x57eb0c (the address is kept in esi): output of bar n = i32[0x57eb0c + n * 4]
call 0x461e8c(address of readout_text, 0x4aefef "%d", i32[0x57eb0c + row * 4])     # C runtime sprintf: the bar's output as a plain signed number, no thousands commas; cdecl, the caller removes the arguments ; 0x45681b-0x456831
if row == 4 and i32[0x57eb0c + 4 * 4] != i32[0x4aefa8]     # the fifth bar's output differs from the last one seen (-1 at program start) ; 0x456834-0x456842
    InvalidateRect 0x465929(GetDlgItem 0x465a61(u32[0x57eb34] dialog, 6), 0, 0)     # the Unit Queue list: its rows show turns left worked out from this output; the whole list, background not erased ; 0x456844-0x456856
    i32[0x4aefa8] = i32[0x57eb0c + 4 * 4] ; 0x45685b-0x45685e
end
if row == 0     # construction or upgrade: the turns left instead of the output ; 0x456863-0x456865
    # i32[0x57eb0c] is the output of bar 0, read again from memory at each use
    if i32[0x57eb0c] == 0 ; 0x45686b-0x45686e
        call 0x461e8c(address of readout_text, u32[0x4a11ec] "Never")     # C runtime sprintf ; 0x456870-0x456882
    else
        if u16[u32[0x57eb40] building + 0x14] != 0     # building record of the Building Production screen, + 0x14 labor left: a construction site or a damaged building ; 0x456887-0x456891
            i32 turns = (sx16(i16[u32[0x57eb40] building + 0x14]) + i32[0x57eb0c] - 1) / i32[0x57eb0c]     # rounded up for positive numbers (the division itself is signed and rounds toward zero) ; 0x456893-0x4568a4
        else
            i32 upgrade_labor = UpgradeLaborOfBuilding 0x42864f(u32[0x57eb40] building)     # labor the upgrade needs, -1 when the building cannot upgrade ; 0x4568a6-0x4568ac
            turns = (upgrade_labor - sx16(i16[u32[0x57eb40] building + 0x16]) + i32[0x57eb0c] - 1) / i32[0x57eb0c]     # + 0x16 upgrade progress; same rounding ; 0x4568b1-0x4568c3
        end
        if turns == 0 ; 0x4568c5-0x4568c7
            call 0x461e8c(address of readout_text, u32[0x4a11f8] "Finished")     # C runtime sprintf ; 0x4568c9-0x4568db
        else if turns == 1 ; 0x4568dd-0x4568e0
            call 0x461e8c(address of readout_text, u32[0x4a11f0] "1 turn")     # C runtime sprintf ; 0x4568e2-0x4568f4
        else
            ptr number = NumberToTextWithThousandsCommas 0x441405(turns, address of number_text)     # returns number_text ; 0x4568f6-0x4568fb
            call 0x461e8c(address of readout_text, u32[0x4a11f4] "%s turns", number)     # C runtime sprintf ; 0x456900-0x456910
        end
    end
end
SetDlgItemTextA 0x465a55(u32[0x57eb34] dialog, row + 0x30, address of readout_text)     # readout control 48 + row ; 0x456913-0x456921
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x456926-0x45692b
```
