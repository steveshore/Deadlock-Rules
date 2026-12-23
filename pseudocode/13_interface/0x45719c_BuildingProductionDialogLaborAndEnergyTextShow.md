# 0x45719c BuildingProductionDialogLaborAndEnergyTextShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45719c |
| Name | BuildingProductionDialogLaborAndEnergyTextShow |
| Range | 0x45719c-0x457318 380 sha256:199068aeb93e2b12aa71b188e73a297b396cbee0b177089b9b0dc86d03e28832 |
| System | 13 |
| File | 13_interface/0x45719c_BuildingProductionDialogLaborAndEnergyTextShow.md |
| Status | written |
| Build order | 1 |
| Tracker | 1925 |
| Rules |  |
| Arguments | stdcall ret 8; building:ptr@[ebp+8] (building record); dialog:ptr@[ebp+0xc] (Building Production, 12500 or 12600) |
| Returns | none (eax is left holding the result of SetDlgItemTextA) |
| Reads | 0x4f243e:i8 territory owner (territory records of 0x6ce bytes from 0x4f241e, + 0x20); 0x4dd920:i32 local player; 0x4d1d14:u32 developer see-all switch; 0x57e9d0:u32 running bit of the dialog (0 shut down); 0x4979b0:i8 building table + 0xc energy upkeep, low byte (0x4979a4 + 40 x type); 0x4aef90:ptr minister identifiers (6 text pointers, DEFENSE_MIN to LABOR_MIN); 0x4a120c:ptr text of labor and energy with "(when completed)"; 0x4a1210:ptr text of labor and energy; 0x4a1214:ptr text of labor and energy with "(when completed)" and "Run By"; 0x4a1218:ptr text of labor and energy with "Run By"; building + 4 (i8 type), + 8 (i16 territory number), + 0xe (i8 minister), + 0x14 (u16 labor left), + 0x18 (i8 workers) |
| Writes | none (the 256-byte text is a local buffer) |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding; 0x461e8c; 0x465a55 |
| Called by | 0x457318 BuildingProductionDialogCommand; 0x4578e6 BuildingProductionDialogInitialize |
| Data | buildings.csv; dialogs.json; strings.json#tables.string_pointers; strings.json#tables.pointer_tables |
| Tests |  |

## What it does

Fills text 10 of the Building Production dialog with "Labor Assigned: workers/worker limit" and "Energy Use: upkeep", adding "(when completed)" while the building has labor left and its type has an upkeep; the limit shows as 0 while Shut Down is ticked. For a building in another colony's territory with the developer see-all switch on, it adds "Run By: <minister>" and always shows the real worker limit.

## How it is used

Called by the dialog's initialization (0x457a01) and again by its Shut Down command (0x457806) after the running bit 0x57e9d0 changes.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx     # the 256-byte text buffer at [ebp-0x100] ; 0x45719c-0x4571a5
ptr building = argument 1 ; 0x4571a6
i32 owner = sx8(i8[0x4f243e + sx16(i16[building + 8]) * 0x6ce])     # the owner (territory records from 0x4f241e, + 0x20) of the building's territory ; 0x4571a9-0x4571b3
# sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40]) is the energy upkeep: building table + 0xc, energy upkeep, low byte, by building type; the code reads it again at each use
# in the texts below <tab> and <new line> stand for those characters
if owner == u32[0x4dd920] local_player or u32[0x4d1d14] see_all_switch == 0 ; 0x4571bb-0x4571ca
    if u16[building + 0x14] != 0 and sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40]) != 0     # labor left, and the type uses energy ; 0x4571d0-0x4571e6
        i32 energy_use = sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40]) ; 0x4571e8-0x4571f7
        if u32[0x57e9d0] running_bit != 0 ; 0x4571f8-0x4571ff
            i32 worker_limit = WorkerLimitOfBuilding 0x4280c8(building) ; 0x457201-0x457207
        else
            worker_limit = 0     # Shut Down is ticked ; 0x457209
        end
        call 0x461e8c(address of text, u32[0x4a120c] "Labor Assigned<tab>: %d/%d<new line>Energy Use<tab>: %d<new line>   (when completed)", sx8(i8[building + 0x18]) workers, worker_limit, energy_use)     # C runtime sprintf; cdecl, the caller removes the arguments ; 0x45720b-0x457226
    else
        energy_use = sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40]) ; 0x45722b-0x45723a
        if u32[0x57e9d0] running_bit != 0 ; 0x45723b-0x457242
            worker_limit = WorkerLimitOfBuilding 0x4280c8(building) ; 0x457244-0x45724a
        else
            worker_limit = 0     # Shut Down is ticked ; 0x45724c
        end
        call 0x461e8c(address of text, u32[0x4a1210] "Labor Assigned<tab>: %d/%d<new line>Energy Use<tab>: %d", sx8(i8[building + 0x18]) workers, worker_limit, energy_use)     # C runtime sprintf ; 0x45724e-0x457269
    end
else
    # a building of another colony with the developer see-all switch on: the minister's name is added and the running bit is not looked at
    if u16[building + 0x14] != 0 and sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40]) != 0 ; 0x45726e-0x457284
        ptr minister_name = u32[0x4aef90 + sx8(i8[building + 0xe]) * 4]     # by minister 0 to 5, no range check ; 0x457286-0x45728a
        energy_use = sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40]) ; 0x457291-0x4572a0
        worker_limit = WorkerLimitOfBuilding 0x4280c8(building) ; 0x4572a1-0x4572a7
        call 0x461e8c(address of text, u32[0x4a1214] "Labor Assigned<tab>: %d/%d<new line>Energy Use<tab>: %d<new line>   (when completed)<new line>Run By<tab>: %s", sx8(i8[building + 0x18]) workers, worker_limit, energy_use, minister_name)     # C runtime sprintf ; 0x4572a8-0x4572c2
    else
        minister_name = u32[0x4aef90 + sx8(i8[building + 0xe]) * 4]     # by minister 0 to 5, no range check ; 0x4572c4-0x4572c8
        energy_use = sx8(i8[0x4979b0 + sx8(i8[building + 4]) * 40]) ; 0x4572cf-0x4572de
        worker_limit = WorkerLimitOfBuilding 0x4280c8(building) ; 0x4572df-0x4572e5
        call 0x461e8c(address of text, u32[0x4a1218] "Labor Assigned<tab>: %d/%d<new line>Energy Use<tab>: %d<new line>Run By<tab>: %s", sx8(i8[building + 0x18]) workers, worker_limit, energy_use, minister_name)     # C runtime sprintf ; 0x4572e6-0x4572fd
    end
end
SetDlgItemTextA 0x465a55(argument 2 dialog, 10, address of text)     # text 10 ; 0x457300-0x45730c
frame pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x457311-0x457315
```
