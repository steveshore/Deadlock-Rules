# 0x444b09 MainWindowCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444b09 |
| Name | MainWindowCommand |
| Range | 0x444b09-0x44517b 1650 sha256:5c1d684793c49f06eb868495fbc8e72136db0fc0cd074020df0151369930d000 |
| System | 13 |
| File | 13_interface/0x444b09_MainWindowCommand.md |
| Status | written |
| Build order | 25 |
| Tracker | 1480 |
| Rules | F37.1; UI U3.2 + F37.2; F37.3; F37.6; F37.8 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the main window, as its procedure 0x445199 got it; command 160 sends WM_CLOSE to it); word_parameter:u32@[ebp+0xc] (WM_COMMAND wParam: low 16 bits the command number; the high 16 bits, 1 for a key of table 400 and 0 for a menu item, are dropped) |
| Returns | none (eax holds what the last call left; the window procedure returns 0) |
| Reads | 0x47fa90:u32 busy bits (network waits; not 0: only commands 990 to 994 act); 0x47faa0:u32 game running flag (0: only commands 990 to 994 act); 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle; tested for 650, 651 and 807); 0x479338:u32 version limits routine (0x42fdf4, the full-game function, lets 120 act); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465a73; 0x435c8f NewGameCommand; 0x465ab5; 0x43846e SavedGameFileWrite; 0x4387fc LoadGameCommand; 0x435a47 PersonalSettingsDialogOpen; 0x435a69 AboutDeadlockDialogOpen; 0x43b9d9 HelpDialogOpenAtEntry; 0x43366e GlobalProductionDialogOpen; 0x4373ba MessageViewingOptionsDialogRun; 0x43362a BudgetAllocationDialogOpen; 0x430477 SystemInformationDebugLogWrite; 0x430561 DebugSwitchesCommand; 0x4356eb EndTurnCommand; 0x4335d1 GameOptionsViewDialogOpen; 0x444afa CommandNotImplementedYetDebugLineWrite; 0x433abe DemolishPointerPictureAttach; 0x434b45 SelectedUnitNextOfSameCategory; 0x4357dc CombatReportCommand; 0x435959 StatisticsDialogOpen; 0x4371e8 EventLogDialogOpen; 0x43597b SendMessageDialogOpen; 0x4359ac SkirineenMarketOpenByPlayer; 0x4444d1 MouseModeCancelAndMoviesClose; 0x433690 SelectedUnitDisbandCommand; 0x435d61 ColonyTaxLevelSetCommand; 0x43364c SetTaxRatesDialogOpen; 0x43561d ResearchReportCommand; 0x44aea1 FlatBuildingsToggle; 0x42b599 DiplomacyCannedMessageSend; 0x435b3f NextOwnTerritorySelectCommand; 0x435bea PreviousOwnTerritorySelectCommand; 0x43540d CurrentTerritoryCenterCommand; 0x43235c BordersSettingCycle; 0x43544b MapAreaScrollBySteps; 0x4250d5 StatsBarShowToggleCommand; 0x4250ef MapAreaViewSizeIncreaseCommand; 0x425111 MapAreaViewSizeDecreaseCommand; 0x435b07 WorldMapViewTopDownToggleCommand; 0x434f00 ZoomInOrOutCommand; 0x444a4a CheatCodeCommand; 0x444805 HousingFillCheat; 0x444853 ResearchCompleteCheat |
| Called by | 0x445199 MainWindowProcedure |
| Data | menus_keys.json#commands |
| Tests |  |

## What it does

The main window's WM_COMMAND, the menu and key command switch (spec F37.1): runs the routine of the command in the low 16 bits of the wParam, 69 cases from 110 to 995 as the F37.1 table and .393524 list them; it tests the view itself only for 650 (world), 651 and 807 (settlement), and for 120 the full version, then shows the Save Game prompt (dialog 10500: No loads, Yes saves first and loads only after a successful save, anything else does nothing) before LoadGameCommand 0x4387fc. While the busy bits 0x47fa90 are set or no game is running (0x47faa0 = 0) only the debug commands 990 to 994 act, through a second switch with the same calls, and a command with no case (550, Ctrl+M) does nothing.

