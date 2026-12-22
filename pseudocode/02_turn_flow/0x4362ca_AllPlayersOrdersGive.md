# 0x4362ca AllPlayersOrdersGive
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4362ca |
| Name | AllPlayersOrdersGive |
| Range | 0x4362ca-0x436440 374 sha256:d2567dcf0d3ca9cf241fa1972e850d2067445bfdad99d70f0e64ef6887414563 |
| System | 2 |
| File | 02_turn_flow/0x4362ca_AllPlayersOrdersGive.md |
| Status | written |
| Build order | 26 |
| Tracker | 1155;201 |
| Rules | F23.2 |
| Arguments | none |
| Returns | none |
| Reads | 0x47a718:u32 orders restart flag; 0x47fa78:u32 local player record; 0x4dd8c4:u32 main window; 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x4dd914:u32 computer turn slot; 0x4ed50c+0x1:i8 player type, player records of 0x25e bytes; 0x470b18:ptr personality table 0x470b10 + 0x8 per-turn routine (24-byte records, by player type - 3; read at 0x470ad0 + 24 x player type); 0x47fb48:i32 player count; 0x4dd918:u32 quit flag; 0x4dd908:u32 End Turn waiting box |
| Writes | 0x47a718:u32 orders restart flag; 0x57e4a8:u8 strike lock; 0x4dd914:u32 computer turn slot; 0x47fa88:u32 computer turn running; 0x47a748:u32 countdown running; 0x4dd908:u32 End Turn waiting box; 0x4b4d60:list the computer colony's territory list, filled by 0x412200 |
| Random | none |
| Calls | 0x42fe65 CopyProtectionCheck; 0x44c899 ToolbarUnitsStockpilesToggleReset; 0x44b09d ToolbarButtonsSetBySettlementViewSeenLevel; 0x4345df HumanUnitsMoveTowardDestinations; 0x44c27b ToolbarReadoutsRefresh; 0x44bf9e ToolbarLayoutAndDraw; 0x425168 MapAreaRedraw; 0x42521a WorldMapViewSatellitePanelRefresh; 0x4252f4 StatsBarMoraleRedraw; 0x425361 StatsBarResearchRedraw; 0x425287 StatsBarProductionRedraw; 0x424174 PlayerTurnBoxesDraw; 0x465a13; 0x42b532 OrdersStartGreetingOrSkirineenVisit; 0x412200 ComputerPlayerTerritoryListBuild; 0x4206f5 ComputerPlayerTerritoryCountsUpdate; 0x414f00 ComputerPlayerPersonalityChange; indirect@0x43639c; 0x4464b1 SendEndTurn; 0x42b384 DiplomacyMessageQueueShowNext; 0x4361bc ColoniesWithTurnEndedCount; 0x4333fd ColoniesInGameCount; 0x4411b8 WaitLoopMessagePump; 0x42b357 ComputerPlayerMessageQueueClear; 0x44c16c ToolbarCountdownSecondsSet; 0x4659c5 |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

The orders step of a turn (step "7"; spec F23.2 .197021, F33.15 .344005, T8). It returns when every colony has ended its turn, when the quit flag is set, or when the message loop sees the program closing.

1. **Copy check, once.** It runs the copy check 0x42fe65 (Formulas 30 .496108: from turn 20 it draws from the first generator).
2. **Start of orders.** This part runs again from the top whenever a game is loaded during orders (the restart flag u32 0x47a718, set to 1 only by the load routine at 0x4387bd and cleared here). It resets the units/stockpiles toggle (0x44c899) and the toolbar zoom buttons (0x44b09d). It moves human units that have a destination one step toward it (0x4345df, M6). It redraws the status panel, the toolbar, the map, the satellite view and stats parts 2 to 4, and updates the main window. It shows the turn-1 greeting or the black market visit (0x42b532).
3. **Computer players, on the host only** (local player = host player u32 0x47fab8). It clears the strike lock (u8 0x57e4a8 = 0xff, F33.15). Then, for each slot in order from 0 to the player count, using the global slot counter u32 0x4dd914:
   - For a computer colony (player type 3 or more), it runs in this order: the colony's territory list (0x412200 into list 0x4b4d60), the computer view refresh (0x4206f5), the personality change (0x414f00, F33.16), and the personality's per-turn routine from the table at 0x470ad0 + 24 x type, which is the personality table 0x470b10 + 8, while the flag u32 0x47fa88 is 1. Then it ends that colony's turn (0x4464b1).
   - For every slot, computer or not, it handles one waiting computer-player message (0x42b384) and goes back to step 2 if the restart flag was set.
4. **Waiting for the humans.** While the number of colonies whose turn is done (0x4361bc) is below the number of colonies (0x4333fd, every slot whose type is not 0, unclaimed slots included), it handles one waiting computer-player message and runs the message loop once (0x4411b8). The message loop handles the human's clicks, including End Turn. It stops when the quit flag (u32 0x4dd918) is set or the message loop returns 1 (the program is closing). It goes back to step 2 if the restart flag was set.
5. **End of orders.** It clears the computer-player message list (0x42b357) and stops the turn countdown (u32 0x47a748 = 0, display 0x44c16c with 0). It redraws the status panel, and it destroys the End Turn waiting box (u32 0x4dd908) if one is open.

## How it is used

