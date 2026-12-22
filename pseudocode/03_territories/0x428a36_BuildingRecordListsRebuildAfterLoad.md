# 0x428a36 BuildingRecordListsRebuildAfterLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428a36 |
| Name | BuildingRecordListsRebuildAfterLoad |
| Range | 0x428a36-0x428ad8 162 sha256:2c1c71411d0107a6d240b23e00c668008da560609a8ea9f9c90622948d2586c3 |
| System | 3 |
| File | 03_territories/0x428a36_BuildingRecordListsRebuildAfterLoad.md |
| Status | written |
| Build order | 0 |
| Tracker | 913 |
| Rules | G12 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left 0) |
| Reads | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes; the address is also used as a number): + 0x4 (u8 type, 0 = record not in use), + 0x110 (ptr previous) |
| Writes | 0x4bf918:ptr head of the list of building records in use; 0x4bf914:ptr head of the free list of building records; free records (from the first one whose type is 0 to record 999): + 0x10c (ptr next: the following record), + 0x110 (ptr previous: the record before; 0 for the first free record); 0x565456:ptr building record + 0x10c next of record 999 (written as 0x521e3e + 0x43618; set to 0) |
| Random | none |
| Calls | none |
| Called by | 0x438340 BuildingAndUnitListsRebuildAfterLoad |
| Data | none |
| Tests |  |

## What it does

After a load, rebuilds the two list heads of the building records (spec G12): the head of the list in use (0x4bf918) is the last record, among the leading records whose type (+ 0x4) is not 0, whose previous pointer (+ 0x110) is 0 (0 when there is none); the free list (0x4bf914) is every record from the first one whose type is 0 up to record 999, chained in array order, with the first one's previous and record 999's next set to 0.

## How it is used

Called by the load routine 0x438340 after the whole file is read; the reader 0x437b3c has already packed the records in use into slots 0 up and turned their saved numbers back into list pointers.

## Pseudocode

```
frame push ebx                                                   ; 0x428a36
ptr records = 0x521e3e     # building records: 1,000 of 0x114 (276) bytes ; 0x428a37
u32[0x4bf918] used_head = 0                                      ; 0x428a3c-0x428a3e
i32 index = 0                                                    ; 0x428a43-0x428a45
# the records in use come first (the loader packs them into slots 0 up); walk them while the type byte + 4 is not 0
while index < 1000 (signed) and u8[records + index * 0x114 + 0x4] != 0     # type ; 0x428a63-0x428a72
{
    if u32[records + index * 0x114 + 0x110] == 0     # previous pointer 0: the head of the list in use ; 0x428a47-0x428a52
        used_head = records + index * 0x114     # the last such record wins ; 0x428a54-0x428a5c
    end
    index = index + 1                                            ; 0x428a62
}
# index is now the first record whose type is 0 (or 1000 when all are in use)
u32[0x4bf914] free_head = records + index * 0x114                ; 0x428a74-0x428a7c
while index < 1000 (signed)     # tested before the first pass at 0x428a82 and at the loop end ; 0x428a82-0x428a87, 0x428aba-0x428abf
{
    u32[records + index * 0x114 + 0x10c] = records + 0x114 + index * 0x114     # next = the following record (for record 999 this is the end of the array, set to 0 below) ; 0x428a89-0x428a9a
    u32[records + index * 0x114 + 0x110] = records - 0x114 + index * 0x114     # previous = the record before ; 0x428aa1-0x428ab2
    index = index + 1                                            ; 0x428ab9
}
u32[free_head + 0x110] = 0     # the first free record has no previous ; 0x428ac1-0x428ac8
u32[0x521e3e + 0x43618] = 0     # record 999 + 0x10c: the last record has no next ; 0x428ace-0x428ad0
frame pop ebx; ret                                               ; 0x428ad6-0x428ad7
```
