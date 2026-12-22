# 0x42243d UnitBoardSeaTransport
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42243d |
| Name | UnitBoardSeaTransport |
| Range | 0x42243d-0x4224a2 101 sha256:98edf731e09c5917fd4dbee0cb4d355bd2cf0c1d30485ebf09a62baeaa23c486 |
| System | 8 |
| File | 08_units_movement/0x42243d_UnitBoardSeaTransport.md |
| Status | written |
| Build order | 22 |
| Tracker | 764 |
| Rules | F12.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record of a ground unit that UnitListMoveUnit 0x422318 has just put first in an ocean territory's defender list) |
| Returns | i32@eax 1 when the unit was put into a cargo slot, 0 when no Sea Transport with a free slot was found or it had no free slot |
| Reads | 0x477cc7:text DEBUG.TXT line 'Couldn't find transport ship.'; 0x477cad:text DEBUG.TXT line 'Couldn't find cargo slot.'; unit + 0x36 (u16 task force); transport + 0x36 (u16 task force) |
| Writes | unit + 0x44 (ptr destination, set to 0), + 0x48 (ptr ship link = the transport); transport + 0x48 + 4 x slot (ptr cargo slot = the unit); the unit's task force or the unit itself (disbanded) through 0x41d65e; DEBUG.TXT through 0x430287 |
| Random | none |
| Calls | 0x4223ae SeaTransportWithFreeSlotFind; 0x41d65e ComputerTaskForceBoardingUnitJoinOrDisband; 0x42240c SeaTransportFreeCargoSlotFind; 0x430287 DebugLogMessageWrite |
| Called by | 0x422886 UnitMoveToTerritory; 0x427fc0 SkirineenMercenaryPurchaseApply |
| Data | none |
| Tests |  |

## What it does

Puts a ground unit aboard the first Sea Transport with a free cargo slot in its unit list, from the unit on (SeaTransportWithFreeSlotFind 0x4223ae, spec F12.2): when the transport's task force (+0x36) differs from the unit's it first calls 0x41d65e (join that task force, or leave its own and be disbanded through 0x44575c), then takes the first free slot (SeaTransportFreeCargoSlotFind 0x42240c), clears the unit's destination (+0x44), links the unit to the ship (+0x48) and the ship's slot to the unit, and gives 1. With no transport, or no free slot, it writes a DEBUG.TXT line and gives 0.

## How it is used

The move order 0x422886 calls it for a ground unit that has moved into an ocean territory and ignores the result; 0x427fc0 is the other caller.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x42243d-0x422442
ptr unit = argument 1     # unit record of the ground unit, already first in the ocean territory's defender list ; 0x422443
ptr transport = SeaTransportWithFreeSlotFind 0x4223ae(unit)     # walks the list from the unit itself ; 0x422446-0x422447, 0x42244c
if transport == 0                                               ; 0x42244e-0x422450
{
    DebugLogMessageWrite 0x430287(0x477cc7)     # DEBUG.TXT line 'Couldn't find transport ship.' ; 0x42248f-0x422494
    return 0                                                    ; 0x422499
}
if u16[transport + 0x36] != u16[unit + 0x36]     # task forces differ ; 0x422452-0x42245a
{
    ComputerTaskForceBoardingUnitJoinOrDisband 0x41d65e(transport, unit)     # the unit joins the transport's task force, or leaves its own and is disbanded (0x44575c) ; 0x42245c-0x42245e
}
i32 slot = SeaTransportFreeCargoSlotFind 0x42240c(transport)     # 0 to 2, or -1 ; 0x422463-0x422464, 0x422469
if slot == -1                                                   ; 0x42246b-0x42246e
{
    DebugLogMessageWrite 0x430287(0x477cad)     # DEBUG.TXT line 'Couldn't find cargo slot.' ; 0x422483-0x422488, 0x42248d
    return 0                                                    ; 0x422499
}
u32[unit + 0x44] = 0     # destination cleared                  ; 0x422470-0x422472
u32[unit + 0x48] = transport     # ship link                    ; 0x422475
u32[transport + 0x48 + slot * 4] = unit     # cargo slot        ; 0x422478
return 1                                                        ; 0x42247c, 0x422481
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                 ; 0x42249b-0x42249f
```
