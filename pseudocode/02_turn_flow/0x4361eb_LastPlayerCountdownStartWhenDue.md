# 0x4361eb LastPlayerCountdownStartWhenDue
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4361eb |
| Name | LastPlayerCountdownStartWhenDue |
| Range | 0x4361eb-0x436220 53 sha256:76b5e36e92a15b47d9f860f208a023bb986c0702cace6f156edfd2e209a71387 |
| System | 2 |
| File | 02_turn_flow/0x4361eb_LastPlayerCountdownStartWhenDue.md |
| Status | written |
| Build order | 7 |
| Tracker | 1153 |
| Rules | T2; T8 |
| Arguments | cdecl, none |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x47fb80:u32 Last Player timer on; 0x47a748:u32 countdown running; 0x47fb84:u32 Last Player seconds |
| Writes | none (TurnCountdownStart 0x4360f7 writes) |
| Random | none |
| Calls | 0x4333fd ColoniesInGameCount; 0x4361bc ColoniesWithTurnEndedCount; 0x4360f7 TurnCountdownStart |
| Called by | 0x438579 SavedGameFileRead; 0x445380 TakeBackEndTurnApply; 0x446463 ReceiveEndTurn; 0x4464b1 SendEndTurn |
| Data | none |
| Tests |  |

## What it does

Starts the Last Player countdown (spec T2) when the Last Player timer is on, no countdown is running, and the number of colonies whose turn has ended (ColoniesWithTurnEndedCount 0x4361bc) equals the number of colonies in the game (ColoniesInGameCount 0x4333fd) minus 1; the countdown is started through TurnCountdownStart 0x4360f7 with the Last Player seconds.

## How it is used

Called each time a turn-done mark changes: End Turn received (0x446463) or sent for one colony (0x4464b1), End Turn taken back (0x445380), and at game start (0x438579).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4361eb-0x4361ee
if u32[0x47fb80] != 0     # Last Player timer on                 ; 0x4361ef-0x4361f6
    if u32[0x47a748] == 0     # no countdown running             ; 0x4361f8-0x4361ff
        i32 colonies_but_one = ColoniesInGameCount 0x4333fd() - 1 ; 0x436201-0x436208
        i32 colonies_done = ColoniesWithTurnEndedCount 0x4361bc() ; 0x436209
        if colonies_but_one == colonies_done                     ; 0x43620e-0x436210
            TurnCountdownStart 0x4360f7(u32[0x47fb84])     # Last Player seconds ; 0x436212-0x436218
        end
    end
end
frame pop ebx; pop ebp; ret                                      ; 0x43621d-0x43621f
```
