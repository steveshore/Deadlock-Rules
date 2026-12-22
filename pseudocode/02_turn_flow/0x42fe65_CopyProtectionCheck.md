# 0x42fe65 CopyProtectionCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42fe65 |
| Name | CopyProtectionCheck |
| Range | 0x42fe65-0x42ff12 173 sha256:5fc1bbb6a4348d3dcc87066d3d3cbe882f64867603accab1b5bc8f7c8288137f |
| System | 2 |
| File | 02_turn_flow/0x42fe65_CopyProtectionCheck.md |
| Status | written |
| Build order | 1 |
| Tracker | 1019 |
| Rules | Formulas 30 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4ed500:i32 turn number; 0x47fc6e:i8 byte 2 of the CD check path text 0x47fc6c ('C:\DEADLOCK.TXT' in the file, '.\\DEADLOCK.TXT' after the CD check 0x440730 writes 0x445c5c2e over its first 4 bytes; a backslash 0x5c either way); 0x47fc7e:i8 byte 2 of the drive root text 0x47fc7c ('C:\' in the file, its first letter set by the CD check 0x440730 at 0x44075e; a backslash 0x5c); 0x4dd8c4:u32 main window |
| Writes | 0x479338:u32 version limits routine (set to 0x42fdf4, the full-game one, only when the check fails) |
| Random | first generator x1 @0x42fe75 |
| Calls | 0x440696 FirstGeneratorNext; 0x42fd99 VersionLimitLimitedVersion; 0x465a73; 0x465a97 |
| Called by | 0x4362ca AllPlayersOrdersGive; 0x444445 GameTimerStep |
| Data | none |
| Tests |  |

## What it does

Copy check (spec Formulas 30 .496108): from turn 20 on (turn number 0x4ed500 compared signed) it draws one number from the first generator on every call, and only when the lowest two bits of the draw are both 0 (one draw in four) it checks that the limited-version values routine 0x42fd99 gives 2, 3, 2, 4, 2, 0 for keys 1, 3, 2, 5, 4, 6 and that the bytes 0x47fc6e and 0x47fc7e are backslashes (0x5c), stopping at the first that differs. On a difference it sets the version limits routine 0x479338 to the full-game one 0x42fdf4, sends message 0x7b0 (the Bad Game File box) to the main window and posts WM_QUIT (0x12); in the shipped program every value matches, so it only ever draws.

## How it is used

Draw order: exactly one first-generator draw (0x42fe75) per call while the turn number is 20 or more, before any check, none below turn 20; the callees draw nothing (0x42fd99 is a table lookup, and the 0x7b0 handler 0x44517b only shows a message box and is never reached in the shipped program). It runs on every tick of the main window's 66-millisecond timer (WM_TIMER handler 0x444445, call at 0x444496 after the 0x446b9e loop) and once at the start of every orders step (AllPlayersOrdersGive 0x4362ca, call at 0x4362da), so the first generator's stream depends on the time the game has run.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42fe65-0x42fe66
if i32[0x4ed500] < 20 (signed), return     # turn number below 20: no draw, no check ; 0x42fe68-0x42fe6f
u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767; one draw on every call from turn 20 on ; 0x42fe75
if (trunc8(draw) & 3) != 0, return     # three draws in four end here (the lowest two bits not both 0) ; 0x42fe7a-0x42fe7c
# the limited-version values must be as shipped; the first one that differs goes to tampered
if VersionLimitLimitedVersion 0x42fd99(1) != 2, go to tampered     # limited-version values routine (stdcall ret 4), key 1 ; 0x42fe82-0x42fe8c
if VersionLimitLimitedVersion 0x42fd99(3) != 3, go to tampered     # key 3 ; 0x42fe8e-0x42fe98
if VersionLimitLimitedVersion 0x42fd99(2) != 2, go to tampered     # key 2 ; 0x42fe9a-0x42fea4
if VersionLimitLimitedVersion 0x42fd99(5) != 4, go to tampered     # key 5 ; 0x42fea6-0x42feb0
if VersionLimitLimitedVersion 0x42fd99(4) != 2, go to tampered     # key 4 ; 0x42feb2-0x42febc
if VersionLimitLimitedVersion 0x42fd99(6) != 0, go to tampered     # key 6 ; 0x42febe-0x42fec7
if sx8(i8[0x47fc6e]) != 0x5c, go to tampered     # byte 2 of the CD check path text 0x47fc6c must be a backslash ; 0x42fec9-0x42fed3
if sx8(i8[0x47fc7e]) == 0x5c, return     # byte 2 of the drive root text 0x47fc7c is a backslash too: the check passes ; 0x42fed5-0x42fedf
tampered: u32[0x479338] = 0x42fdf4     # version limits routine set to the full-game one ; 0x42fee1
SendMessageA 0x465a73(u32[0x4dd8c4], 0x7b0, 0, 0)     # main window; message 0x7b0 (Bad Game File box); pushes 0x42feeb-0x42fef4 ; 0x42feeb-0x42fefa
PostMessageA 0x465a97(u32[0x4dd8c4], 0x12, 0, 0)     # WM_QUIT to the main window; pushes 0x42feff-0x42ff05 ; 0x42feff-0x42ff0b
frame pop ebp; ret     # every return above jumps here           ; 0x42ff10-0x42ff11
```
