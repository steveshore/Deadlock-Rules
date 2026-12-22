# 0x453072 BattleReplayPreviousButton
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453072 |
| Name | BattleReplayPreviousButton |
| Range | 0x453072-0x45309f 45 sha256:a05aa7e911796efd16bc74dc603113e7400365998d7e8a0d0ac2327cff64d1dc |
| System | 13 |
| File | 13_interface/0x453072_BattleReplayPreviousButton.md |
| Status | written |
| Build order | 20 |
| Tracker | 1840 |
| Rules | F37.6 + UI U9.4 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x57e84c:u32 replayed battle's index in the turn's battle list (set by 0x452e86; 0x452f5a leaves it); 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | 0x452f5a BattleReplayEnd; 0x452e42 BattleReplayPreviousBattleFind; 0x452e86 BattleReplayStart |
| Called by | ptr@0x481610 |
| Data | none |
| Tests |  |

## What it does

Previous Battle: ends the replay (BattleReplayEnd 0x452f5a), looks for the nearest earlier battle the local colony fought (BattleReplayPreviousBattleFind 0x452e42) and, when there is one, starts its replay (BattleReplayStart 0x452e86 with 0x4d03c4 + index x 0x68); with -1 the replay stays ended and the saved view is back.

## How it is used

Routine of the battle toolbar's record 5 (Previous Battle; list 0x4814f4, pointer at 0x481610, button id 1), run on the release of the left button; the replay start disables it (0x44c867(1)) when the same search gives -1. With a battle found the view stays 2 and the Combat Report's pump loop 0x4357dc goes on; with none it ends. Draw order: it draws nothing itself, and BattleReplayEnd 0x452f5a and the battle searches draw nothing; then BattleReplayStart 0x452e86 draws as its cell says: its relayout 0x4253ce in the battle view (0x424d2f > 0x44b346: the picture 0x44aed7, then the battle sprites' scripts 0x421ac3(1): one first-generator draw per random script entry, 0x421d17, in list order), then the battle cries 0x452815 (two first-generator draws, then one pitch draw in 0x44edba per Berserk unit).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x453072-0x453075
BattleReplayEnd 0x452f5a()     # puts back the saved view; leaves the replayed battle's index 0x57e84c as it is ; 0x453076
i32 previous_index = BattleReplayPreviousBattleFind 0x452e42(u32[0x57e84c] replayed_battle_index) ; 0x45307b-0x453086
if previous_index != -1     # with -1 the replay simply stays ended ; 0x453088-0x45308b
    BattleReplayStart 0x452e86(0x4d03c4 + previous_index * 0x68)     # imul keeps the lower 32 bits ; 0x45308d-0x453097
end
frame pop ebx; pop ebp; ret                                      ; 0x45309c-0x45309e
```