## How it is used

Called only by the main window procedure 0x445199 for WM_COMMAND (0x44528e); only menu items and keys of table 400 send commands (UI mghqw6rscwp.239657), so the cases 351, 352, 610, 806, 962, 963 and 991 to 994 are never reached in play. Draw order: no draw of its own; each case runs one routine (120: the prompt, the save, then the load), so the draws are that routine's, in its order: 110 the surrender question's clip pick 0x42a970 (at most one first-generator draw); 310 SkirineenMarketOpenByPlayer 0x4359ac (dialog 13000's draws, its own draw at 0x4359e1, then on a remainder of 0 by 3 one draw in 0x42a970); 540 ResearchReportCommand 0x43561d (dialog 10250's draws, its own draw at 0x435672, then on a remainder of 0 by 3 the pick at 0x42a9e8); 413 to 416 one draw in 0x42aa11; 801 the Combat Report replay's draws (0x4357dc: the relayouts 0x4253ce and the battle cries 0x452815); 405, 406, 407, 995, and 650 or 651 when the view changes, the relayout 0x4253ce, which draws from the first generator in the settlement view and through the isometric world drawing's music tick 0x44f5a3; 401 to 404, 409, 411, 630, 640 and 962 through the map redraw 0x425168 (at most one music tick draw in the isometric world view; in the settlement view the road traffic movers and the sprite scripts); 900 the help root's random NOPEN clip (spec .278820); 961 as CheatCodeCommand 0x444a4a gives; and while a dialog or message box is open the main window's timer runs the copy check 0x42fe65 (one first-generator draw per tick from turn 20, spec .496108).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x444b09-0x444b0c
u32 word_parameter = argument 2     # WM_COMMAND wParam: low 16 bits the command number, high 16 bits 1 for a key of table 400, 0 for a menu item ; 0x444b0d
u32 command = zx16(trunc16(word_parameter))     # the high 16 bits are dropped, so keys and menu items act alike ; 0x444b10
if u32[0x47fa90] busy_flags != 0, go to busy_or_not_running     # network waits ; 0x444b13-0x444b1a
if u32[0x47faa0] game_running == 0, go to busy_or_not_running   ; 0x444b20-0x444b27
i32 remainder = command     # the tree below compares this copy, signed, and inside each group subtracts the step to the next command and tests for 0; written here as tests of the command ; 0x444b2d

# the comparison tree (69 cases in 61 blocks; a command with no case goes to done)
if command > 650 (signed), go to commands_651_and_up            ; 0x444b2f-0x444b35
if command == 650, go to zoom_in                                ; 0x444b3b
if command > 408 (signed), go to commands_409_to_649            ; 0x444b41-0x444b47
if command == 408, go to change_borders                         ; 0x444b4d
if command > 310 (signed), go to commands_311_to_407            ; 0x444b53-0x444b59
if command == 310, go to contact_skirineen                      ; 0x444b5b
if command > 140 (signed), go to commands_141_to_309            ; 0x444b61-0x444b67
if command == 140, go to about_deadlock                         ; 0x444b69
if command == 110, go to new_game     # remainder = command - 110 ; 0x444b6f-0x444b72
if command == 120, go to load_game     # remainder - 10          ; 0x444b78-0x444b7b
if command == 130, go to save_game     # remainder - 10          ; 0x444b81-0x444b84
go to done                                                      ; 0x444b8a

commands_141_to_309: if command == 150, go to personal_settings     # remainder = command - 150 ; 0x444b8f-0x444b95
if command == 151, go to message_filter     # remainder - 1      ; 0x444b9b-0x444b9c
if command == 160, go to exit_to_windows     # remainder - 9     ; 0x444ba2-0x444ba5
go to done                                                      ; 0x444bab

