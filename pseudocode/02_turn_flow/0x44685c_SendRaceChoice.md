# 0x44685c SendRaceChoice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44685c |
| Name | SendRaceChoice |
| Range | 0x44685c-0x4468d6 122 sha256:f9742708a5b957e8e948322e77d5a94be65ee88a525eeceef6d8e59fa3cc41f8 |
| System | 2 |
| File | 02_turn_flow/0x44685c_SendRaceChoice.md |
| Status | written |
| Build order | 23 |
| Tracker | 1557 |
| Rules | T4 |
| Arguments | stdcall ret 8; player_number:i32@[ebp+8] (the picking slot 0x57f2e8, called only when it is the local player); race:i32@[ebp+0xc] (the selected race 0x4af1b0, 0 to 6) |
| Returns | none |
| Reads | 0x47fabc:u32 TEN mode; 0x480546:text 'myRace'; import slots 0x574950 TenAddStringParam, 0x57495c TenPlayerState |
| Writes | local state_list of 0x100 bytes (ebp - 0x100) and race_text of 0x50 bytes (ebp - 0x150); the network command through 0x446945; the race through RaceChoiceApply 0x45bc7c |
| Random | none |
| Calls | 0x446945 SendCommand; 0x45bc7c RaceChoiceApply; 0x4635dc; indirect@0x4468bb; indirect@0x4468c8 |
| Called by | 0x45bb67 RaceDialogCommand |
| Data | none |
| Tests |  |

## What it does

Sends command 47 (race choice: player number, race) to the other machines through 0x446945 and applies it on this machine with RaceChoiceApply 0x45bc7c; then, in a TEN game (0x47fabc not 0), writes the race as base-10 text, adds it to an empty parameter list as 'myRace' (TenAddStringParam, list size 0x100) and reports that list as the player's state (TenPlayerState).

## How it is used

Called by the Select Your Race dialog's command routine 0x45bb67 on OK when the picking colony is the local player; the receiver on the other machines is ReceiveRaceChoice 0x4468d6.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x150; push ebx; push esi ; 0x44685c-0x446866
# locals: u8 state_list[0x100] at [ebp - 0x100]; u8 race_text[0x50] at [ebp - 0x150]
i32 race = argument 2                                         ; 0x446867
i32 player_number = argument 1                                ; 0x44686a
SendCommand 0x446945(player_number, 0x2f, race, 0, 0)     # sends command 47, race choice, to the other machines; nothing when the game is not networked ; 0x44686d-0x446875
RaceChoiceApply 0x45bc7c(player_number, race)     # applies it on this machine ; 0x44687a-0x44687c
if u32[0x47fabc] ten_mode != 0                                ; 0x446881-0x446888
    u8 state_list[0] = 0     # empty list                     ; 0x44688a
    call 0x4635dc(race, address of race_text, 10)     # runtime number-to-text, base 10; the caller removes the arguments ; 0x446891-0x4468a0
    TenAddStringParam [0x574950](address of state_list, 0x100, 0x480546 'myRace', address of race_text) ; 0x4468a3-0x4468bb
    TenPlayerState [0x57495c](address of state_list)     # reports the race to the TEN service ; 0x4468c1-0x4468c8
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8          ; 0x4468ce-0x4468d3
```
