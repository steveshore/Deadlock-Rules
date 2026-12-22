# 0x44195c GameVariablesReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44195c |
| Name | GameVariablesReset |
| Range | 0x44195c-0x441aea 398 sha256:fe06dfef8df475a98f74fd61d76ae84296edc1e575c16a0de887c94313cb56f2 |
| System | 1 |
| File | 01_setup_world/0x44195c_GameVariablesReset.md |
| Status | written |
| Build order | 12 |
| Tracker | 1396;171 |
| Rules | F24.1; F23.2; Appendix: Developer labels |
| Arguments | stdcall ret 4; reset_network:u32@[ebp+8] (not 0: clear the network state too; 1 from the main routine 0x4430b6 and from Load Game through 0x438579, 0 from the network rejoin load 0x410578) |
| Returns | none |
| Reads | 0x574934:ptr network library ComInitVarPtrs; 0x574910:ptr network library NetInitDLLPtrs; 0x574914:ptr network library NetInitDispatcherFunc; 0x574940:ptr network library ComGetComData; 0x4dd8c4:u32 main window; 0x4dd8c0:u32 key table handle (LoadAcceleratorsA); 0x47fb44:u32 settings file version; addresses passed as numbers to the network library: 0x4ed50c player records, 0x4af0c0 modem record table, 0x47faac join chosen, 0x4dd92c next free slot, 0x47fab4 session of this game, 0x4d1c7c Windows version record (GetVersionExA), 0x4dd928 network game flag, 0x4dd920 local player, 0x47fb60 world settings, 0x47fab8 host player |
| Writes | 0x4ed504:u32 game seed (0 to 32,767); when reset_network is not 0: 0x47fab0:u32 connection kind (-1 none), 0x4dd920:u32 local player (0), 0x47fab8:u32 host player (0), 0x4dd928:u32 network game flag (0), 0x4dd92c:u32 next free slot for a joining player (0), 0x47fab4:u32 session of this game (0), 0x4dd934:u32 network synchronization-done marker (0); always: 0x4ed500:u32 turn number (0); 0x4dd918:u32 quit flag (0); 0x47fa7c:u32 loaded-game flag (0); 0x499c20:u32 tutorial flag (0); 0x47fa9c:u32 view (0 world); 0x48012c:u32 host-change command 51 received (0); 0x480130:u32 host-change command 3 received (0); 0x47faa8:u32 (0; the unreferenced CD check 0x42fc40 runs only when it is 0); 0x4ed50c-0x4ee59e:u8 player records, 7 of 0x25e bytes (0); 0x4ee59e-0x4f241e:u8 world cell records, 1,600 of 10 bytes (0); 0x4f241e-0x521e3e:u8 territory records, 112 of 0x6ce bytes (0); 0x521e3e-0x56545e:u8 building records, 1,000 of 0x114 bytes (0); 0x571da4-0x571db4:u16 unit and building number counters, value per owner + 1 (0x2000 + 0x800 x 16-bit value: 0x2000 for no owner, 0x2800 + 0x800 x player); 0x4ed50d:u8 player 0 record + 1 player type (1); 0x57ebd8:ptr modem records (ComGetComData) |
| Random | second generator x1 @0x441965 |
| Calls | 0x44066c RandomShort; 0x45f34c; 0x44bcbc ToolbarCountdownAndPressedButtonReset; 0x42212f UnitRecordsClearAndChainFreeList; 0x4289b2 BuildingRecordsClearAndChain; 0x448525 SkirineenDealLogClear; 0x41214f ComputerPlayerGameVariablesReset; 0x42fb6c BattleRecordsAndPoolsClear; 0x44dfdc TechnologyTableReset; 0x42b526 SkirineenVisitScheduleForNewGame; indirect@0x441a8f; indirect@0x441ac9; indirect@0x441ad4; indirect@0x441ada |
| Called by | 0x438579 SavedGameFileRead; 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json; save_layout.json |
| Tests | T3-0x44195c-01 |

## What it does

Resets the game variables before each game and at the start of each load (spec F24.1, F23.2): draws the game seed, clears the network state when asked, sets turn, quit, loaded-game, tutorial and view to 0, clears the player, world cell, territory and building records and the other tables through its callees, resets the technology table, starts the unit and building number counters at 0x2000 + 0x800 x (owner + 1), makes player 0 type 1, schedules the first Skirineen visit, and hands the network library its variables and message dispatcher.

## How it is used

