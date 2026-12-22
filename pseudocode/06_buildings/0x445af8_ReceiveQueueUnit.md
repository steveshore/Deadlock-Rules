# 0x445af8 ReceiveQueueUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445af8 |
| Name | ReceiveQueueUnit |
| Range | 0x445af8-0x445b6b 115 sha256:1330a4500deadd288215b6ad25e58c1c2556fc03a814c804a361408db8c1ae54 |
| System | 6 |
| File | 06_buildings/0x445af8_ReceiveQueueUnit.md |
| Status | written |
| Build order | 13 |
| Tracker | 1513;116 |
| Rules | B8 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 23 record) |
| Returns | none (eax is left as its last callee left it) |
| Reads | 0x4ed50c:player records (0x25e bytes each, player n at 0x4ed50c + n x 0x25e; the address is used as a number); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); command + 0x10 (u16 player number), + 0x12 (u16 building identifier), + 0x14 (u16 unit type), + 0x16 (u16 territory number) |
| Writes | none (0x429696 writes) |
| Random | none |
| Calls | 0x445487 BuildingFindByNumber; 0x44540c CommandFailureDebugLineWrite; 0x429696 UnitQueueAddUnit |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 23, queuing a unit (spec B8): it finds the building by its identifier (0x445487), takes the player record of the sender's player number and the territory record of the territory number, and queues the unit type there with 0x429696. With no such building it writes 'NULL building in NetBuildCommand' to DEBUG.TXT (0x44540c); when the queuing fails (a result with any of bits 0xf001, which -1 also has) it writes 'Illegal Queue Unit Sent!'.

## How it is used

Its only caller is the command receiver 0x44717a (command 23). The command is sent by 0x445b6b.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi     # push ecx makes the local at [ebp-4] ; 0x445af8-0x445afe
ptr command = argument 1     # command 23 record                 ; 0x445aff
ptr building = call 0x445487(zx16(u16[command + 0x12]))     # building record with this identifier; 0 (and a DEBUG.TXT line) when none has it ; 0x445b02-0x445b0c
ptr player = 0x4ed50c + zx16(u16[command + 0x10]) * 0x25e     # player records of 0x25e bytes: the sender's colony ; 0x445b0e-0x445b18
ptr territory = 0x4f241e + zx16(u16[command + 0x16]) * 0x6ce     # territory records of 0x6ce bytes; kept at [ebp-4] ; 0x445b1e-0x445b2e
if building == 0                                                 ; 0x445b31-0x445b33
    call 0x44540c(0x4803d2, command)     # DEBUG.TXT line 'NULL building in NetBuildCommand' with the record's fields ; 0x445b35-0x445b40
else
    i32 result = call 0x429696(territory, player, building, zx16(u16[command + 0x14]))     # queues the unit type; -1 or a payment failure bit when not queued ; 0x445b42-0x445b4c
    if (result & 0xf001) != 0                                    ; 0x445b51-0x445b56
        call 0x44540c(0x4803f3, command)     # DEBUG.TXT line 'Illegal Queue Unit Sent!' with the record's fields ; 0x445b58-0x445b5e
    end
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 4         ; 0x445b63-0x445b68
```
