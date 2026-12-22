# 0x41d9a1 ComputerTaskForceColonizeContinentArtilleryRequest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d9a1 |
| Name | ComputerTaskForceColonizeContinentArtilleryRequest |
| Range | 0x41d9a1-0x41da1e 125 sha256:6e5b8632a8057a8e623bbda950b5bfe7e6725f21dfc6805be2ac72733fcbaf24 |
| System | 12 |
| File | 12_computer_players/0x41d9a1_ComputerTaskForceColonizeContinentArtilleryRequest.md |
| Status | written |
| Build order | 0 |
| Tracker | 672 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | u32@eax 1 when the task force is Colonize Cont. and a slot 1 to 15 already wants artillery or has just been set to want it (the caller then puts it back to state 0); else 0 |
| Reads | task_force+0x0:u32 kind; task_force+0x14:u32 target continent; task_force+0x24:i16 member values, 16; task_force+0x44:ptr member unit pointers, 16; unit+0x7:i8 class (4 transport, 8 Colonizer); 0x4b8f88:i16 continent records + 0x10 other players' territories the viewer has seen (continent c at 0x4b8f78 + 0x14e x c) |
| Writes | task_force+0x24:u16 member value of the first empty slot (set to -2, wants class 2 artillery) |
| Random | none |
| Calls | none |
| Called by | 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Data | none |
| Tests |  |

## What it does

For a Colonize Cont. task force only, scans slots 1 to 15: a slot already wanting class 2 (artillery) gives 1; a member whose class is not transport (4) or Colonizer (8) gives 0; an empty slot, when the target continent has other players' territories (continent record +0x10 above 0), is set to want artillery and gives 1. Any other kind gives 0.

## How it is used

Called by 0x41da1e for kind 4; a result of 1 sets the task force's state (+0x18) to 0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41d9a1-0x41d9a2
ptr task_force = argument 1                                      ; 0x41d9a4
if u32[task_force] != 4     # kind not Colonize Cont.            ; 0x41d9a7-0x41d9aa
    return 0     # jumps to the frame exit                       ; 0x41d9ac-0x41d9ae
end
i32 slot = 1     # slot 0 (the Sea Transport) is skipped         ; 0x41d9b0
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41da13-0x41da16
    if i16[task_force + 0x24 + slot * 2] == -2     # member 16-bit value already wants class 2 (artillery) ; 0x41d9b5-0x41d9bb
        return 1     # jumps to the frame exit                   ; 0x41d9bd-0x41d9c2
    end
    if i16[task_force + 0x24 + slot * 2] > 0 (signed)     # a member ; 0x41d9c4-0x41d9ca
        ptr unit = u32[task_force + 0x44 + slot * 4]             ; 0x41d9cc
        if sx8(i8[unit + 0x7]) != 4     # class not transport     ; 0x41d9d0-0x41d9d7
            if sx8(i8[u32[task_force + 0x44 + slot * 4] + 0x7]) != 8     # class not Colonizer ; 0x41d9d9-0x41d9e4
                return 0     # jumps to the frame exit           ; 0x41d9e6-0x41d9e8
            end
        end
    end
    if i16[task_force + 0x24 + slot * 2] == 0 and sx16(i16[0x4b8f88 + u32[task_force + 0x14] * 0xa7 * 2]) > 0 (signed)     # empty slot, and the target continent (+0x14) has other players' territories, continent record + 0x10 (continent x 0x14e, imul lower 32 bits kept) ; 0x41d9ea-0x41da02
        u16[task_force + 0x24 + slot * 2] = 0xfffe     # the slot now wants class 2 (artillery), -2 ; 0x41da04
        return 1     # jumps to the frame exit                   ; 0x41da0b-0x41da10
    end
    slot = slot + 1                                              ; 0x41da12
end
return 0                                                         ; 0x41da18
frame pop ebp; ret 4                                             ; 0x41da1a-0x41da1b
```
