# 0x41ef29 ComputerTaskForceActionStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41ef29 |
| Name | ComputerTaskForceActionStep |
| Range | 0x41ef29-0x41f02c 259 sha256:425130bb0629ae88ba6ebaa79d320ff571a9128df8d4a30d009a05a7dce28697 |
| System | 12 |
| File | 12_computer_players/0x41ef29_ComputerTaskForceActionStep.md |
| Status | written |
| Build order | 28 |
| Tracker | 694 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task-force record, 0x4b6904 + 0x420 x player + 0x84 x number); phase:i32@[ebp+0xc] (0, 1 or 2) |
| Returns | none (eax holds what the last call left; the caller 0x41d000 does not read it) |
| Reads | task_force+0x0:u32 kind (0 None to 14 Suicide) |
| Writes | none directly; through callees: stale members dropped (0x41c0b8) and the action of the kind (task force, units and orders) |
| Random | none |
| Calls | 0x41c0b8 ComputerTaskForceStaleMembersDrop; 0x41cf43 ComputerTaskForceEnd; 0x41e307 ComputerTaskForceSoftenAction; 0x41e6cf ComputerTaskForcePummelAction; 0x450d05 ComputerTaskForceSuicideEndIfCountdownBelowZero; 0x450ccc ComputerTaskForceSuicideAction; 0x41e079 ComputerTaskForceExpandAction; 0x41e103 ComputerTaskForceExploreAction; 0x450d1b ComputerTaskForceAttackAndGhostsAction; 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction; 0x41684e ComputerTaskForceSpyAction; 0x41dec7 ComputerTaskForcePlatformEndIfFirstSlotWithoutUnit; 0x41e4e3 ComputerTaskForceReserveAndDefendAction; 0x41eaf4 ComputerTaskForceOwnSeasAction |
| Called by | 0x41d000 ComputerTaskForcesActionsRun |
| Data | none |
| Tests |  |

## What it does

Drops the task force's stale members (0x41c0b8), then runs the action of its kind for this phase through jump table 0x41ef4c: phase 0: None ends (clears) the slot (0x41cf43), Soften 0x41e307, Pummel 0x41e6cf, Suicide's end check 0x450d05; phase 1: Expand 0x41e079, Explore 0x41e103, Attack and Ghosts 0x450d1b, Colonize Cont. and Transport Units 0x41da1e, Spy 0x41684e, Platform 0x41dec7, Suicide 0x450ccc; phase 2: Reserve and Defend 0x41e4e3, OwnSeas 0x41eaf4. Any other kind or phase does nothing more.

## How it is used

Called by ComputerTaskForcesActionsRun 0x41d000 for each of the player's 8 task forces in each of the three phases. It draws no random number itself; its callees draw (Explore 0x41e103, Pummel 0x41e6cf, Spy 0x41684e, Suicide 0x450ccc, Attack and Ghosts 0x450d1b, Reserve and Defend 0x41e4e3, OwnSeas 0x41eaf4), so the draws come in the order the task forces act, phase by phase; this sentence covers the order of the calls only, not the callees' draws within each.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x41ef29-0x41ef2d
i32 phase = argument 2     # 0, 1 or 2                         ; 0x41ef2e
ptr task_force = argument 1     # task-force record, 0x84 bytes ; 0x41ef31
ComputerTaskForceStaleMembersDrop 0x41c0b8(task_force)     # every phase, every kind, before the kind is read ; 0x41ef34-0x41ef35
u32 kind = u32[task_force + 0x0]     # 0 None to 14 Suicide   ; 0x41ef3a
if kind > 14 (unsigned), go to done     # no action           ; 0x41ef3c-0x41ef3f
switch kind     # jump table 0x41ef4c                          ; 0x41ef45
# table 0x41ef4c, 60 bytes (jump), 15 entries for kinds 0 to 14
case 0:     # None                                             ; 0x41ef88
    if phase == 0                                              ; 0x41ef88-0x41ef8a
        ComputerTaskForceEnd 0x41cf43(task_force)     # clears the empty slot again ; 0x41ef90-0x41ef91
    break                                                      ; 0x41ef96