commands_311_to_407: if command >= 401 (signed), go to commands_401_to_407 ; 0x444bb0-0x444bb6
if command == 350, go to turn_end     # remainder = command - 350 ; 0x444bb8-0x444bbe
if command == 351, go to global_production     # remainder - 1   ; 0x444bc4-0x444bc5
if command == 352, go to budget_allocation     # remainder - 1   ; 0x444bcb-0x444bcc
go to done                                                      ; 0x444bd2

commands_401_to_407: if command - 401 < 4 (unsigned: 401 to 404), go to arrow_keys     # remainder = command - 401 - 4, borrow ; 0x444bd7-0x444be0
if command == 405, go to view_stats_bar                         ; 0x444be6
if command == 406, go to view_size_increase     # remainder - 1  ; 0x444bec-0x444bed
if command == 407, go to view_size_decrease     # remainder - 1  ; 0x444bf3-0x444bf4
go to done                                                      ; 0x444bfa

commands_409_to_649: if command > 416 (signed), go to commands_417_to_649 ; 0x444bff-0x444c05
if command == 416, go to send_complaint                         ; 0x444c07
if command - 409 > 6 (unsigned), go to done     # remainder = command - 409; below 409 is a large unsigned number ; 0x444c0d-0x444c16
switch on command - 409 (jump table 0x444c23 in the code): 0 (409) -> center_on_territory; 1 (410) -> escape_key; 2 (411) -> disband_unit; 3 (412) -> flat_buildings; 4 (413) -> send_insult; 5 (414) -> send_threat; 6 (415) -> send_brag ; 0x444c1c
# table 0x444c23, 28 bytes (jump)

commands_417_to_649: if command > 610 (signed), go to commands_611_to_649 ; 0x444c3f-0x444c45
if command == 610, go to next_unit_of_same_category             ; 0x444c47
if command == 510, go to set_tax_rates     # remainder = command - 510 ; 0x444c4d-0x444c53
if command - 513 < 6 (unsigned: 513 to 518), go to tax_level     # remainder - 3 - 6, borrow ; 0x444c59-0x444c5f
if command == 540, go to research_report     # remainder - 21 (remainder was command - 519) ; 0x444c65-0x444c68
go to done                                                      ; 0x444c6e

commands_611_to_649: if command == 630, go to next_territory     # remainder = command - 630 ; 0x444c73-0x444c79
if command == 640, go to previous_territory     # remainder - 10 ; 0x444c7f-0x444c82
go to done                                                      ; 0x444c88

commands_651_and_up: if command > 907 (signed), go to commands_908_and_up ; 0x444c8d-0x444c93
if command == 907, go to help_technology                        ; 0x444c99
if command > 813 (signed), go to commands_814_to_906            ; 0x444c9f-0x444ca5
if command == 813, go to view_game_options                      ; 0x444ca7
if command > 803 (signed), go to commands_804_to_812            ; 0x444cad-0x444cb3
if command == 803, go to events_report                          ; 0x444cb5
if command == 651, go to zoom_out     # remainder = command - 651 ; 0x444cbb-0x444cc1
if command == 801, go to combat_report     # remainder - 150     ; 0x444cc7-0x444ccd
if command == 802, go to empire_stats_report     # remainder - 1 ; 0x444cd3-0x444cd4
go to done                                                      ; 0x444cda

commands_804_to_812: if command == 804, go to send_message     # remainder = command - 804 ; 0x444cdf-0x444ce5
if command == 806, go to not_implemented_yet     # remainder - 2 ; 0x444ceb-0x444cee
if command == 807, go to demolish     # remainder - 1            ; 0x444cf4-0x444cf5
go to done                                                      ; 0x444cfb

commands_814_to_906: if command - 900 > 6 (unsigned), go to done     # remainder = command - 900; 814 to 899 are large unsigned numbers ; 0x444d00-0x444d09
switch on command - 900 (jump table 0x444d16 in the code): 0 (900) -> help_contents; 1 (901) -> help_interface; 2 (902) -> help_colony_upkeep; 3 (903) -> help_resources; 4 (904) -> help_buildings; 5 (905) -> help_military_units; 6 (906) -> help_unit_orders_and_missions ; 0x444d0f
# table 0x444d16, 28 bytes (jump)

