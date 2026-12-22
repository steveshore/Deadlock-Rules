# 0x438340 BuildingAndUnitListsRebuildAfterLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438340 |
| Name | BuildingAndUnitListsRebuildAfterLoad |
| Range | 0x438340-0x43834f 15 sha256:a337626abbecd99054111c48a3f20eee2b55f6d41d87709d9f5e5ed1b34e3f52 |
| System | 16 |
| File | 16_files/0x438340_BuildingAndUnitListsRebuildAfterLoad.md |
| Status | written |
| Build order | 6 |
| Tracker | 1204 |
| Rules | G12 |
| Arguments | cdecl; none |
| Returns | none (eax holds what 0x422191 left; the caller does not read it) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x428a36 BuildingRecordListsRebuildAfterLoad; 0x422191 UnitFreeListRebuildAfterLoad |
| Called by | 0x438579 SavedGameFileRead |
| Data | none |
| Tests |  |

## What it does

After a load, rebuilds the building record lists (0x428a36) and then the unit free list (0x422191).

## How it is used

Called by the load 0x438579 after the deal log is cleared and the black market reset (G12 .156238).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x438340-0x438341
BuildingRecordListsRebuildAfterLoad 0x428a36()                   ; 0x438343
UnitFreeListRebuildAfterLoad 0x422191()     # its result is returned in eax, as the caller does not read it ; 0x438348
frame pop ebp; ret                                               ; 0x43834d-0x43834e
```
