# 0x41b773 WarMinisterNewGameStepUnreadBlockClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b773 |
| Name | WarMinisterNewGameStepUnreadBlockClear |
| Range | 0x41b773-0x41b78c 25 sha256:f00092bd4664dd2f4ba944ccc8c0d15e930e63b31a0941d425aae2e93e89d16e |
| System | 12 |
| File | 12_computer_players/0x41b773_WarMinisterNewGameStepUnreadBlockClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 625 |
| Rules | F33.16 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | none |
| Writes | 0x4b5fa0-0x4b6048 168 bytes cleared, read by no routine |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x412dc2 ComputerPlayerMinistersNewGameStepsRun |
| Data | none |
| Tests | T3-0x41b773-01 |

## What it does

The War minister's new-game step: clears the 168 bytes at 0x4b5fa0 (C runtime memset 0x45f34c), which no routine reads.

## How it is used

Second of the ministers' new-game steps run by 0x412dc2 at a new game (Defense 0x417ef9, War 0x41b773, Government 0x41885c, Commerce 0x418054, Labor 0x41956d, Technology 0x419a81).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41b773-0x41b774
call 0x45f34c(0x4b5fa0, 0, 0xa8)     # C runtime memset: clear the 168 bytes at 0x4b5fa0, which nothing reads; the 3 arguments are removed by the caller (cdecl) ; 0x41b776-0x41b787
frame pop ebp; ret                                               ; 0x41b78a-0x41b78b
```
