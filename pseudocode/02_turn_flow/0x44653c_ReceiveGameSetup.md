# 0x44653c ReceiveGameSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44653c |
| Name | ReceiveGameSetup |
| Range | 0x44653c-0x44664d 273 sha256:70399c6050fdf43471ab5893311ac09407d4859ad69da65c23b64a7d1424a210 |
| System | 2 |
| File | 02_turn_flow/0x44653c_ReceiveGameSetup.md |
| Status | written |
| Build order | 0 |
| Tracker | 1551;150 |
| Rules | T8 + F18.2 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 12 message, game setup, 0x52 bytes) |
| Returns | none |
| Reads | message + 0 (u8 session of this game), + 0x10 (u32 game seed), + 0x14 (u16 computer flags), + 0x16 (u16 Auto End seconds), + 0x18 (u16 Last Player seconds), + 0x1a (i8 this computer's player number), + 0x1b to + 0x21 (u8 race of slots 0 to 6), + 0x22 to + 0x28 (u8 player type of slots 0 to 6), + 0x29 (i8 player count), + 0x2a (i8 City Centers to win), + 0x2b (i8 computer skill level), + 0x2c (i8 Random Events), + 0x2d (i8 racial abilities), + 0x2e (i8 Fast Production), + 0x2f (i8 Auto End timer on), + 0x30 (i8 Last Player timer on), + 0x31 (u8 host runs the full version), + 0x32 to + 0x45 (world settings block, 20 bytes); 0x574918:ptr NetGetSlaveNumber of the network library; 0x4dd920:u32 local player (read back); 0x4dd8c4:u32 main window; 0x4a16b0:ptr window title text (the one CreateWindowExA gets at 0x440ce2); 0x4ed50c:player records base (the address is used as a number) |
| Writes | 0x4dd920:u32 local player; 0x4ed50c+0x4:u16 local player record + 4 network number (player records, 7 of 0x25e bytes from 0x4ed50c); 0x4ed50c+0x1:i8 player type of slots 0 to 6, 0x4ed50c+0x2:i8 race of slots 0 to 6; 0x4ed504:u32 game seed; 0x47fb48:u32 player count; 0x47fb4c:u32 City Centers to win; 0x47fb58:u32 computer skill level; 0x47fb5c:u32 computer flags; 0x47fb50:u32 Random Events option; 0x47fb78:u32 Auto End timer on; 0x47fb7c:u32 Auto End seconds; 0x47fb80:u32 Last Player timer on; 0x47fb84:u32 Last Player seconds; 0x47fb88:u32 racial abilities option; 0x47fb54:u32 Fast Production option; 0x47fb60-0x47fb74:u8 world settings block (world seed 1, world seed 2, territory count, world width and height, terrain settings; 0x47fb60 passed as the destination address); 0x479338:u32 version limits routine (0x42fdf4 full version, when the host runs it); 0x47faa8:u32 set to 1 with the full version (the unreferenced CD check 0x42fc40 runs only when it is 0); 0x47fab4:u32 session of this game; 0x4dd928:u32 network game flag (1) |
| Random | none |
| Calls | indirect@0x446552; 0x45f2dc; 0x465aaf |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 12 receiver: takes the game setup from the host: this computer's player number (and its network number from NetGetSlaveNumber into its player record + 4), the type and race of every slot, the game seed, the Game Options values and the 20-byte world settings block (world seeds 1 and 2 and the rest), then the session number, and sets the network game flag. When the host runs the full version it also switches this computer to the full version's limits (0x479338 = 0x42fdf4), sets 0x47faa8 to 1 and sets the main window's title again.

## How it is used

Run by the network command dispatcher 0x44717a for command 12, which it handles before its jump table. The sender is 0x4466d8 (debug name SendSlaveInfo), which builds one message per remote human slot.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x44653c-0x446540
ptr message = argument 1     # the received command 12 message (game setup) ; 0x446541
ptr players = 0x4ed50c     # player records, 7 of 0x25e bytes   ; 0x446544
i32 local = sx8(i8[message + 0x1a])     # this computer's player number ; 0x446549
u32[0x4dd920] local_player = local                               ; 0x44654d
u32 network_number = call through u32[0x574918]()     # NetGetSlaveNumber of the network library; no argument pushed ; 0x446552
u16[players + u32[0x4dd920] * 0x25e + 4] = trunc16(network_number)     # local player record + 4 network number ; 0x446558-0x446562
i32 slot = 0                                                     ; 0x446567
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x446586-0x446589
    u8[players + slot * 0x25e + 1] = u8[message + 0x22 + slot]     # player type as sent ; 0x446569-0x446573
    u8[players + slot * 0x25e + 2] = u8[message + 0x1b + slot]     # race ; 0x446577-0x446581
    slot = slot + 1                                              ; 0x446585
end
u32[0x4ed504] game_seed = u32[message + 0x10]                    ; 0x44658b-0x44658e
u32[0x47fb48] player_count = sx8(i8[message + 0x29])             ; 0x446593-0x446597
u32[0x47fb4c] city_centers_to_win = sx8(i8[message + 0x2a])      ; 0x44659c-0x4465a0
u32[0x47fb58] computer_skill_level = sx8(i8[message + 0x2b])     ; 0x4465a5-0x4465a9
u32[0x47fb5c] computer_flags = zx16(u16[message + 0x14])         ; 0x4465ae-0x4465b2
u32[0x47fb50] random_events_option = sx8(i8[message + 0x2c])     ; 0x4465b7-0x4465bb
u32[0x47fb78] auto_end_timer_on = sx8(i8[message + 0x2f])        ; 0x4465c0-0x4465c4
u32[0x47fb7c] auto_end_seconds = zx16(u16[message + 0x16])       ; 0x4465c9-0x4465cd
u32[0x47fb80] last_player_timer_on = sx8(i8[message + 0x30])     ; 0x4465d2-0x4465d6
u32[0x47fb84] last_player_seconds = zx16(u16[message + 0x18])    ; 0x4465db-0x4465df
u32[0x47fb88] racial_abilities_option = sx8(i8[message + 0x2d])  ; 0x4465e4-0x4465e8
u32[0x47fb54] fast_production_option = sx8(i8[message + 0x2e])   ; 0x4465ed-0x4465f1
call 0x45f2dc(0x47fb60, message + 0x32, 0x14)     # memcpy: the 20-byte world settings block (world seeds 1 and 2, territory count, size, terrain) ; 0x4465f6-0x446606
if u8[message + 0x31] != 0     # the host runs the full version ; 0x446609-0x44660d
    SetWindowTextA 0x465aaf(u32[0x4dd8c4] main_window, u32[0x4a16b0] window_title_text) ; 0x44660f-0x44661b
    u32[0x479338] version_limits_routine = 0x42fdf4     # the full version's limits ; 0x446620
    u32[0x47faa8] = 1                                            ; 0x44662a
end
u32[0x47fab4] session_of_this_game = zx8(u8[message + 0])        ; 0x446634-0x446638
u32[0x4dd928] network_game_flag = 1                              ; 0x44663d
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x446647-0x44664a
```