commands_908_and_up: if command > 963 (signed), go to commands_964_and_up ; 0x444d32-0x444d38
if command == 963, go to research_complete_cheat                ; 0x444d3a
if command > 911 (signed), go to commands_912_to_962            ; 0x444d40-0x444d46
if command == 911, go to help_racial_abilities                  ; 0x444d48
if command == 908, go to help_black_market     # remainder = command - 908 ; 0x444d4e-0x444d54
if command == 909, go to help_diplomacy     # remainder - 1      ; 0x444d5a-0x444d5b
if command == 910, go to help_random_events     # remainder - 1  ; 0x444d61-0x444d62
go to done                                                      ; 0x444d68

commands_912_to_962: if command == 912, go to help_strategy_tips     # remainder = command - 912 ; 0x444d6d-0x444d73
if command == 961, go to command_code_input     # remainder - 49 ; 0x444d79-0x444d7c
if command == 962, go to housing_fill_cheat     # remainder - 1  ; 0x444d82-0x444d83
go to done                                                      ; 0x444d89

commands_964_and_up: if command - 990 > 5 (unsigned), go to done     # remainder = command - 990 ; 0x444d8e-0x444d97
switch on command - 990 (jump table 0x444da4 in the code): 0 (990) -> system_information; 1 (991) -> debug_switch_0; 2 (992) -> debug_switch_1; 3 (993) -> debug_switch_2; 4 (994) -> debug_switch_3; 5 (995) -> top_down_world ; 0x444d9d
# table 0x444da4, 24 bytes (jump)

# the cases, in code order
# 160 File: Exit to Windows (Alt+F4): WM_CLOSE to the window, which runs its close routine 0x4443b5 (the save or exit question first once a game has started)
exit_to_windows: SendMessageA 0x465a73(argument 1 window, 0x10 WM_CLOSE, 0, 0) ; 0x444dbc-0x444dc5
go to done                                                      ; 0x444dca

# 110 File: New Game (Ctrl+N)
new_game: NewGameCommand 0x435c8f()                             ; 0x444dcf
go to done                                                      ; 0x444dd4

# 120 File: Load Game (Ctrl+L): full version only; the Save Game prompt, then the load
load_game: if u32[0x479338] limits_function != 0x42fdf4, go to done     # 0x42fdf4 the full-game limits function ; 0x444dd9-0x444de4
i32 answer = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_instance, 0x2904 (dialog 10500), u32[0x4dd8c4] main_window, SaveGamePromptDialogProcedure 0x45a4ed, 0)     # Yes 1, No 7, Cancel 2 ; 0x444dea-0x444e02
i32 result = answer                                             ; 0x444e07
if result == 7, go to load_game_load     # No: load without saving ; 0x444e09-0x444e0c
if result != 1, go to done     # Cancel (2), or -1 when the box cannot be made ; 0x444e0e-0x444e0f
if SavedGameFileWrite 0x43846e(0, 1) == 0, go to done     # Yes: save first, asking for the file; a canceled file choice or a failed save stops here ; 0x444e15-0x444e20
load_game_load: LoadGameCommand 0x4387fc()                      ; 0x444e26
go to done                                                      ; 0x444e2b

# 130 File: Save Game (Ctrl+S)
save_game: SavedGameFileWrite 0x43846e(0, 1)                    ; 0x444e30-0x444e34
go to done                                                      ; 0x444e39

# 150 File: Personal Settings (Ctrl+O)
personal_settings: PersonalSettingsDialogOpen 0x435a47()        ; 0x444e3e
go to done                                                      ; 0x444e43

# 140 Help: About Deadlock
about_deadlock: AboutDeadlockDialogOpen 0x435a69()              ; 0x444e48
go to done                                                      ; 0x444e4d

