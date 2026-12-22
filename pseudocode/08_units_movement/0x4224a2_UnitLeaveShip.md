# 0x4224a2 UnitLeaveShip
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4224a2 |
| Name | UnitLeaveShip |
| Range | 0x4224a2-0x4224ef 77 sha256:72cb6565815ada776cbd00081429d8a72047e10b4f2dbdd5c89b6c6d336263f3 |
| System | 8 |
| File | 08_units_movement/0x4224a2_UnitLeaveShip.md |
| Status | written |
| Build order | 2 |
| Tracker | 765 |
| Rules | F12.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record of a carried unit) |
| Returns | i32@eax 1 when the unit was taken out of its ship's cargo slot, else 0 |
| Reads | unit + 0x48 (ptr the unit's ship); ship + 0x48, + 0x4c, + 0x50 (ptr cargo slots 0 to 2) |
| Writes | ship + 0x48 + 4 x slot (ptr the cargo slot that held the unit, set to 0); unit + 0x48 (ptr ship link, set to 0) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite |
| Called by | 0x41b903 WarMinisterIdleSeaTransportsDisband; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x4227fb UnitRemoveWithCargo; 0x422886 UnitMoveToTerritory |
| Data | none |
| Tests | T3-0x4224a2-01 |

## What it does

Takes a carried unit off its ship (F12.2): finds the unit in the ship's 3 cargo slots (+ 0x48, + 0x4c, + 0x50), clears that slot and the unit's ship link (+ 0x48) and gives 1. When the unit has no ship, or the ship's slots do not hold it, it writes a debug-log line through 0x430287 and gives 0, leaving the link as it was.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4224a2-0x4224a5
ptr unit = argument 1                                            ; 0x4224a6
if u32[unit + 0x48] != 0     # the unit's ship                   ; 0x4224a9-0x4224ad
    ptr ship = u32[unit + 0x48]                                  ; 0x4224af
    i32 slot = 0                                                 ; 0x4224b2
    while slot < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4224cd-0x4224d0
        if u32[ship + 0x48 + slot * 4] == unit     # the ship's cargo slot holds the unit ; 0x4224b4-0x4224b8
            u32[ship + 0x48 + slot * 4] = 0                      ; 0x4224ba-0x4224bc
            u32[unit + 0x48] = 0                                 ; 0x4224c0-0x4224c2
            return 1     # jumps to the frame exit               ; 0x4224c5-0x4224ca
        end
        slot = slot + 1                                          ; 0x4224cc
    end
    DebugLogMessageWrite 0x430287(0x477ce5)     # debug-log line 'Tried to Unlink unit from ship, but unit not on that ship.' ; 0x4224d2-0x4224dc
else
    DebugLogMessageWrite 0x430287(0x477d20)     # debug-log line 'Unlinking unit from ship, but unit not linked to a ship.' ; 0x4224de-0x4224e3
end
return 0     # the unit's ship link is left as it was            ; 0x4224e8
frame pop ebx; pop ebp; ret 4                                    ; 0x4224ea-0x4224ec
```
