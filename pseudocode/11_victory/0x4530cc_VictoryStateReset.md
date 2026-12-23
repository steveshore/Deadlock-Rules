# 0x4530cc VictoryStateReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4530cc |
| Name | VictoryStateReset |
| Range | 0x4530cc-0x453109 61 sha256:9da7a86e8407e8a10d06afdba6bc61e891b7a28026e36cd4f82ff47cad0dae7d |
| System | 11 |
| File | 11_victory/0x4530cc_VictoryStateReset.md |
| Status | written |
| Build order | 2 |
| Tracker | 1842;177 |
| Rules | F25.2; Formulas 25 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x47fb4c:u32 City Centers option of Game Options (the City Center victory target chosen at setup) |
| Writes | 0x57e850:u32 game won flag (set to 0); 0x57e870:u32 City Center victory target (set to the option 0x47fb4c); 0x57e874-0x57e882:u16 reached the target last turn mark per colony slot (7, set to 0); 0x57e882-0x57e890:u16 has won mark per colony slot (7, set to 0) |
| Random | none |
| Calls | 0x453109 VictoryTerritoryAndCityCenterCount; 0x45f34c |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests | T3-0x4530cc-01 |

## What it does

At the start of play of every game, new or loaded from the setup screen, counts each colony's territories and finished City Centers (0x453109), clears the game won flag 0x57e850, sets the City Center victory target 0x57e870 from the Game Options setting 0x47fb4c, and clears the 7 reached-the-target-last-turn marks 0x57e874 and the 7 has-won marks 0x57e882.

## How it is used

Main routine call 27 (0x443108), once at the start of play of every game, new or loaded from the setup screen (the loaded-game flag 0x47fa7c is tested only at 0x4430d4 and 0x443112) (F25.2); a load during play (command 120, Load Game 0x438579) does not pass there, so after such a load the marks 0x57e874 keep the running game's values (F25.4).

## Pseudocode

```
frame push ebp; mov ebp, esp                                              ; 0x4530cc-0x4530cd
VictoryTerritoryAndCityCenterCount 0x453109()     # counts each colony's territories and finished City Centers ; 0x4530cf
u32[0x57e850] game_won = 0                                                ; 0x4530d4-0x4530d6
u32[0x57e870] city_center_target = u32[0x47fb4c] city_centers_option     # the target is the Game Options City Centers setting ; 0x4530db-0x4530e0
call 0x45f34c(0x57e874, 0, 0xe)     # memset: the 7 16-bit "reached the target last turn" marks to 0; cdecl ; 0x4530e5-0x4530f3
call 0x45f34c(0x57e882, 0, 0xe)     # memset: the 7 16-bit "has won" marks to 0; cdecl ; 0x4530f6-0x453104
frame pop ebp; ret                                                        ; 0x453107-0x453108
```