# 900 to 912 Help: the help dialog 10300 at the root or at a topic's own entry (entry -1); the topic numbers follow the help tree (0 Interface, 1 Colony Upkeep, 2 Resources, 3 Technology, 4 Buildings, 5 Military Units, 6 Unit Orders and Missions, 7 Diplomacy, 8 Events, 9 Black Market, 10 Racial Abilities, 11 Strategy Tips), not the menu order
help_contents: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, -1, -1)     # 900 Contents (F1): the root ; 0x444e52-0x444e5c
go to done                                                      ; 0x444e61
help_interface: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 0, -1)     # 901 Interface ; 0x444e66-0x444e70
go to done                                                      ; 0x444e75
help_colony_upkeep: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 1, -1)     # 902 Colony Upkeep ; 0x444e7a-0x444e84
go to done                                                      ; 0x444e89
help_resources: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 2, -1)     # 903 Resources ; 0x444e8e-0x444e98
go to done                                                      ; 0x444e9d
help_buildings: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 4, -1)     # 904 Buildings ; 0x444ea2-0x444eac
go to done                                                      ; 0x444eb1
help_military_units: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 5, -1)     # 905 Military Units ; 0x444eb6-0x444ec0
go to done                                                      ; 0x444ec5
help_unit_orders_and_missions: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 6, -1)     # 906 Unit Orders and Missions ; 0x444eca-0x444ed4
go to done                                                      ; 0x444ed9
help_technology: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 3, -1)     # 907 Technology ; 0x444ede-0x444ee8
go to done                                                      ; 0x444eed
help_black_market: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 9, -1)     # 908 Black Market ; 0x444ef2-0x444efc
go to done                                                      ; 0x444f01
help_diplomacy: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 7, -1)     # 909 Diplomacy ; 0x444f06-0x444f10
go to done                                                      ; 0x444f15
help_random_events: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 8, -1)     # 910 Random Events (the Events topic) ; 0x444f1a-0x444f24
go to done                                                      ; 0x444f29
help_racial_abilities: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 10, -1)     # 911 Racial Abilities ; 0x444f2e-0x444f38
go to done                                                      ; 0x444f3d
help_strategy_tips: HelpDialogOpenAtEntry 0x43b9d9(u32[0x4dd8c4] main_window, 11, -1)     # 912 Strategy Tips ; 0x444f42-0x444f4c
go to done                                                      ; 0x444f51

# 351 (no menu item, key or button): Global Production, dialog 13700
global_production: GlobalProductionDialogOpen 0x43366e()        ; 0x444f56
go to done                                                      ; 0x444f5b

# 151 File: Message Filter (Ctrl+F): Message Viewing Options, dialog 14500
message_filter: MessageViewingOptionsDialogRun 0x4373ba()       ; 0x444f60
go to done                                                      ; 0x444f65

# 352 (no menu item, key or button): Budget Allocation, dialog 14200
budget_allocation: BudgetAllocationDialogOpen 0x43362a()        ; 0x444f6a
go to done                                                      ; 0x444f6f

# 990 (F10) and 991 to 994 (nothing sends them): developer debug commands
system_information: SystemInformationDebugLogWrite 0x430477()  ; 0x444f74
go to done                                                      ; 0x444f79
debug_switch_0: DebugSwitchesCommand 0x430561(0)                ; 0x444f7e-0x444f80
go to done                                                      ; 0x444f85
debug_switch_1: DebugSwitchesCommand 0x430561(1)                ; 0x444f8a-0x444f8c
go to done                                                      ; 0x444f91
debug_switch_2: DebugSwitchesCommand 0x430561(2)                ; 0x444f96-0x444f98
go to done                                                      ; 0x444f9d
debug_switch_3: DebugSwitchesCommand 0x430561(3)                ; 0x444fa2-0x444fa4
go to done                                                      ; 0x444fa9

# 350 Map: End Turn (Alt+E)
turn_end: EndTurnCommand 0x4356eb()                             ; 0x444fae
go to done                                                      ; 0x444fb3

# 813 Reports: View Game Options, dialog 18000
view_game_options: GameOptionsViewDialogOpen 0x4335d1()         ; 0x444fb8
go to done                                                      ; 0x444fbd

