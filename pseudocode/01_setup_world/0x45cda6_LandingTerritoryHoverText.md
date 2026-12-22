# 0x45cda6 LandingTerritoryHoverText
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45cda6 |
| Name | LandingTerritoryHoverText |
| Range | 0x45cda6-0x45ce93 237 sha256:af185615b0026876f4766aa52c09688bec14d2595acbefd66ba399fd44a2d53a |
| System | 1 |
| File | 01_setup_world/0x45cda6_LandingTerritoryHoverText.md |
| Status | written |
| Build order | 1 |
| Tracker | 2014 |
| Rules | F29.1 |
| Arguments | stdcall ret 4; point:ptr@[ebp+8] (the cursor point 0x4bf6f0 that the balloon help text 0x4261de passes on; not read) |
| Returns | ptr@eax the hover text buffer 0x57f3e0; 0 when the landing stage is not running (0x4af2ac is 0) or the cursor is over no territory of the picker map |
| Reads | 0x4af2ac:u32 landing stage running (set to 1 by 0x45cd1c); 0x4f241e:ptr territory records, 0x6ce bytes each: territory + 0 (text territory name), + 0x1c (u8 flags, bit 0x4 barred for landing), + 0x20 (i8 owner, -1 none), + 0x21 (i8 terrain, 0 ocean); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name texts (7, by race); 0x4a1084:ptr terrain name texts (5, by terrain); 0x4a14d8:ptr text "Can't Land: Ocean Territory"; 0x4a14dc:ptr text "Can't Land: Adjacent to enemy colony."; 0x4a14e0:ptr text "We may land here."; 0x4a14e4:ptr text "Can't Land: Owned by %s"; 0x4a14e8:ptr hover text format (the territory name, Terrain Type and the terrain name, the building sites, the adjacent land territories, then the status line; strings.json string_pointers) |
| Writes | 0x57f3e0:u8 hover text buffer (written by sprintf 0x461e8c) |
| Random | none |
| Calls | 0x45f05b TerritoryPickerMapTerritoryUnderCursor; 0x461e8c; 0x41f462 ContinentLandingValuesCompute; 0x41f40a TerritoryLandNeighborsCount; 0x41f3e0 TerritoryBuildingSitesCount |
| Called by | 0x4261de BalloonHelpTextAtPoint |
| Data | strings.json#tables.string_pointers |
| Tests |  |

## What it does

While the landing stage runs, gives the balloon text for the territory under the cursor on the landing map (0x45f05b): its name, terrain name, building sites (0x41f3e0) and land neighbors (0x41f40a), then a status line: "Can't Land: Owned by (race)" when a colony owns it, else "Can't Land: Ocean Territory" for ocean, else "Can't Land: Adjacent to enemy colony." when barred (flag +0x1c bit 0x4), else "We may land here."

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40; push ebx         ; 0x45cda6-0x45cdac
# argument 1 (the cursor point 0x4bf6f0 passed on by the balloon help text 0x4261de) is never read
if u32[0x4af2ac] == 0, return 0     # landing stage not running ; 0x45cdad-0x45cdb4
i32 territory_number = TerritoryPickerMapTerritoryUnderCursor 0x45f05b()     # territory under the cursor in the picker map window, 0 when outside ; 0x45cdba
if territory_number == 0, return 0                               ; 0x45cdbf-0x45cdc1
ptr territory = 0x4f241e + territory_number * 0x6ce     # territory records, 0x6ce bytes each; signed product, lower 32 bits kept ; 0x45cdc7-0x45cdcd
# status: the local text buffer at [ebp-0x40], 64 bytes
if sx8(i8[territory + 0x20]) + 1 == 0     # owner -1: unowned ; 0x45cdd3-0x45cdd8
{
    if u8[territory + 0x21] == 0     # terrain 0: ocean          ; 0x45cdda-0x45cdde
    {
        call 0x461e8c(status, u32[0x4a14d8])     # sprintf "Can't Land: Ocean Territory" ; 0x45cde0-0x45cdf2
    }
    else if (u8[territory + 0x1c] & 4) != 0     # barred for landing ; 0x45cdf4-0x45cdf8
    {
        call 0x461e8c(status, u32[0x4a14dc])     # sprintf "Can't Land: Adjacent to enemy colony." ; 0x45cdfa-0x45ce0c
    }
    else
    {
        call 0x461e8c(status, u32[0x4a14e0])     # sprintf "We may land here." ; 0x45ce0e-0x45ce20
    }
}
else
{
    i32 race = sx8(i8[0x4ed50e + sx8(i8[territory + 0x20]) * 0x25e])     # owner's race: player records 0x4ed50c (0x25e bytes each) + 2; index x 0x12f x 2, signed product, lower 32 bits kept ; 0x45ce22-0x45ce2c
    call 0x461e8c(status, u32[0x4a14e4], u32[0x4a1068 + race * 4])     # sprintf "Can't Land: Owned by %s" with the race name ; 0x45ce34-0x45ce4a
}
ContinentLandingValuesCompute 0x41f462()     # result not used    ; 0x45ce4d
i32 land_neighbors = TerritoryLandNeighborsCount 0x41f40a(territory)     ; 0x45ce52-0x45ce57
i32 building_sites = TerritoryBuildingSitesCount 0x41f3e0(territory)     ; 0x45ce5c-0x45ce5e
call 0x461e8c(0x57f3e0, u32[0x4a14e8], territory, u32[0x4a1084 + sx8(i8[territory + 0x21]) * 4], building_sites, land_neighbors, status)     # sprintf into the hover text buffer 0x57f3e0: "%s\nTerrain Type: %s\n\n%d building sites\n%d adjacent land territories\n\n%s\n" with the territory name (record + 0), the terrain name, the counts and the status line; status is pushed first, at 0x45ce52-0x45ce55, before the two counts are worked out ; 0x45ce63-0x45ce80
return 0x57f3e0     # the hover text                             ; 0x45ce83-0x45ce88
frame pop ebx; mov esp, ebp; pop ebp; ret 4     # the two early returns give 0 (0x45ce8a) ; 0x45ce8a-0x45ce90
```
