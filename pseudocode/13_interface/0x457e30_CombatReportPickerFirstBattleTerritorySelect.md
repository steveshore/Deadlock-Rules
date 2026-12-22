# 0x457e30 CombatReportPickerFirstBattleTerritorySelect
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457e30 |
| Name | CombatReportPickerFirstBattleTerritorySelect |
| Range | 0x457e30-0x457e6b 59 sha256:cb8463077370260da77ac2131d89df8d2aa9ddaba57fd7d44b63e436a99bdecf |
| System | 13 |
| File | 13_interface/0x457e30_CombatReportPickerFirstBattleTerritorySelect.md |
| Status | written |
| Build order | 0 |
| Tracker | 1930 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when a territory was picked, 0 when every territory is barred |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number; records 0 to the territory count, + 0x1c flags, bit 0x4 barred) |
| Writes | 0x4af4d4:i32 picked territory of the territory-picker dialogs (unchanged when none is found); 0x4f241e+0x1c:u32 territory flags (bit 0x2 set on the picked territory) |
| Random | none |
| Calls | none |
| Called by | 0x457e6b CombatReportPickerInitialize |
| Data | none |
| Tests |  |

## What it does

Finds the first territory, from 0 to the territory count, whose flag bit 0x4 (barred) is clear, makes it the picked territory, sets its picked mark (bit 0x2) and returns 1. With none it returns 0 and changes nothing.

## How it is used

The picker initialization 0x457e6b runs it right after 0x457d00 has barred every territory without a battle to watch; 0 ends the dialog with -1.

## Pseudocode

```
ptr territories = 0x4f241e     # territory records, 0x6ce bytes each ; 0x457e30
i32 territory = 0 ; 0x457e35
while territory <= sx16(i16[0x47fb68]) (signed)     # territory records 0 to the territory count; tested before each pass, the jump at 0x457e37 enters the loop at this test ; 0x457e37, 0x457e5d-0x457e66
    if (u8[territories + territory * 0x6ce + 0x1c] & 4) == 0     # flag bit 0x4 clear: not barred, a battle to watch there ; 0x457e39-0x457e44
        i32[0x4af4d4] = territory     # picked territory ; 0x457e46
        u32[territories + territory * 0x6ce + 0x1c] = u32[territories + territory * 0x6ce + 0x1c] | 2     # flag bit 0x2: the picked territory ; 0x457e4b-0x457e51
        return 1 ; 0x457e56
        frame ret ; 0x457e5b
    end
    territory = territory + 1 ; 0x457e5c
end
return 0     # no territory with a battle to watch ; 0x457e68
frame ret ; 0x457e6a
```