case 7:     # Soften                                           ; 0x41ef9b
    if phase == 0                                              ; 0x41ef9b-0x41ef9d
        ComputerTaskForceSoftenAction 0x41e307(task_force)     ; 0x41efa3-0x41efa4
    break                                                      ; 0x41efa9
case 12:     # Pummel                                          ; 0x41efab
    if phase == 0                                              ; 0x41efab-0x41efad
        ComputerTaskForcePummelAction 0x41e6cf(task_force)     ; 0x41efaf-0x41efb0
    break                                                      ; 0x41efb5
case 14:     # Suicide                                         ; 0x41efb7
    if phase == 0                                              ; 0x41efb7-0x41efb9
        ComputerTaskForceSuicideEndIfCountdownBelowZero 0x450d05(task_force) ; 0x41efbb-0x41efbc
    if phase == 1     # dec phase, then the jump tests phase - 1 against 0 ; 0x41efc1-0x41efc2
        ComputerTaskForceSuicideAction 0x450ccc(task_force)    ; 0x41efc4-0x41efc5
    break                                                      ; 0x41efca
case 1:     # Expand                                           ; 0x41efcc
    if phase == 1     # dec phase; jne                         ; 0x41efcc-0x41efcd
        ComputerTaskForceExpandAction 0x41e079(task_force)     ; 0x41efcf-0x41efd0
    break                                                      ; 0x41efd5
case 2:     # Explore                                          ; 0x41efd7
    if phase == 1     # dec phase; jne                         ; 0x41efd7-0x41efd8
        ComputerTaskForceExploreAction 0x41e103(task_force)    ; 0x41efda-0x41efdb
    break                                                      ; 0x41efe0
case 3, 9:     # Attack, Ghosts                                ; 0x41efe2
    if phase == 1     # dec phase; jne                         ; 0x41efe2-0x41efe3
        ComputerTaskForceAttackAndGhostsAction 0x450d1b(task_force) ; 0x41efe5-0x41efe6
    break                                                      ; 0x41efeb
case 4, 5:     # Colonize Cont., Transport Units               ; 0x41efed
    if phase == 1     # dec phase; jne                         ; 0x41efed-0x41efee
        ComputerTaskForceColonizeContinentAndTransportUnitsAction 0x41da1e(task_force) ; 0x41eff0-0x41eff1
    break                                                      ; 0x41eff6
case 6:     # Spy                                              ; 0x41eff8
    if phase == 1     # dec phase; jne                         ; 0x41eff8-0x41eff9
        ComputerTaskForceSpyAction 0x41684e(task_force)        ; 0x41effb-0x41effc
    break                                                      ; 0x41f001
case 8:     # Platform                                         ; 0x41f003
    if phase == 1     # dec phase; jne                         ; 0x41f003-0x41f004
        ComputerTaskForcePlatformEndIfFirstSlotWithoutUnit 0x41dec7(task_force) ; 0x41f006-0x41f007
    break                                                      ; 0x41f00c
case 10, 11:     # Reserve, Defend                             ; 0x41f00e
    if phase == 2                                              ; 0x41f00e-0x41f011
        ComputerTaskForceReserveAndDefendAction 0x41e4e3(task_force) ; 0x41f013-0x41f014
    break                                                      ; 0x41f019
case 13:     # OwnSeas                                         ; 0x41f01b
    if phase == 2                                              ; 0x41f01b-0x41f01e
        ComputerTaskForceOwnSeasAction 0x41eaf4(task_force)    ; 0x41f020-0x41f021
end
done: frame pop esi; pop ebx; pop ebp; ret 8     # eax holds what the last call left ; 0x41f026-0x41f029
```
