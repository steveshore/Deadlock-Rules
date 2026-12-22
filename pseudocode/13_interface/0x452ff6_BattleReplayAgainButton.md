# 0x452ff6 BattleReplayAgainButton
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452ff6 |
| Name | BattleReplayAgainButton |
| Range | 0x452ff6-0x453013 29 sha256:c3e7c9271581a24ad873982ecf58dc4fb98414d82339dc5c3f1cf07e6751fdfb |
| System | 13 |
| File | 13_interface/0x452ff6_BattleReplayAgainButton.md |
| Status | written |
| Build order | 20 |
| Tracker | 1838 |
| Rules | F37.6 + UI U9.4; Formulas 21 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x57e84c:u32 replayed battle's index in the turn's battle list (set by 0x452e86; 0x452f5a leaves it); 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | 0x452f5a BattleReplayEnd; 0x452e86 BattleReplayStart |
| Called by | ptr@0x481550 |
| Data | none |
| Tests |  |

## What it does

Replay Battle: ends the replay (BattleReplayEnd 0x452f5a) and starts it again on the same battle record, 0x4d03c4 + index x 0x68 (BattleReplayStart 0x452e86), so the field, music and battle cries start over.

## How it is used

Routine of the battle toolbar's record 1 (Replay Battle; list 0x4814f4, pointer at 0x481550, button id 0), run on the release of the left button; the replay start leaves the view at 2, so the Combat Report's pump loop 0x4357dc goes on. Draw order: it draws nothing itself, and BattleReplayEnd 0x452f5a and the battle searches draw nothing; then BattleReplayStart 0x452e86 draws as its cell says: its relayout 0x4253ce in the battle view (0x424d2f > 0x44b346: the picture 0x44aed7, then the battle sprites' scripts 0x421ac3(1): one first-generator draw per random script entry, 0x421d17, in list order), then the battle cries 0x452815 (two first-generator draws, then one pitch draw in 0x44edba per Berserk unit).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x452ff6-0x452ff7
BattleReplayEnd 0x452f5a()     # puts back the saved view; leaves the replayed battle's index 0x57e84c as it is ; 0x452ff9
ptr battle_record = 0x4d03c4 + u32[0x57e84c] replayed_battle_index * 0x68     # imul keeps the lower 32 bits; the same battle again ; 0x452ffe-0x453005
BattleReplayStart 0x452e86(battle_record)                        ; 0x45300b-0x45300c
frame pop ebp; ret                                               ; 0x453011-0x453012
```
