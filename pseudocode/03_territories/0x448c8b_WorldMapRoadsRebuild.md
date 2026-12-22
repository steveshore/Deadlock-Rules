# 0x448c8b WorldMapRoadsRebuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448c8b |
| Name | WorldMapRoadsRebuild |
| Range | 0x448c8b-0x448cc1 54 sha256:36eccbd53c3ce203b579fc407b37bbbe98c049bc0c37a8112bc0ac07b1b9c706 |
| System | 3 |
| File | 03_territories/0x448c8b_WorldMapRoadsRebuild.md |
| Status | written |
| Build order | 3 |
| Tracker | 1614 |
| Rules | W4; F23.4 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each; the address is used as a number for the loop end); 0x4f2aec:territory record 1, the loop start (the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | 0x448c4e WorldMapRoadLinksClear; 0x448b32 WorldMapRoadsToNeighborTerritoriesBuild |
| Called by | 0x441fd2 TerritoriesRefreshAtEndOfTurn |
| Data | none |
| Tests |  |

## What it does

Rebuilds the world-map roads, which are for display only (W4): clears every world cell's road links (WorldMapRoadLinksClear 0x448c4e), then lays the roads from each territory 1 to the territory count to its neighbors (WorldMapRoadsToNeighborTerritoriesBuild 0x448b32).

## How it is used

Called in step 7 of every turn by the territory refresh 0x441fd2 (F23.4), also when a save is loaded (argument 1 of 0x441fd2). World creation 0x43c170 does the same two steps itself without this routine.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x448c8b-0x448c8e
WorldMapRoadLinksClear 0x448c4e()     # road links of every world cell to 0 ; 0x448c8f
ptr territory = 0x4f2aec     # territory record 1 (records 0x4f241e + 0x6ce x number) ; 0x448c94
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # jumps to this test first; through the record of the last territory (territory count); product signed, lower 32 bits kept ; 0x448c99, 0x448ca7-0x448cbc
{
    WorldMapRoadsToNeighborTerritoriesBuild 0x448b32(territory)     # stdcall ret 4 ; 0x448c9b-0x448c9c
    territory = territory + 0x6ce                                ; 0x448ca1
}
frame pop ebx; pop ebp; ret                                      ; 0x448cbe-0x448cc0
```
