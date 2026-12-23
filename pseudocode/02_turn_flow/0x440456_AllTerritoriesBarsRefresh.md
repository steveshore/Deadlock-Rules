# 0x440456 AllTerritoriesBarsRefresh
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x440456 |
| Name | AllTerritoriesBarsRefresh |
| Range | 0x440456-0x4404a9 83 sha256:b4adef818ef91c8b12d5fb9285433c11427ea18208f49fc7f66eac5797116e02 |
| System | 2 |
| File | 02_turn_flow/0x440456_AllTerritoriesBarsRefresh.md |
| Status | written |
| Build order | 3 |
| Tracker | 1369;198;214;237 |
| Rules | F23.1 |
| Arguments | none |
| Returns | none |
| Reads | 0x4f2aec:territory 1 record, the loop start; 0x4f241e+0x3a:i32 stockpiles of resources 1 to 10 at + 0x3a + 4 x resource, territory records of 0x6ce bytes; 0x47fb68:i16 territory count |
| Writes | 0x4f241e+0x3a:i32 stockpiles, cut to 10,000 |
| Random | none |
| Calls | 0x4281d3 TerritoryWorkersAssignAutomatically; 0x43ff3c AllBuildingsBarKindsRebuild |
| Called by | 0x4404a9 EconomyStepOfTurn; 0x441fd2 TerritoriesRefreshAtEndOfTurn; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

The bar refresh (spec F23.1 .185889). For every territory from 1 to the territory count (u16 0x47fb68), it runs the automatic worker assignment (0x4281d3, B13; colonists at home stay there) and cuts each stockpile of resources 1 to 10 (Food to Art; i32 at territory + 0x3a + 4 x resource) to at most 10,000. The comparison is signed, and resource 0 (Money) is not touched. Then it rebuilds the bar kinds of every building in a territory with an owner (AllBuildingsBarKindsRebuild 0x43ff3c).

Territory records start at 0x4f241e and are 0x6ce (1,742) bytes long; territory 0 is skipped. The loop runs on a record pointer and stops after the record of the last territory (unsigned compare).

## How it is used

Called four times a turn: by the turn loop at step "1" (0x443265, before orders) and step "19" (0x4433b7, after unit upkeep), by the economy step as its pass L-16 (0x440652), and by the territory refresh of step "21" (0x441fd2, F23.4).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                          ; 0x440456-0x440459
ptr territory = 0x4f2aec          # territory 1 record          ; 0x44045a
go to loop_test                                                 ; 0x44045f
loop: call 0x4281d3(territory)    # automatic worker assignment (B13); colonists at home stay there ; 0x440461-0x440462
i32 resource = 1                                                ; 0x440467
resource_loop: if i32[territory + 0x3a + resource * 4] > 10000 (signed)   # stockpile of the resource ; 0x44046c-0x440474
    i32[territory + 0x3a + resource * 4] = 10000                ; 0x440476
end
resource = resource + 1                                         ; 0x44047e
if resource < 11 (signed), go to resource_loop                  ; 0x44047f-0x440482
territory = territory + 0x6ce                                   ; 0x440484
loop_test: if territory <= 0x4f241e + sx16(i16[0x47fb68]) territory_count * 0x6ce (unsigned), go to loop ; 0x44048a-0x44049f
call 0x43ff3c()                   # AllBuildingsBarKindsRebuild ; 0x4404a1
frame pop ebx; pop ebp; ret                                     ; 0x4404a6-0x4404a8
```
