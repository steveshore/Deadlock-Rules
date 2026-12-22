# 0x45b76c FreeRaceRandomPick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b76c |
| Name | FreeRaceRandomPick |
| Range | 0x45b76c-0x45b7c2 86 sha256:3922756a906916f30ace175925ab6e6283038184f269bbab6ecc1e340d92193a |
| System | 2 |
| File | 02_turn_flow/0x45b76c_FreeRaceRandomPick.md |
| Status | written |
| Build order | 2 |
| Tracker | 1983 |
| Rules | T4 |
| Arguments | cdecl; none |
| Returns | i32@eax a race 0 to 6 that no slot below the player count holds (the loop never ends if all seven are held) |
| Reads | 0x47fb48:i32 player count (the address is used as a number, read through it each pass); 0x4ed50c:player records of 0x25e bytes (the address is used as a number): record + 2 (i8 race) of every slot below the player count |
| Writes | none |
| Random | second generator x1 @0x45b783 |
| Calls | 0x440678 RandomBelowLimit |
| Called by | 0x45b8cb RaceDialogPickerAdvance; 0x45b9d9 RaceDialogTimerTick; 0x45bcef RaceDialogRun |
| Data | none |
| Tests |  |

## What it does

Draws a race 0 to 6 with RandomBelowLimit(7) (spec T4 .149529), then scans the race byte (record + 2) of every player slot below the player count 0x47fb48 in slot order; each time the race is held it moves the race up by 1 (6 wraps to 0) and starts the scan again from slot 0, until a full scan finds it free, and returns it.

## How it is used

Draw order: one second-generator draw (RandomBelowLimit 0x440678 at 0x45b783, limit 7; its second argument, the text 'SelRace' 0x4af24b, is never read) per call, first thing; nothing else draws. Called by the Select Your Race dialog's next-colony step 0x45b8cb (0x45b91e, the preselected race), its 500-millisecond timer 0x45b9d9 (0x45ba29, a computer colony's pick, stored at record + 2), and the fallback after the dialog ends with 0, 0x45bcef (0x45bd1d, once per slot below the player count, each result stored at record + 2 before the next call).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x45b76c-0x45b771
ptr player_count_address = 0x47fb48     # player count            ; 0x45b772
ptr player_records = 0x4ed50c     # player records of 0x25e bytes  ; 0x45b777
i32 race = RandomBelowLimit 0x440678(7, 0x4af24b)     # 0 to 6; the second argument, the text 'SelRace', is never read; kept in edx ; 0x45b77c-0x45b788
u32 race_is_free = 0                                             ; 0x45b78a
while race_is_free == 0     # tested before each pass (jmp 0x45b78c to the test 0x45b7b7); never ends when every race 0 to 6 is held by a slot below the count ; 0x45b78c, 0x45b7b7-0x45b7b9
    race_is_free = 1                                             ; 0x45b78e
    i32 slot = 0                                                 ; 0x45b793
    while slot < i32[player_count_address] (signed)     # tested before each pass (jmp 0x45b795 to the test 0x45b7b3) ; 0x45b795, 0x45b7b3-0x45b7b5
        i32 slot_race = sx8(i8[player_records + slot * 0x12f * 2 + 2])     # record + 2 race (signed multiply, lower 32 bits kept); every slot below the player count, whatever its player type ; 0x45b797-0x45b79d
        if race == slot_race     # this race is held             ; 0x45b7a2-0x45b7a4
            race = race + 1                                      ; 0x45b7a6
            if race >= 7 (signed), race = 0     # wrap-round past race 6 ; 0x45b7a7-0x45b7ac
            race_is_free = 0     # scan every slot again from slot 0 ; 0x45b7ae
            leave the slot loop     # jumps to the outer test 0x45b7b7 ; 0x45b7b0
        end
        slot = slot + 1                                          ; 0x45b7b2
    end
end
return race                                                      ; 0x45b7bb
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x45b7bd-0x45b7c1
```
