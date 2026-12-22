# 0x44c16c ToolbarCountdownSecondsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c16c |
| Name | ToolbarCountdownSecondsSet |
| Range | 0x44c16c-0x44c180 20 sha256:530c6febaea57cf4117128d81fc56e9e4903551ce2581d3cbffeb58ffc60360b |
| System | 13 |
| File | 13_interface/0x44c16c_ToolbarCountdownSecondsSet.md |
| Status | written |
| Build order | 5 |
| Tracker | 1670 |
| Rules | T2 |
| Arguments | stdcall ret 4; seconds_left:i32@[ebp+8] (the turn countdown's seconds left; 0 hides the countdown) |
| Returns | none (eax is left as ToolbarLayoutAndDraw 0x44bf9e left it) |
| Reads | none |
| Writes | 0x4816dc:i32 toolbar countdown seconds left (the item with button id 23 shows it as digits while it is not 0) |
| Random | none |
| Calls | 0x44bf9e ToolbarLayoutAndDraw |
| Called by | 0x4360f7 TurnCountdownStart; 0x43611a TurnCountdownTimerStep; 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

Stores the turn countdown's seconds left for the toolbar (0x4816dc) and lays out and draws the toolbar again, so the item with button id 23 (End Turn, or Exit Battle Report during a replay) shows the seconds, or no digits when the value is 0.

## How it is used

TurnCountdownStart 0x4360f7 passes the countdown length when a countdown starts, TurnCountdownTimerStep 0x43611a passes the new seconds left whenever they change (0 or below on the step that runs out), and AllPlayersOrdersGive 0x4362ca passes 0 when the orders end, which hides the digits.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c16c-0x44c16d
i32 seconds_left = argument 1                                    ; 0x44c16f
u32[0x4816dc] countdown_seconds_left = seconds_left     # 0 hides the countdown digits ; 0x44c172
ToolbarLayoutAndDraw 0x44bf9e()                                  ; 0x44c177
frame pop ebp; ret 4     # eax is left as ToolbarLayoutAndDraw left it ; 0x44c17c-0x44c17d
```
