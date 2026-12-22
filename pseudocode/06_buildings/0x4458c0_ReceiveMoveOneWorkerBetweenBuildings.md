# 0x4458c0 ReceiveMoveOneWorkerBetweenBuildings
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4458c0 |
| Name | ReceiveMoveOneWorkerBetweenBuildings |
| Range | 0x4458c0-0x44597f 191 sha256:17c4562d225e98ec9405e59063e558156b2931e40c20318ca9e094b2303299d7 |
| System | 6 |
| File | 06_buildings/0x4458c0_ReceiveMoveOneWorkerBetweenBuildings.md |
| Status | written |
| Build order | 3 |
| Tracker | 1507;121 |
| Rules | B12 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 29 record) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x4979a4:ptr building table name string (40-byte records, + 0); command + 0x10 (u16 player number), + 0x12 (u16 territory number), + 0x14 (u16 number of the source building), + 0x16 (u16 number of the target building); territory + 0 (name), + 0x20 (i8 owner); building + 4 (i8 type) |
| Writes | none (0x4284af writes; the log lines go to the debug log) |
| Random | none |
| Calls | 0x445487 BuildingFindByNumber; 0x44540c CommandFailureDebugLineWrite; 0x4284af MoveOneWorkerBetweenBuildingsApply; 0x461e8c; 0x430287 DebugLogMessageWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | buildings.csv |
| Tests |  |

## What it does

Receives command 29, moving one worker (spec B12): it finds both buildings by their numbers (0x445487) and moves one worker between them in the command's territory (0x4284af). When either building is missing, or the territory's owner is not the command's player, it only writes a line to the debug log (0x44540c) and moves nothing; when the move fails it writes 'Failed NetReassign Labor between <source type> and <target type> in <territory>' to the debug log (0x430287).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x104; push ebx; push esi; push edi ; 0x4458c0-0x4458cb
ptr command = argument 1     # command 29 record              ; 0x4458cc
ptr territory = 0x4f241e + zx16(u16[command + 0x12]) * 0x6ce     # territory record of the command's territory number; product signed, lower 32 bits kept ; 0x4458cf-0x4458d9
ptr from_building = call 0x445487(zx16(u16[command + 0x14]))     # building record by its number; 0 (and a log line) when there is none ; 0x4458df-0x4458e9
ptr to_building = call 0x445487(zx16(u16[command + 0x16]))     # local_0x4 ; 0x4458eb-0x4458f5
if from_building == 0 or to_building == 0                    ; 0x4458f8-0x445900
{
    call 0x44540c(0x48035c "NULL building in NetReassignLabor", command)     # writes the text and the command's fields to the debug log ; 0x445902-0x445908
    go to done                                               ; 0x44590d
}
if sx8(i8[territory + 0x20]) != zx16(u16[command + 0x10])     # the territory's owner is not the command's player ; 0x44590f-0x445919
{
    call 0x44540c(0x48037e "Owner mismatch in NetReassignLabor", command) ; 0x44591b-0x445921
    go to done                                               ; 0x445926
}
if MoveOneWorkerBetweenBuildingsApply 0x4284af(territory, from_building, to_building) == 0     # the move failed (the automatic assignment has run) ; 0x445928-0x445934
{
    # u8 message[260] at local_0x104 (ebp - 0x104)
    call 0x461e8c(address of message, 0x4803a1 "Failed NetReassign Labor between %s and %s in %s", u32[0x4979a4 + sx8(i8[from_building + 4]) * 40] name of the source building's type, u32[0x4979a4 + sx8(i8[to_building + 4]) * 40] name of the target building's type, territory name (territory + 0))     # sprintf; cdecl, the caller removes 0x14 bytes ; 0x445936-0x445967
    DebugLogMessageWrite 0x430287(address of message)     # writes the line to the debug log ; 0x44596a-0x445971
}
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x445976-0x44597c
```