# 806 (nothing sends it): the "Not Implemented Yet" line in DEBUG.TXT
not_implemented_yet: CommandNotImplementedYetDebugLineWrite 0x444afa() ; 0x444fc2
go to done                                                      ; 0x444fc7

# 807 D: arm Demolish, settlement view only
demolish: if u32[0x47fa9c] view != 1, go to done     # 0 world, 1 settlement, 2 battle ; 0x444fcc-0x444fd3
DemolishPointerPictureAttach 0x433abe()                         ; 0x444fd9
go to done                                                      ; 0x444fde

# 610 (no menu item or key): the next unit of the selected unit's category
next_unit_of_same_category: SelectedUnitNextOfSameCategory 0x434b45() ; 0x444fe3
go to done                                                      ; 0x444fe8

# 801 Reports: Combat Report (F2)
combat_report: CombatReportCommand 0x4357dc()                   ; 0x444fed
go to done                                                      ; 0x444ff2

# 802 Reports: Empire Stats Report (F3), dialog 13400
empire_stats_report: StatisticsDialogOpen 0x435959()            ; 0x444ff7
go to done                                                      ; 0x444ffc

# 803 Reports: Events Report (F5), Event Log dialog 10100
events_report: EventLogDialogOpen 0x4371e8()                    ; 0x445001
go to done                                                      ; 0x445006

# 804 Diplomacy: Send Message (F6), dialog 13600
send_message: SendMessageDialogOpen 0x43597b()                  ; 0x44500b
go to done                                                      ; 0x445010

# 310 Diplomacy: Contact Skirineen (F8), the black market, dialog 13000
contact_skirineen: SkirineenMarketOpenByPlayer 0x4359ac()       ; 0x445015
go to done                                                      ; 0x44501a

# 410 Esc: cancel the mouse mode and close any movie (0: the sound is not paused)
escape_key: MouseModeCancelAndMoviesClose 0x4444d1(0)           ; 0x44501f-0x445021
go to done                                                      ; 0x445026

# 411 Delete: Disband Unit
disband_unit: SelectedUnitDisbandCommand 0x433690()             ; 0x44502b
go to done                                                      ; 0x445030

# 513 to 518 Alt+1 to Alt+6: tax level 0 to 5; the routine is given the command number itself
tax_level: ColonyTaxLevelSetCommand 0x435d61(command)           ; 0x445035-0x445036
go to done                                                      ; 0x44503b

# 510 Taxes: Set Tax Rates (Alt+T), dialog 11000
set_tax_rates: SetTaxRatesDialogOpen 0x43364c()                 ; 0x445040
go to done                                                      ; 0x445045

# 540 Reports: Research Report (F4)
research_report: ResearchReportCommand 0x43561d()               ; 0x44504a
go to done                                                      ; 0x44504f

# 412 Map: Show Flat Buildings (F)
flat_buildings: FlatBuildingsToggle 0x44aea1()                  ; 0x445054
go to done                                                      ; 0x445059

# 413 to 416 Diplomacy: Send Insult, Threat, Brag, Complaint (Ctrl+I, Ctrl+T, Ctrl+B, Ctrl+C): canned messages, situations 35 to 38
send_insult: DiplomacyCannedMessageSend 0x42b599(35)            ; 0x44505e-0x445060
go to done                                                      ; 0x445065
send_threat: DiplomacyCannedMessageSend 0x42b599(36)            ; 0x44506a-0x44506c
go to done                                                      ; 0x445071
send_brag: DiplomacyCannedMessageSend 0x42b599(37)              ; 0x445076-0x445078
go to done                                                      ; 0x44507d
send_complaint: DiplomacyCannedMessageSend 0x42b599(38)         ; 0x445082-0x445084
go to done                                                      ; 0x445089

# 630 Map: Next Territory (N), 640 Map: Previous Territory (P)
next_territory: NextOwnTerritorySelectCommand 0x435b3f()        ; 0x44508e
go to done                                                      ; 0x445093
previous_territory: PreviousOwnTerritorySelectCommand 0x435bea() ; 0x445098
go to done                                                      ; 0x44509d

