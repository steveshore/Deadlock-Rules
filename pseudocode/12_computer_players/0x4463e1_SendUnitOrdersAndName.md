# 0x4463e1 SendUnitOrdersAndName
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4463e1 |
| Name | SendUnitOrdersAndName |
| Range | 0x4463e1-0x446463 130 sha256:da6c5823d8879b27c30bb44d42c5f48538472a9e0bf5f01664c8a28359c98b92 |
| System | 12 |
| File | 12_computer_players/0x4463e1_SendUnitOrdersAndName.md |
| Status | written |
| Build order | 23 |
| Tracker | 1547 |
| Rules | F33.16; U10 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (unit record, its orders already written); send_name:u32@[ebp+0xc] (not 0: the unit's name is sent too) |
| Returns | none (eax is left as the last sender left it) |
| Reads | unit+0:u16 unit number; unit+0x8:i8 owner; unit+0x24:i8 battle order; unit+0x25:i8 mission; unit+0x26:i8 retreat %; unit+0x36:i16 task force; unit+0xb: name text (its address is passed) |
| Writes | none |
| Random | none |
| Calls | 0x446945 SendCommand; 0x4469f6 SendCommandWithText |
| Called by | 0x413ee2 ComputerPlayerUnitMissionsAssign; 0x41cf76 ComputerTaskForceMembersMissionSet; 0x41eaf4 ComputerTaskForceOwnSeasAction; 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet; 0x450af4 ComputerTaskForceAttackMembersOrdersSetAndCount; 0x456535 UnitOrdersDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sends a unit's orders to the other machines: four commands 17 from the unit's owner for its unit number, fields 0 battle order (+0x24), 1 mission (+0x25), 2 retreat % (+0x26) and 3 task force (+0x36), through 0x446945 (which sends only in a network game), and, when asked, command 18 with the unit's name text (+0xb) through SendCommandWithText 0x4469f6. It changes nothing on this machine: the caller has already written the fields.

## How it is used

Called after a unit's orders change: by the computer players' routines 0x413ee2 (unit missions), 0x41cf76 and 0x41eaf4, and by 0x450634, 0x450af4 and 0x456535 (only 0x456535's call at 0x456688 sends the name); the other machines apply them through ReceiveUnitOrderField 0x446356 and ReceiveUnitName 0x4463b1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x4463e1-0x4463e4
ptr unit = argument 1     # unit record ; 0x4463e5
SendCommand 0x446945(sx8(i8[unit + 8]), 0x11, zx16(u16[unit + 0]), 0, sx8(i8[unit + 0x24]))     # command 17 from the unit's owner for unit number + 0: field 0, the battle order ; 0x4463e8-0x4463fa
SendCommand 0x446945(sx8(i8[unit + 8]), 0x11, zx16(u16[unit + 0]), 1, sx8(i8[unit + 0x25]))     # command 17 field 1, the mission ; 0x4463ff-0x446411
SendCommand 0x446945(sx8(i8[unit + 8]), 0x11, zx16(u16[unit + 0]), 2, sx8(i8[unit + 0x26]))     # command 17 field 2, the retreat % ; 0x446416-0x446428
SendCommand 0x446945(sx8(i8[unit + 8]), 0x11, zx16(u16[unit + 0]), 3, sx16(i16[unit + 0x36]))     # command 17 field 3, the task force ; 0x44642d-0x44643f
if argument 2 != 0     # send the name too ; 0x446444-0x446448
    SendCommandWithText 0x4469f6(sx8(i8[unit + 8]), 0x12, zx16(u16[unit + 0]), unit + 0xb)     # command 18, the unit's name text (+ 0xb) ; 0x44644a-0x446459
frame pop ebx; pop ebp; ret 8                                   ; 0x44645e-0x446460
```