The turn loop calls it once a turn at step "7" (0x4432ae), after the bar refresh and the screen set-up and before the autosave. On a machine that is not the host, the computer players' turns are not run here: their orders arrive from the host over the network.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                ; 0x4362ca-0x4362cf
ptr slot_counter = 0x4dd914       # u32[0x4dd914] computer_turn_slot: a global, the loop counter below ; 0x4362d0
ptr restart_address = 0x47a718    # u32[0x47a718] orders_restart: 1 = a game was loaded during orders ; 0x4362d5
call 0x42fe65()                   # copy check (Formulas 30: a first-generator draw from turn 20) ; 0x4362da
restart: u32[0x47a718] orders_restart = 0                                ; 0x4362df-0x4362e1
ToolbarUnitsStockpilesToggleReset 0x44c899()                   # reset the units/stockpiles toggle and its button ; 0x4362e3
ToolbarButtonsSetBySettlementViewSeenLevel 0x44b09d()                   # every toolbar button enabled when the settlement-view territory is seen at level 4, else Start Construction and Demolish Building disabled ; 0x4362e8
call 0x4345df()                   # human units with a destination not yet reached move toward it (M6) ; 0x4362ed
ToolbarReadoutsRefresh 0x44c27b(u32[0x47fa78] local_player_record)    # status and research panel ; 0x4362f2-0x4362f8
ToolbarLayoutAndDraw 0x44bf9e()                   # toolbar layout and draw ; 0x4362fd
MapAreaRedraw 0x425168()                   # redraw the map part ; 0x436302
WorldMapViewSatellitePanelRefresh 0x42521a()                   # redraw the satellite part ; 0x436307
StatsBarMoraleRedraw 0x4252f4()                   # redraw stats part 2 ; 0x43630c
StatsBarResearchRedraw 0x425361()                   # redraw stats part 3 ; 0x436311
StatsBarProductionRedraw 0x425287()                   # redraw stats part 4 ; 0x436316
PlayerTurnBoxesDraw 0x424174()                   # redraw each player's turn-done box (network games only) ; 0x43631b
UpdateWindow 0x465a13(u32[0x4dd8c4] main_window)                         ; 0x436320-0x436326
call 0x42b532()                   # turn-1 greeting or black market visit ; 0x43632b
if u32[0x4dd920] local_player == u32[0x47fab8] host_player      ; 0x436330-0x43633b
    u8[0x57e4a8] strike_lock = 0xff                             ; 0x436341
    u32[0x4dd914] computer_turn_slot = 0                        ; 0x436348-0x43634a
    go to slot_test                                             ; 0x43634c
    slot_loop: i32 slot = u32[0x4dd914]; i32 player_type = sx8(i8[0x4ed50d + slot * 0x25e])  # player record + 1 ; 0x43634e-0x436354
    if player_type >= 3 (signed)  # a computer colony             ; 0x43635c-0x43635f
        call 0x412200(0x4ed50c + slot * 0x25e, 0x4b4d60)        # the colony's territory list ; 0x436361-0x436373
        ComputerPlayerTerritoryCountsUpdate 0x4206f5(slot)       # computer view refresh (F33.15) ; 0x436378-0x43637a
        call 0x414f00(slot)       # personality change (F33.16)  ; 0x43637f-0x436381
        u32[0x47fa88] computer_turn_running = 1                 ; 0x436386
        call u32[0x470ad0 + player_type * 24](slot) # the per-turn routine of the type read at 0x436354, before the personality change (ebx is kept across 0x412200, 0x4206f5 and 0x414f00): on the turn of a change the old personality's routine runs (indirect@0x43639c) ; 0x436390-0x43639c
        u32[0x47fa88] computer_turn_running = 0                 ; 0x43639e-0x4363a0
        call 0x4464b1(slot)       # end this colony's turn       ; 0x4363a5-0x4363a7
    end
    DiplomacyMessageQueueShowNext 0x42b384()               # handle one waiting computer-player message ; 0x4363ac
    if u32[0x47a718] orders_restart != 0, go to restart         ; 0x4363b1-0x4363b4
    u32[0x4dd914] computer_turn_slot = slot + 1                 ; 0x4363ba
    slot_test: if u32[0x4dd914] < i32[0x47fb48] player_count (signed), go to slot_loop ; 0x4363bc-0x4363c4
end
i32 done = 0x4361bc()             # colonies whose turn is done  ; 0x4363c6-0x4363cb
if done < 0x4333fd() (signed)     # colonies (type not 0)        ; 0x4363cd-0x4363d4
    go to wait_test                                             ; 0x4363d6
    wait_loop: DiplomacyMessageQueueShowNext 0x42b384()               # handle one waiting computer-player message ; 0x4363d8
    if 0x4411b8() != 0, go to end_of_orders     # message loop, once; 1 = the program is closing ; 0x4363dd-0x4363e4
    if u32[0x47a718] orders_restart != 0, go to restart         ; 0x4363e6-0x4363e9
    wait_test: if u32[0x4dd918] quit_flag != 0, go to end_of_orders        ; 0x4363ef-0x4363f6
    done = 0x4361bc()                                           ; 0x4363f8-0x4363fd
    if done < 0x4333fd() (signed), go to wait_loop              ; 0x4363ff-0x436406
end
end_of_orders: call 0x42b357()                   # clear the computer-player message list ; 0x436408
u32[0x47a748] countdown_running = 0                             ; 0x43640d-0x43640f
ToolbarCountdownSecondsSet 0x44c16c(0)                  # show the turn countdown as 0 ; 0x436414-0x436416
PlayerTurnBoxesDraw 0x424174()                   # redraw each player's turn-done box (network games only) ; 0x43641b
if u32[0x4dd908] end_turn_waiting_box != 0                      ; 0x436420-0x436427
    DestroyWindow 0x4659c5(u32[0x4dd908])                                ; 0x436429-0x43642f
    u32[0x4dd908] end_turn_waiting_box = 0                      ; 0x436434-0x436436
end
frame pop edi, esi, ebx; pop ebp; ret                           ; 0x43643b-0x43643f
```
