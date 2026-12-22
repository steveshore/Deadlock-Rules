# 0x445bb1 ReceiveRemoveUnitFromQueue
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445bb1 |
| Name | ReceiveRemoveUnitFromQueue |
| Range | 0x445bb1-0x445c07 86 sha256:150a74fbc9887bad97950e4ec903352b12a05b804cf17db374a2540babcd9b4f |
| System | 6 |
| File | 06_buildings/0x445bb1_ReceiveRemoveUnitFromQueue.md |
| Status | written |
| Build order | 3 |
| Tracker | 1515;117 |
| Rules | B8 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 24 record) |
| Returns | none (eax is left as its last callee left it) |
| Reads | 0x4ed50c:player records (0x25e bytes each, player n at 0x4ed50c + n x 0x25e; the address is used as a number); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); command + 0x10 (u16 player number), + 0x12 (u16 building identifier), + 0x14 (u16 queue place 0 to 3), + 0x16 (u16 territory number) |
| Writes | none (0x4297cc writes) |
| Random | none |
| Calls | 0x445487 BuildingFindByNumber; 0x44540c CommandFailureDebugLineWrite; 0x4297cc UnitQueueRemoveUnit |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 24, removing a unit from a queue (spec B8): it finds the building by its identifier (0x445487), takes the player record of the sender's player number and the territory record of the territory number, and removes the unit in the given queue place with 0x4297cc. With no such building it writes 'NULL building in NetUnQueueUnit' to DEBUG.TXT (0x44540c).

## How it is used

Its only caller is the command receiver 0x44717a (command 24). The command is sent by 0x445c07.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x445bb1-0x445bb5
ptr command = argument 1     # command 24 record                 ; 0x445bb6
ptr building = call 0x445487(zx16(u16[command + 0x12]))     # building record with this identifier; 0 (and a DEBUG.TXT line) when none has it ; 0x445bb9-0x445bbe
ptr player = 0x4ed50c + zx16(u16[command + 0x10]) * 0x25e     # player records of 0x25e bytes: the sender's colony ; 0x445bc3-0x445bcd
ptr territory = 0x4f241e + zx16(u16[command + 0x16]) * 0x6ce     # territory records of 0x6ce bytes ; 0x445bd3-0x445bdd
if building == 0                                                 ; 0x445be3-0x445be5
    call 0x44540c(0x48040c, command)     # DEBUG.TXT line 'NULL building in NetUnQueueUnit' with the record's fields ; 0x445be7-0x445bf2
else
    UnitQueueRemoveUnit 0x4297cc(territory, player, building, zx16(u16[command + 0x14]))     # queue place 0 to 3 ; 0x445bf4-0x445bfc
end
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x445c01-0x445c04
```
