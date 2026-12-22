# 0x42b357 ComputerPlayerMessageQueueClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b357 |
| Name | ComputerPlayerMessageQueueClear |
| Range | 0x42b357-0x42b384 45 sha256:6da7caaddaddc406f022cd41c3463a5930b59dc113d4b422d1b8ab922984316a |
| System | 12 |
| File | 12_computer_players/0x42b357_ComputerPlayerMessageQueueClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 958;185 |
| Rules | GAP-19 + F33.15 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | 0x4bf91c-0x4bfdb4 computer message ring, 42 entries of 28 bytes (all set to 0 by 0x45f34c); 0x478ea8:ptr read position, the oldest entry waiting (set to 0x4bf91c, entry 0); 0x478eac:ptr write position, the next free entry (set to 0x4bf91c, entry 0) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4362ca AllPlayersOrdersGive; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Empties the computer message queue (spec .490157): the ring of 42 entries of 28 bytes at 0x4bf91c is set to 0 and its read and write positions both go back to entry 0, so messages not yet shown are lost.

## How it is used

Called at the end of the orders step (AllPlayersOrdersGive 0x4362ca, at 0x436408) and once before the first turn (MainRoutineAndTurnLoop 0x442dd1, at 0x44316a).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42b357-0x42b358
call 0x45f34c(0x4bf91c, 0, 0x498)     # C runtime memset: the 42 entries of 28 bytes of the computer message ring set to 0 ; 0x42b35a-0x42b36b
u32[0x478ea8] = 0x4bf91c     # read position (oldest entry waiting) back to entry 0 ; 0x42b36e
u32[0x478eac] = 0x4bf91c     # write position (next free entry) back to entry 0: the ring is empty ; 0x42b378
frame pop ebp; ret                                               ; 0x42b382-0x42b383
```
