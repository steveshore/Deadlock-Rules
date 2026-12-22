# 0x43d9b2 SetupStateTwelveHostNetworkGame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d9b2 |
| Name | SetupStateTwelveHostNetworkGame |
| Range | 0x43d9b2-0x43dd46 916 sha256:c2cac61af006917bf3bce311547e906eaab401f3c9042d7e464b46bb210311cc |
| System | 1 |
| File | 01_setup_world/0x43d9b2_SetupStateTwelveHostNetworkGame.md |
| Status | written |
| Build order | 2 |
| Tracker | 1323 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: 15 (game start chain) when the Waiting for More Players box returns 1 (after sending the setup, 0x4466d8) or any result other than 1 or 2 (without sending it); on Cancel (2) 0 (quit) with MPLAYER or TEN, else 4 Multi-Player Setup; 4 after a NetTest or NetInitialize failure box |
| Reads | 0x4b4cac:u32 MPLAYER mode; 0x47fabc:u32 TEN mode; 0x47fab0:u32 connection kind (0 LAN, else modem or serial link); 0x47fb48:u32 player count; 0x47fb4c:u32 City Centers to win; 0x47fb50:u32 Random Events option; 0x47fb54:u32 Fast Production option; 0x47fb88:u32 racial abilities option; 0x47fb58:u32 computer skill level; 0x47f3c4:u32 Planet Type selection; 0x47f424-0x47f498:text TEN parameter names and values ('XenoWinG' block: +0x30 numPlayers, +0x3b citiesToWin, +0x45 n, +0x47 randomEvents, +0x54 y, +0x56 fastProduction, +0x65 racialAbilities, +0x75 computerAbility, +0x85 planetType, +0x90 lock); 0x4a1a50+0x10-0x4a1a50+0x20:ptr message texts (Serial Error, Couldn't initialize connection., Netbios Error, '%s (line break) Owned by: Nobody'); 0x4a1620:text 'Game 1'; 0x481b0c:message box picture (address passed only); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd908:u32 waiting box handle (dialog 10400); import slots 0x5748dc NetTest, 0x5748e0 NetInitialize, 0x5748e8 NetMasterGame, 0x57494c TenCheckMaster, 0x574950 TenAddStringParam, 0x574954 TenGameOptions, 0x574958 TenGameState |
| Writes | 0x47fab4:u32 session of this game (the NetMasterGame result, later put in each capsule header by 0x446ac6); 0x4dd908:u32 waiting box handle (dialog 10400; set to the Initializing Network box, then 0) |
| Random | none |
| Calls | 0x4635dc; indirect@0x43da1d; indirect@0x43da51; indirect@0x43da79; indirect@0x43daa1; indirect@0x43dad5; indirect@0x43db09; indirect@0x43db40; indirect@0x43db4d; indirect@0x43db7d; indirect@0x43db96; 0x465abb; indirect@0x43dbe7; 0x45a5fc MessageBoxShow; 0x4659c5; indirect@0x43dc8e; 0x465ab5; indirect@0x43dcd3; indirect@0x43dcfb; indirect@0x43dd08; 0x4466d8 SendGameSetup |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 12 (spec F29.3): hosts a network game. With TEN it first posts the game's options to TEN; without MPLAYER or TEN it checks the link with NetTest (1 LAN, 2 modem or serial) and starts it with NetInitialize under the Initializing Network box (dialog 10400, procedure 0x455b24), showing a failure box and returning 4 if either fails; then it opens the session 'Game 1' (NetMasterGame), closes the Initializing Network box and runs the Waiting for More Players box (dialog 10400, procedure 0x45a6cc), and on its result 1 sends the setup to the joined computers (0x4466d8) and goes on to state 15.

## How it is used

Reached from Planet Type (state 9) or World Creation (state 10) when a connection is set, and as the game master's state after an MPLAYER launch (state 19, 0x410aff); with TEN its option texts (numPlayers, citiesToWin, randomEvents, fastProduction, racialAbilities, computerAbility, planetType) go out before the wait and 'lock' = 'y' after it when TenCheckMaster reports this computer as master.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffdb0 (0x250 bytes of locals); push ebx; push esi; push edi ; 0x43d9b2-0x43d9bd
ptr ten_names = 0x47f424     # 'XenoWinG' text block: +0x30 'numPlayers', +0x3b 'citiesToWin', +0x45 'n', +0x47 'randomEvents', +0x54 'y', +0x56 'fastProduction', +0x65 'racialAbilities', +0x75 'computerAbility', +0x85 'planetType', +0x90 'lock' ; 0x43d9be
ptr texts = 0x4a1a50     # text pointer table: +0x10 'Serial Error', +0x14 "Couldn't initialize connection.", +0x18 'Netbios Error', +0x1c '%s\nOwned by: Nobody' ; 0x43d9c3
# locals: u8 option_list[0x100] at [ebp - 0x100]; u8 number_text[0x50] at [ebp - 0x150]; u8 lock_list[0x100] at [ebp - 0x250]
# u32 link_kind (ebx): the link bits tested against NetTest and passed to NetInitialize
if u32[0x4b4cac] MPLAYER mode != 0 ; 0x43d9c8-0x43d9cf
    u32 link_kind = 8 ; 0x43d9d1
    go to open_session_check ; 0x43d9d6
end
if u32[0x47fabc] TEN mode != 0 ; 0x43d9db-0x43d9e2
    # post the game's options to TEN as a list of name and value texts
    u8 option_list[0] = 0     # empty list ; 0x43d9e8
    call 0x4635dc(u32[0x47fb48] player count, address of number_text, 10)     # runtime number-to-text, base 10 ; 0x43d9ef-0x43da03
    TenAddStringParam [0x574950](address of option_list, 0x100, ten_names + 0x30 'numPlayers', address of number_text) ; 0x43da06-0x43da1d
    call 0x4635dc(u32[0x47fb4c] City Centers to win, address of number_text, 10) ; 0x43da23-0x43da37
    TenAddStringParam [0x574950](address of option_list, 0x100, ten_names + 0x3b 'citiesToWin', address of number_text) ; 0x43da3a-0x43da51
    ptr yes_or_no = ten_names + 0x45 'n' ; 0x43da65
    if u32[0x47fb50] Random Events option != 0 ; 0x43da57-0x43da5e
        yes_or_no = ten_names + 0x54 'y' ; 0x43da60-0x43da63
    end
    TenAddStringParam [0x574950](address of option_list, 0x100, ten_names + 0x47 'randomEvents', yes_or_no) ; 0x43da68-0x43da79
    yes_or_no = ten_names + 0x45 'n' ; 0x43da8d
    if u32[0x47fb54] Fast Production option != 0 ; 0x43da7f-0x43da86
        yes_or_no = ten_names + 0x54 'y' ; 0x43da88-0x43da8b
    end
    TenAddStringParam [0x574950](address of option_list, 0x100, ten_names + 0x56 'fastProduction', yes_or_no) ; 0x43da90-0x43daa1
    call 0x4635dc(u32[0x47fb88] racial abilities option, address of number_text, 10) ; 0x43daa7-0x43dabb
    TenAddStringParam [0x574950](address of option_list, 0x100, ten_names + 0x65 'racialAbilities', address of number_text) ; 0x43dabe-0x43dad5
    call 0x4635dc(u32[0x47fb58] computer skill level, address of number_text, 10) ; 0x43dadb-0x43daef
    TenAddStringParam [0x574950](address of option_list, 0x100, ten_names + 0x75 'computerAbility', address of number_text) ; 0x43daf2-0x43db09
    call 0x4635dc(u32[0x47f3c4] Planet Type selection, address of number_text, 10) ; 0x43db0f-0x43db23
    TenAddStringParam [0x574950](address of option_list, 0x100, ten_names + 0x85 'planetType', address of number_text) ; 0x43db26-0x43db40
    TenGameOptions [0x574954](address of option_list) ; 0x43db46-0x43db4d
    link_kind = 0x10 ; 0x43db53
    go to open_session_check ; 0x43db58
end
if u32[0x47fab0] connection kind == 0     # LAN ; 0x43db5a-0x43db61
    link_kind = 1 ; 0x43db63-0x43db68
else
    link_kind = 2     # modem or serial link (any value other than 0) ; 0x43db6a
end
open_session_check: if u32[0x4b4cac] MPLAYER mode != 0 ; 0x43db6f-0x43db76
    u32[0x47fab4] session of this game = NetMasterGame [0x5748e8]('Game 1' 0x4a1620) ; 0x43db78-0x43db83
    go to wait_for_players ; 0x43db88
end
if u32[0x47fabc] TEN mode == 0 ; 0x43db8d-0x43db94
    if (NetTest [0x5748dc]() & link_kind) == 0     # the link is not there ; 0x43db96-0x43db9e
        if link_kind == 2 ; 0x43dc50-0x43dc53
            MessageBoxShow 0x45a5fc(u32[texts + 0x10] 'Serial Error', u32[texts + 0x14] "Couldn't initialize connection.", 4, 0, 0x481b0c)     # message box ; 0x43dc55-0x43dc69
        else
            MessageBoxShow 0x45a5fc(u32[texts + 0x18] 'Netbios Error', u32[texts + 0x1c] '%s\nOwned by: Nobody', 4, 0, 0x481b0c)     # the text slot past the network texts, shown unformatted ; 0x43dc6b-0x43dc7a
        end
        return 4     # Multi-Player Setup ; 0x43dc7f-0x43dc84
    end
end
u32[0x4dd908] waiting box handle = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program handle, 0x28a0 (dialog 10400, the Initializing Network box), u32[0x4dd8c4] main window, 0x455b24 (dialog procedure), 0) ; 0x43dba4-0x43dbc1
if u32[0x4b4cac] MPLAYER mode == 0 and u32[0x47fabc] TEN mode == 0     # true only for LAN or modem: MPLAYER went to wait_for_players, TEN skips this ; 0x43dbc6-0x43dbda
    if NetInitialize [0x5748e0](u32[0x4dd908] waiting box handle, link_kind) == 0     # failed ; 0x43dbe0-0x43dbef
        if link_kind == 2 ; 0x43dbf5-0x43dbf8
            MessageBoxShow 0x45a5fc(u32[texts + 0x10] 'Serial Error', u32[texts + 0x14] "Couldn't initialize connection.", 4, 0, 0x481b0c) ; 0x43dbfa-0x43dc0e
        else
            MessageBoxShow 0x45a5fc(u32[texts + 0x18] 'Netbios Error', u32[texts + 0x14] "Couldn't initialize connection.", 4, 0, 0x481b0c) ; 0x43dc10-0x43dc1f
        end
        DestroyWindow 0x4659c5(u32[0x4dd908] waiting box handle) ; 0x43dc24-0x43dc2a
        u32[0x4dd908] = 0 ; 0x43dc2f-0x43dc31
        if u32[0x47fabc] TEN mode != 0     # never: this path needs TEN mode 0 ; 0x43dc36-0x43dc3d
            return 0 ; 0x43dc3f-0x43dc41
        end
        return 4     # Multi-Player Setup ; 0x43dc46-0x43dc4b
    end