# 409 Map: Center on Territory (C)
center_on_territory: CurrentTerritoryCenterCommand 0x43540d()   ; 0x4450a2
go to done                                                      ; 0x4450a7

# 408 Map: Change Borders (B)
change_borders: BordersSettingCycle 0x43235c()                  ; 0x4450ac
go to done                                                      ; 0x4450b1

# 401 to 404 Left, Right, Up, Down: scroll one step; direction 0 left, 1 right, 2 up, 3 down
arrow_keys: MapAreaScrollBySteps 0x43544b(zx16(trunc16(command)) - 401, 1)     # the steps (1) are pushed first; the command is widened again ; 0x4450b6-0x4450c1
go to done                                                      ; 0x4450c6

# 405 Map: View Stats Bar (Space)
view_stats_bar: StatsBarShowToggleCommand 0x4250d5()            ; 0x4450cb
go to done                                                      ; 0x4450d0

# 406 Page Up, 407 Page Down: map area view size up or down
view_size_increase: MapAreaViewSizeIncreaseCommand 0x4250ef()   ; 0x4450d5
go to done                                                      ; 0x4450da
view_size_decrease: MapAreaViewSizeDecreaseCommand 0x425111()   ; 0x4450df
go to done                                                      ; 0x4450e4

# 995 Map: Top-down World (F7); no view test
top_down_world: WorldMapViewTopDownToggleCommand 0x435b07()     ; 0x4450e9
go to done                                                      ; 0x4450ee

# 650 Map: Zoom In to Settlement (keypad +), world view only
zoom_in: if u32[0x47fa9c] view != 0, go to done                 ; 0x4450f3-0x4450fa
ZoomInOrOutCommand 0x434f00()                                   ; 0x4450fc
go to done                                                      ; 0x445101

# 651 Map: Zoom Out from Settlement (keypad -), settlement view only; the same routine as Zoom In
zoom_out: if u32[0x47fa9c] view != 1, go to done                ; 0x445103-0x44510a
ZoomInOrOutCommand 0x434f00()                                   ; 0x44510c
go to done                                                      ; 0x445111

# 961 Ctrl+F1: Command Code Input; 962 FRODO and 963 GHOTI directly (nothing sends 962 or 963)
command_code_input: CheatCodeCommand 0x444a4a()                 ; 0x445113
go to done                                                      ; 0x445118
housing_fill_cheat: HousingFillCheat 0x444805()                 ; 0x44511a
go to done                                                      ; 0x44511f
research_complete_cheat: ResearchCompleteCheat 0x444853()       ; 0x445121
go to done                                                      ; 0x445126

# busy or no game running: only the debug commands 990 to 994 act, through a second switch with the same calls
busy_or_not_running: if command - 990 > 4 (unsigned), go to done     # the command itself is reduced here ; 0x445128-0x445130
switch on command - 990 (jump table 0x445139 in the code): 0 (990) -> busy_system_information; 1 (991) -> busy_debug_switch_0; 2 (992) -> busy_debug_switch_1; 3 (993) -> busy_debug_switch_2; 4 (994) -> busy_debug_switch_3 ; 0x445132
# table 0x445139, 20 bytes (jump)
busy_system_information: SystemInformationDebugLogWrite 0x430477() ; 0x44514d
go to done                                                      ; 0x445152
busy_debug_switch_0: DebugSwitchesCommand 0x430561(0)           ; 0x445154-0x445156
go to done                                                      ; 0x44515b
busy_debug_switch_1: DebugSwitchesCommand 0x430561(1)           ; 0x44515d-0x44515f
go to done                                                      ; 0x445164
busy_debug_switch_2: DebugSwitchesCommand 0x430561(2)           ; 0x445166-0x445168
go to done                                                      ; 0x44516d
busy_debug_switch_3: DebugSwitchesCommand 0x430561(3)     # then on to done ; 0x44516f-0x445171
done: frame pop ebx; pop ebp; ret 8     # eax holds whatever the last call left; the window procedure returns 0 ; 0x445176-0x445178
```
