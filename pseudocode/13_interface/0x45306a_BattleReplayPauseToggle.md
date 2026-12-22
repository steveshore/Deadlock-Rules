# 0x45306a BattleReplayPauseToggle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45306a |
| Name | BattleReplayPauseToggle |
| Range | 0x45306a-0x453072 8 sha256:8dd3dd0c192d080a76186e55202fdf37662e123a20a4f3f5186f7026c4b1ca2b |
| System | 13 |
| File | 13_interface/0x45306a_BattleReplayPauseToggle.md |
| Status | written |
| Build order | 0 |
| Tracker | 2500 |
| Rules | F37.6 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x57e838:u32 battle paused flag |
| Writes | 0x57e838:u32 battle paused flag (bit 0 flipped) |
| Random | none |
| Calls | none |
| Called by | ptr@0x4815b0 |
| Data | none |
| Tests |  |

## What it does

Pause Battle: flips bit 0 of the battle paused flag 0x57e838 (an exclusive or with 1), pausing or resuming the replay.

## How it is used

Routine of the battle toolbar's record 3 (Pause Battle; pointer at 0x4815b0, record + 0x2c), a toggle button that acts when pressed.

## Pseudocode

```
u32[0x57e838] battle_paused = u32[0x57e838] ^ 1     # toggles the battle paused flag ; 0x45306a
frame ret                                                    ; 0x453071
```
