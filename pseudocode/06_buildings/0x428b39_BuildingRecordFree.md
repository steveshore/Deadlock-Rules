# 0x428b39 BuildingRecordFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428b39 |
| Name | BuildingRecordFree |
| Range | 0x428b39-0x428bea 177 sha256:e858d4beae3d8939c4c844b22f08e32782b34fca4b3c264849a0c674122cdccb |
| System | 6 |
| File | 06_buildings/0x428b39_BuildingRecordFree.md |
| Status | written |
| Build order | 2 |
| Tracker | 915 |
| Rules |  + G12 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record to free) |
| Returns | none (eax is left holding the old free-list head, or as 0x430287 left it) |
| Reads | 0x4bf918:ptr head of the list of building records in use; 0x4bf914:ptr head of the free list of building records (the address is also used as a number); record + 0x10c (ptr next), + 0x110 (ptr previous) |
| Writes | 0x4bf918:ptr head of the list in use (when the building was the head); 0x4bf914:ptr head of the free list (the building); the building's 0x114-byte record (all 0, then + 0x10c next = old free head, + 0x110 previous = 0); previous record + 0x10c, next record + 0x110 (unlinked); old free head + 0x110 (previous = the building) |
| Random | none |
| Calls | 0x45f34c; 0x430287 DebugLogMessageWrite |
| Called by | 0x428c4a BuildingOnSquareRemove; 0x429329 BuildingStart |
| Data | none |
| Tests | T3-0x428b39-01 |

## What it does

Frees a building record (spec G12): when the record is in the list in use (from 0x4bf918, + 0x10c next), it is unlinked (+ 0x110 previous), the head moves on if it was the head, the whole 276-byte record is set to 0 and it is put at the head of the free list (0x4bf914). A record not in the list in use only writes "Freeing an invalid BUILDING." to DEBUG.TXT (0x430287).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x428b39-0x428b3d
ptr building = argument 1                                    ; 0x428b3e
ptr free_head = 0x4bf914     # address of the free-list head ; 0x428b41
ptr record = u32[0x4bf918] used_head                         ; 0x428b46
while record != 0     # tested first at 0x428b4b, then at 0x428bd2 ; 0x428b4b-0x428b4d, 0x428bd2-0x428bd4
{
    if building == record                                    ; 0x428b53-0x428b55
    {
        # take the record out of the used list (+0x10c next, +0x110 previous)
        if u32[building + 0x110] != 0                        ; 0x428b57-0x428b5e
        {
            u32[u32[building + 0x110] + 0x10c] = u32[building + 0x10c]     # previous.next = next ; 0x428b60-0x428b6c
        }
        if u32[building + 0x10c] != 0                        ; 0x428b72-0x428b79
        {
            u32[u32[building + 0x10c] + 0x110] = u32[building + 0x110]     # next.previous = previous ; 0x428b7b-0x428b87
        }
        if building == u32[0x4bf918]                         ; 0x428b8d-0x428b93
        {
            u32[0x4bf918] used_head = u32[building + 0x10c]  ; 0x428b95-0x428b9b
        }
        call 0x45f34c(building, 0, 0x114)     # memset: the whole 276-byte record to 0; cdecl ; 0x428ba0-0x428bad
        # put the record at the head of the free list
        u32[building + 0x10c] = u32[free_head]     # next = old free head ; 0x428bb0-0x428bb2
        u32[building + 0x110] = 0     # previous = none     ; 0x428bb8-0x428bba
        u32[u32[free_head] + 0x110] = building     # old free head.previous = record (the free list is never empty, spec G12) ; 0x428bc0-0x428bc2
        u32[free_head] = building     # u32[0x4bf914] free head ; 0x428bc8
        return     # eax is left holding the old free head ; 0x428bca
    }
    record = u32[record + 0x10c]                             ; 0x428bcc
}
DebugLogMessageWrite 0x430287(0x4784b8 "Freeing an invalid BUILDING.")     # DEBUG.TXT line: the record is not in the used list ; 0x428bda-0x428bdf
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x428be4-0x428be7
```
