# 0x42984c UnitQueueCloseGaps
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42984c |
| Name | UnitQueueCloseGaps |
| Range | 0x42984c-0x4298d5 137 sha256:a6db332afe230710fad3396345aded0ac2d953f6c45f6984d880990fd16433e8 |
| System | 6 |
| File | 06_buildings/0x42984c_UnitQueueCloseGaps.md |
| Status | written |
| Build order | 0 |
| Tracker | 937 |
| Rules | B8 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record with a unit queue) |
| Returns | none (eax is left as the last step left it) |
| Reads | building + 0x23 (4 x u8 queued unit types, 0 = empty place), + 0x28 (4 x u16 labor-left value per place), + 0x5c (4 x 44-byte gathered-materials records) |
| Writes | building + 0x23 to + 0x26 (u8 unit types), + 0x28 to + 0x2e (u16 labor-left values), + 0x5c to + 0x10b (4 x 44-byte gathered-materials records); the last place (+ 0x26, + 0x2e, + 0xe0) is cleared each time a gap is closed |
| Random | none |
| Calls | 0x45f2dc; 0x45f34c |
| Called by | 0x4297cc UnitQueueRemoveUnit; 0x4298d5 UnitQueueBuildUnits |
| Data | none |
| Tests |  |

## What it does

Closes the gaps in a building's unit queue of 4 places (spec B8): each empty place (type byte 0) takes the type, labor-left 16-bit value and 44-byte materials record of every place behind it, one place up, and the last place is cleared. The scan of the 4 places is run 4 times, so a run of empty places closes up too.

## How it is used

Called by the queue remove 0x4297cc after it empties a place, and by 0x4298d5.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x42984c-0x429852
ptr building = argument 1                                    ; 0x429853
i32 pass = 0     # local_0x4                                 ; 0x429856-0x429858
while pass < 4 (signed)     # 4 passes, so that runs of empty places close up too; tested at the end of each pass; the first test would always pass ; 0x4298c7-0x4298cb
{
    i32 place = 0                                            ; 0x42985b
    while place < 4 (signed)     # tested at the end of each pass; the first test would always pass ; 0x4298bf-0x4298c2
    {
        if u8[building + 0x23 + place] == 0     # queue place holds no unit type ; 0x42985d-0x429862
        {
            i32 from = place                                 ; 0x429864
            while from < 3 (signed)     # tested first at 0x429866, then at 0x42989c ; 0x429866-0x429869, 0x42989c-0x42989f
            {
                u8[building + 0x23 + from] = u8[building + 0x24 + from]     # unit type of the place behind ; 0x42986b-0x42986f
                u16[building + 0x28 + from * 2] = u16[building + 0x2a + from * 2]     # labor-left 16-bit value of the place behind ; 0x429873-0x429878
                call 0x45f2dc(building + 0x5c + from * 0x2c, building + 0x88 + from * 0x2c, 0x2c)     # memcpy (destination, source, 44 bytes): gathered-materials record of the place behind; cdecl ; 0x42987d-0x429898
                from = from + 1                              ; 0x42989b
            }
            u8[building + 0x26] = 0     # last place: no unit type ; 0x4298a1
            u16[building + 0x2e] = 0     # last place: labor-left 16-bit value ; 0x4298a5
            call 0x45f34c(building + 0xe0, 0, 0x2c)     # memset: last place's 44-byte gathered-materials record to 0; cdecl ; 0x4298ab-0x4298bb
        }
        place = place + 1                                    ; 0x4298be
    }
    pass = pass + 1                                          ; 0x4298c4
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4     ; 0x4298cd-0x4298d2
```
