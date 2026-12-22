# 0x45bcef RaceDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45bcef |
| Name | RaceDialogRun |
| Range | 0x45bcef-0x45bd3b 76 sha256:25ef2bc8c2fb94acfe66cbefaa6b51e040d2dc68d6901779d5c62d99071ef669 |
| System | 2 |
| File | 02_turn_flow/0x45bcef_RaceDialogRun.md |
| Status | written |
| Build order | 24 |
| Tracker | 1993 |
| Rules | T4 |
| Arguments | cdecl; none |
| Returns | none (eax is not used by the caller 0x4417aa) |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x47fb48:i32 player count |
| Writes | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c) of every slot below the player count, only when the dialog ended with 0 |
| Random | none |
| Calls | 0x44252a NetworkSynchronizationSingleWait; 0x465ab5; 0x45b76c FreeRaceRandomPick |
| Called by | 0x441680 NewGamePlayersAndWorldSetup |
| Data | dialogs.json |
| Tests |  |

## What it does

Runs the network synchronization 0x44252a and then the Select Your Race dialog 9800 (procedure 0x45bbe9) as a modal dialog (spec T4 .149529). When the dialog ends with 0 (its initialization could not start the timer, or the program is closing), each slot below the player count in slot order, whatever its player type, gets a random race that no slot holds at that moment (FreeRaceRandomPick 0x45b76c).

## How it is used

Draw order: the network synchronization 0x44252a first (through 0x4423ce, in a network game the host draws one RandomShort 0x44066c at 0x44243a); then the dialog's own draws (its initialization 0x45ba81, its timer 0x45b9d9 and 0x45b8cb); then, only after a result of 0, one FreeRaceRandomPick 0x45b76c draw (RandomBelowLimit(7) at 0x45b783) per slot in slot order. Called once by the new-game set-up NewGamePlayersAndWorldSetup 0x441680 at 0x4417aa, with setup state 0x499c34 = 5.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45bcef-0x45bcf2
NetworkSynchronizationSingleWait 0x44252a()     # network synchronization: 0x44235d, 0x4423ce (in a network game the host draws one RandomShort 0x44066c at 0x44243a), 0x4423ae ; 0x45bcf3
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x2648 (dialog 9800 Select Your Race), u32[0x4dd8c4] main_window, 0x45bbe9 (dialog procedure), 0) ; 0x45bcf8-0x45bd10
if result == 0     # ended with 0 by its initialization (timer failure or quit flag); -1 (dialog not created) and 1 (round done) skip this ; 0x45bd15-0x45bd17
{
    i32 slot = 0                                                 ; 0x45bd19
    while slot < i32[0x47fb48] player_count (signed)     # tested before each pass (jmp 0x45bd1b to the test 0x45bd30) ; 0x45bd1b, 0x45bd30-0x45bd36
    {
        u8[0x4ed50e + slot * 0x25e] race = trunc8(FreeRaceRandomPick 0x45b76c())     # player record + 2 (0x25e-byte records from 0x4ed50c; signed product, lower 32 bits kept); every slot below the player count, whatever its player type ; 0x45bd1d-0x45bd28
        slot = slot + 1                                          ; 0x45bd2f
    }
}
frame pop ebx; pop ebp; ret                                      ; 0x45bd38-0x45bd3a
```
