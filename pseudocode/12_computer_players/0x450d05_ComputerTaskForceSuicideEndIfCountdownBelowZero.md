# 0x450d05 ComputerTaskForceSuicideEndIfCountdownBelowZero
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450d05 |
| Name | ComputerTaskForceSuicideEndIfCountdownBelowZero |
| Range | 0x450d05-0x450d1b 22 sha256:2141f8854b2549f2db6800b2aced670cf4b31d36e2de604f50e86612ba1336f1 |
| System | 12 |
| File | 12_computer_players/0x450d05_ComputerTaskForceSuicideEndIfCountdownBelowZero.md |
| Status | written |
| Build order | 1 |
| Tracker | 1793 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a Suicide task-force record, kind 14, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax holds the record address on both paths; the dispatcher 0x41ef29 does not use it) |
| Reads | task_force+0x14:i32 Suicide countdown (counted down by 0x450ccc) |
| Writes | none (ComputerTaskForceEnd 0x41cf43 clears the record and its members' task-force numbers) |
| Random | none |
| Calls | 0x41cf43 ComputerTaskForceEnd |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests |  |

## What it does

Ends a Suicide task force (0x41cf43) when its countdown (+0x14) is below 0 (signed); otherwise does nothing.

## How it is used

The Suicide step of phase 0 of the per-phase dispatcher 0x41ef29 (kind 14), run before the phase 1 step 0x450ccc; so the turn after the countdown falls below 0 and the strike, the task force ends (spec .321353). Its pair for Platform is 0x41dec7 (phase 1, kind 8).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x450d05-0x450d06
ptr task_force = argument 1                                      ; 0x450d08
if i32[task_force + 0x14] < 0 (signed)     # the Suicide countdown has run out ; 0x450d0b-0x450d0f
    ComputerTaskForceEnd 0x41cf43(task_force)     # returns the record address in eax, as eax held before ; 0x450d11-0x450d12
end
frame pop ebp; ret 4     # eax holds the record address either way ; 0x450d17-0x450d18
```