end
u32[0x47fab4] session of this game = NetMasterGame [0x5748e8]('Game 1' 0x4a1620) ; 0x43dc89-0x43dc94
DestroyWindow 0x4659c5(u32[0x4dd908] waiting box handle)     # closes the Initializing Network box ; 0x43dc99-0x43dc9f
u32[0x4dd908] = 0 ; 0x43dca4-0x43dca6
wait_for_players: i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x28a0 (dialog 10400, the Waiting for More Players box), u32[0x4dd8c4] main window, 0x45a6cc (dialog procedure), 0) ; 0x43dcab-0x43dcc8
if u32[0x47fabc] TEN mode != 0 ; 0x43dcca-0x43dcd1
    if TenCheckMaster [0x57494c]() != 0 ; 0x43dcd3-0x43dcdb
        u8 lock_list[0] = 0 ; 0x43dcdd
        TenAddStringParam [0x574950](address of lock_list, 0x100, ten_names + 0x90 'lock', ten_names + 0x54 'y') ; 0x43dce4-0x43dcfb
        TenGameState [0x574958](address of lock_list) ; 0x43dd01-0x43dd08
    end
end
if result == 1     # OK, or as many players have joined as the player count ; 0x43dd0e-0x43dd0f
    call 0x4466d8()     # sends the setup to the joined computers ; 0x43dd35
    return 15 ; 0x43dd3a
end
if result != 2     # any other result ; 0x43dd11-0x43dd12
    return 15     # without sending the setup ; 0x43dd3a
end
# result 2: Cancel
if u32[0x4b4cac] MPLAYER mode != 0 ; 0x43dd14-0x43dd1b
    return 0     # quit ; 0x43dd1d-0x43dd1f
end
if u32[0x47fabc] TEN mode != 0 ; 0x43dd21-0x43dd28
    return 0     # quit ; 0x43dd2a-0x43dd2c
end
return 4     # Multi-Player Setup ; 0x43dd2e-0x43dd33
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x43dd3f-0x43dd45
```
