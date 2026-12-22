# 0x434b45 SelectedUnitNextOfSameCategory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x434b45 |
| Name | SelectedUnitNextOfSameCategory |
| Range | 0x434b45-0x434bed 168 sha256:3dce7fbc7973bd21834c7d8d996aed6865234ef926566d667e0c91ac03ef6233 |
| System | 13 |
| File | 13_interface/0x434b45_SelectedUnitNextOfSameCategory.md |
| Status | written |
| Build order | 2 |
| Tracker | 1113 |
| Rules | F37.8 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4d1e70:ptr selected unit; 0x478014:i32 current territory number; 0x4f241e:territory records, 0x6ce bytes each (territory n at 0x4f241e + 0x6ce x n); territory+0x20:u8 owner (compared as a byte); territory+0x21:u8 land flag (0 ocean); 0x47a720:u32 unit position counter of the world map hit test; unit+0x8:u8 owner (compared as a byte) |
| Writes | 0x47a720:u32 unit position counter (one more, or 0 on wrapping); 0x4d1e70:ptr selected unit (the next unit, the first on wrapping, 0 when there is none) |
| Random | none |
| Calls | 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit; 0x430e4c UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition |
| Called by | 0x434bed WorldMapViewPointerLeftButtonDown; 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

With a unit selected, selects the next unit of the same stack category (sea categories on an ocean territory, land categories on land) in the current territory, among the territory owner's units when the selected unit belongs to the owner, else among the other colonies' units, by stepping the hit test's position counter; past the last one it goes back to the first (spec F37.8, F37.13). With no unit at position 0 either, the selection is cleared.

## How it is used

Command 610 (0x444b09, no key or menu item) and a Shift press on the selected unit on the world map (0x434dcb in 0x434bed, not in the tutorial), which then marks the new selection's reach.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi  ; 0x434b45-0x434b4a
if u32[0x4d1e70] != 0     # selected unit                    ; 0x434b4b-0x434b52
    ptr territory = 0x4f241e + i32[0x478014] * 0x6ce     # current territory (signed, lower 32 bits kept) ; 0x434b58-0x434b62
    if u8[territory + 0x21] == 0     # +0x21 0: ocean territory ; 0x434b68-0x434b6c
        i32 category = SeaStackCategoryOfUnit 0x430b7a(u32[0x4d1e70]) ; 0x434b6e-0x434b74, 0x434b79-0x434b7b
    else
        category = LandStackCategoryOfUnit 0x430dea(u32[0x4d1e70]) ; 0x434b7d-0x434b83, 0x434b88
    end
    ptr selected = u32[0x4d1e70]                             ; 0x434b8a
    # others: 1 when the selected unit's owner (+0x8) is not the territory's owner (+0x20), else 0 (bytes compared)
    u32 others = (u8[selected + 0x8] != u8[territory + 0x20]) ? 1 : 0 ; 0x434b8f-0x434b98
    u32[0x47a720] = u32[0x47a720] + 1     # unit position counter, shared with the hit test 0x43417e ; 0x434b9b-0x434b9c
    ptr next_unit = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(territory, category, u32[0x47a720], others) ; 0x434ba2-0x434baa
    if next_unit == 0     # past the last one: wrap to the first ; 0x434baf-0x434bb3
        u32[0x47a720] = 0                                    ; 0x434bb5-0x434bb7
        selected = u32[0x4d1e70]                             ; 0x434bbc
        others = (u8[selected + 0x8] != u8[territory + 0x20]) ? 1 : 0 ; 0x434bc1-0x434bca
        # 0 when there is no such unit at position 0 either: the selection is cleared
        u32[0x4d1e70] = UnitOfCategoryLocalPlayerSeesInTerritoryAtPosition 0x430e4c(territory, category, u32[0x47a720], others) ; 0x434bcd-0x434be0
    else
        u32[0x4d1e70] = next_unit                            ; 0x434be2
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                ; 0x434be8-0x434bec
```
