# 0x4350d6 PickerMarkOfAllTerritoriesClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4350d6 |
| Name | PickerMarkOfAllTerritoriesClear |
| Range | 0x4350d6-0x4350f5 31 sha256:300e6a92a4df6f50d8e4db2d359229ab310202651b8350ef7f5aeaea7ee53a1d |
| System | 13 |
| File | 13_interface/0x4350d6_PickerMarkOfAllTerritoriesClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1117 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none (eax holds the territory count + 1) |
| Reads | 0x47fb68:i16 territory count; 0x4f243a:u32 territory records + 0x1c flags (0x6ce bytes a record, indexed) |
| Writes | 0x4f243a:u32 territory records + 0x1c flags, value 2 (picker mark) cleared in records 0 to the territory count |
| Random | none |
| Calls | none |
| Called by | 0x434bed WorldMapViewPointerLeftButtonDown; 0x435117 SelectedTerritorySet |
| Data | none |
| Tests |  |

## What it does

Clears the picker mark (value 2 of the flags at +0x1c) on every territory record from 0 to the territory count, both included.

## Pseudocode

```
i32 territory_number = 0                                     ; 0x4350d6
while territory_number <= sx16(i16[0x47fb68] territory_count) (signed)     # tested before each pass; the jump at 0x4350d8 enters the loop at this test; record 0 and the last record are both included ; 0x4350d8, 0x4350e9-0x4350f2
    u32[0x4f243a + territory_number * 0x6ce] = u32[0x4f243a + territory_number * 0x6ce] & 0xfffffffd     # territory + 0x1c flags: clears value 2, the picker mark ; 0x4350da-0x4350e0
    territory_number = territory_number + 1                  ; 0x4350e8
end
frame ret                                                    ; 0x4350f4
```
