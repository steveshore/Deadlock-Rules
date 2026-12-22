# 0x445cf5 ReceiveBuildingSettings
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445cf5 |
| Name | ReceiveBuildingSettings |
| Range | 0x445cf5-0x445d30 59 sha256:99d140e7fc4192bfa157e685646b6865a434c69d4e349d4441bfabf84ed527d6 |
| System | 6 |
| File | 06_buildings/0x445cf5_ReceiveBuildingSettings.md |
| Status | written |
| Build order | 3 |
| Tracker | 1519;119 |
| Rules | B5; B15 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 26 record) |
| Returns | none (eax is left as its last callee left it) |
| Reads | command + 0x12 (u16 building identifier), + 0x14 (u16 flags value), + 0x16 (u16 launch ocean territory number) |
| Writes | none (0x428525 writes) |
| Random | none |
| Calls | 0x445487 BuildingFindByNumber; 0x428525 BuildingSettingsApply; 0x44540c CommandFailureDebugLineWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 26, building settings (spec B5, B15): it finds the building by its identifier (0x445487) and writes the sent flags 16-bit value and launch ocean with 0x428525, which then re-runs the territory's automatic assignment. With no such building it writes 'Null Building in NetBuildingFlags' to DEBUG.TXT (0x44540c).

## How it is used

Its only caller is the command receiver 0x44717a (command 26). The command is sent by 0x445d30.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x445cf5-0x445cfa
ptr command = argument 1     # command 26 record                 ; 0x445cfb
u32 building_identifier = zx16(u16[command + 0x12])              ; 0x445cfe
u32 flags = zx16(u16[command + 0x14])     # the building's whole flags 16-bit value ; 0x445d02
u32 launch_ocean = zx16(u16[command + 0x16])     # launch ocean territory number ; 0x445d06
ptr building = call 0x445487(building_identifier)     # building record with this identifier; 0 (and a DEBUG.TXT line) when none has it ; 0x445d0a-0x445d0b
if building != 0                                                 ; 0x445d10-0x445d12
    BuildingSettingsApply 0x428525(building, flags, launch_ocean) ; 0x445d14-0x445d1c
else
    call 0x44540c(0x48044e, command)     # DEBUG.TXT line 'Null Building in NetBuildingFlags' with the record's fields ; 0x445d1e-0x445d24
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x445d29-0x445d2d
```
