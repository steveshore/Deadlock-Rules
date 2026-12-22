# 0x44575c SendUnitDisband
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44575c |
| Name | SendUnitDisband |
| Range | 0x44575c-0x445782 38 sha256:adf3a479514c7220198bc075e6c1c46313db679e2035d621355c6c99871085a8 |
| System | 8 |
| File | 08_units_movement/0x44575c_SendUnitDisband.md |
| Status | written |
| Build order | 22 |
| Tracker | 1502 |
| Rules | F12.2 + U6 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record) |
| Returns | none (eax is left as 0x4227a4 left it) |
| Reads | unit + 0 (u16 unit number), + 8 (i8 owner) |
| Writes | none (0x4227a4 writes the unit and its territory) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x4227a4 UnitDisband |
| Called by | 0x41b903 WarMinisterIdleSeaTransportsDisband; 0x41c6c3 WarMinisterStackLimitWeakerUnitDisband; 0x41d65e ComputerTaskForceBoardingUnitJoinOrDisband; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x433690 SelectedUnitDisbandCommand |
| Data | none |
| Tests |  |

## What it does

Disbands a unit (spec U6, command 20): it sends command 20 with the owner and the unit number, the two last fields 0 (0x446945, which sends only in a network game), then disbands the unit on this machine with UnitDisband 0x4227a4. The receiver is ReceiveUnitDisband 0x44572c, which reads the unit number at command + 0x12.

## How it is used

Called by computer-player code (0x41b903, 0x41c6c3, 0x41d65e, 0x41da1e, F12.2 .224930, F33.15) and by 0x433690 (Delete, for the selected unit 0x4d1e70 with no owner test, so a unit of another colony selected by Shift-cycling, F37.8 .406075, is disbanded too; the owner's own machine ignores the command, .175729).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x44575c-0x44575f
ptr unit = argument 1     # unit record                         ; 0x445760
SendCommand 0x446945(sx8(i8[unit + 0x8]), 0x14, zx16(u16[unit + 0x0]), 0, 0)     # sends command 20: owner, unit number; the last two fields 0 ; 0x445763-0x445772
UnitDisband 0x4227a4(unit)     # then disbands it on this machine ; 0x445777-0x445778
frame pop ebx; pop ebp; ret 4                                   ; 0x44577d-0x44577f
```
