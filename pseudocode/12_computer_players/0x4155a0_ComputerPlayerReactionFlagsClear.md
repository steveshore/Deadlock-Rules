# 0x4155a0 ComputerPlayerReactionFlagsClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4155a0 |
| Name | ComputerPlayerReactionFlagsClear |
| Range | 0x4155a0-0x4155b6 22 sha256:f603e709e686fe33a4aacf65d860a4f35b0a37fdf653f47d35db8e15a6d51f7b |
| System | 12 |
| File | 12_computer_players/0x4155a0_ComputerPlayerReactionFlagsClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 525;204 |
| Rules | F33.16 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | 0x4b53c8-0x4b53e4:u32 message reaction flags, one per player (7), all set to 0 (fill 0x45f34c, 0x1c bytes) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Clears the computer colonies' 7 message reaction flags (0x4b53c8, one 32-bit number per player), so each colony may react to one event message again this turn.

## How it is used

Called once per turn by the main loop at 0x4432f0.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4155a0-0x4155a1
call 0x45f34c(0x4b53c8, 0, 0x1c)     # memset: the 7 per-colony reaction flags (one 32-bit number per player) set to 0 ; 0x4155a3-0x4155b1
frame pop ebp; ret                                               ; 0x4155b4-0x4155b5
```