Called by the main routine 0x442dd1 at 0x4430b6 with 1, before every game (the loop at 0x443455 goes back to 0x443064, before it), and by the load routine 0x438579 at 0x43862f with its own flag. Draw order: the game seed (0x441965, RandomShort, second generator) first; then the one first-generator draw inside SkirineenVisitScheduleForNewGame 0x42b526 (0x42b445 at 0x42b4e0); the other callees draw nothing as far as their Calls cells show (0x41214f calls 0x4120a4 only for players of type 3 or more, and the player records were just cleared), and the four network library calls (pointers 0x574934, 0x574910, 0x574914 and 0x574940, found with GetProcAddress at 0x4476b6, 0x4475d5, 0x4475e4 and 0x4476c5) run library code outside the program; the one routine of the program handed to it, NetworkCapsuleIncomingDispatch 0x447134 (0x441acf), draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx     # one local, [ebp-4] ; 0x44195c-0x44195f
u32[0x4ed504] = RandomShort 0x44066c(0x47fe05)     # game seed, 0 to 32,767; the argument is the text "GameSeed", not read ; 0x441960-0x44196a
u32 reset_network = argument 1     # 1 from the main routine and Load Game, 0 from the network rejoin load ; 0x44196f
if reset_network != 0                                            ; 0x441973
    u32[0x47fab0] = 0xffffffff     # connection kind: none ; 0x441975
    u32[0x4dd920] = 0     # local player ; 0x44197f-0x441981
    u32[0x47fab8] = 0     # host player ; 0x441986-0x441988
    u32[0x4dd928] = 0     # network game flag ; 0x44198d-0x44198f
    u32[0x4dd92c] = 0     # next free slot for a joining player ; 0x441994-0x441996
    u32[0x47fab4] = 0     # session of this game ; 0x44199b-0x44199d
    u32[0x4dd934] = 0     # network synchronization-done marker (commands 49 and 50) ; 0x4419a2-0x4419a4
end
u32[0x4ed500] = 0     # turn number ; 0x4419a9-0x4419ab
u32[0x4dd918] = 0     # quit flag ; 0x4419b0-0x4419b2
u32[0x47fa7c] = 0     # loaded-game flag ; 0x4419b7-0x4419b9
u32[0x499c20] = 0     # tutorial flag ; 0x4419be-0x4419c0
u32[0x47fa9c] = 0     # view: 0 world ; 0x4419c5-0x4419c7
u32[0x48012c] = 0     # set by host-change command 51 ; 0x4419cc-0x4419ce
u32[0x480130] = 0     # set by host-change command 3 ; 0x4419d3-0x4419d5
u32[0x47faa8] = 0                                                ; 0x4419da-0x4419dc
call 0x45f34c(0x4ed50c, 0, 0x1092)     # memset: player records, 7 of 0x25e bytes ; 0x4419e1-0x4419f2
call 0x45f34c(0x4ee59e, 0, 0x3e80)     # memset: world cell records, 1,600 of 10 bytes ; 0x4419f5-0x441a06
call 0x45f34c(0x4f241e, 0, 0x2fa20)     # memset: territory records, 112 of 0x6ce bytes ; 0x441a09-0x441a1a
call 0x45f34c(0x521e3e, 0, 0x43620)     # memset: building records, 1,000 of 0x114 bytes ; 0x441a1d-0x441a2e
ToolbarCountdownAndPressedButtonReset 0x44bcbc()     # sets 0x4816dc to 0 and 0x4816d8 to -1 ; 0x441a31
UnitRecordsClearAndChainFreeList 0x42212f()                      ; 0x441a36
BuildingRecordsClearAndChain 0x4289b2()                          ; 0x441a3b
SkirineenDealLogClear 0x448525()                                 ; 0x441a40
ComputerPlayerGameVariablesReset 0x41214f()                                                  ; 0x441a45
BattleRecordsAndPoolsClear 0x42fb6c()                            ; 0x441a4a
TechnologyTableReset 0x44dfdc()                                  ; 0x441a4f
u32 first_number = 0x2000                                        ; 0x441a54
i32 slot = 0                                                     ; 0x441a59
while slot < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x441a6a-0x441a6d
    u16[0x571da4 + slot * 2] = trunc16(first_number)     # number counter of owner slot - 1 (slot 0 = no owner) ; 0x441a5b
    first_number = first_number + 0x800                          ; 0x441a63
    slot = slot + 1                                              ; 0x441a69
end
u8[0x4ed50d] = 1     # player 0 record + 1 player type: 1 ; 0x441a6f
SkirineenVisitScheduleForNewGame 0x42b526()                      ; 0x441a76
call through u32[0x574934](0x4ed50c, 0x4af0c0, 0x47faac, 0x4dd92c)     # ComInitVarPtrs of the network library: player records, modem record table, join chosen, next free slot; the callee removes its arguments ; 0x441a7b-0x441a8f
call through u32[0x574910](address of local [ebp-4], 0x47fab4, 0x4d1c7c, 0x4dd928, 0x4dd920, u32[0x4dd8c4], u32[0x4dd8c0], u32[0x47fb44], 0x47fb60, 0x47fab8)     # NetInitDLLPtrs: session, Windows version record, network game flag, local player, main window, key table, settings file version, world settings, host player ; 0x441a95-0x441ac9
call through u32[0x574914](0x447134)     # NetInitDispatcherFunc: the message dispatcher 0x447134 ; 0x441acf-0x441ad4
u32[0x57ebd8] = call through u32[0x574940]()     # ComGetComData: pointer to the modem records ; 0x441ada-0x441ae0
frame pop ecx; pop ebp; ret 4                                    ; 0x441ae5-0x441ae7
```
