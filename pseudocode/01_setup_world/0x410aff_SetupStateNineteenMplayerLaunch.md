# 0x410aff SetupStateNineteenMplayerLaunch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410aff |
| Name | SetupStateNineteenMplayerLaunch |
| Range | 0x410aff-0x410c5f 352 sha256:e14a2bb9263c89ed3a93c1d7ab74d6f0033aeb3865755109e061b91c916c664b |
| System | 1 |
| File | 01_setup_world/0x410aff_SetupStateNineteenMplayerLaunch.md |
| Status | written |
| Build order | 4 |
| Tracker | 436 |
| Rules | F29.3 + F29.2 |
| Arguments | cdecl; none |
| Returns | i32@eax the next setup state: 12 on the game master once the options are read; 15 on another computer once the game arrived; 0 (quit) when NetInitialize fails, the options cannot be read or no game arrived |
| Reads | 0x4af718 menu colors (236 entries of 4 bytes); 0x4dd908:u32 modeless waiting box handle (dialog 10400), passed to NetInitialize; 0x5748e0:ptr NetInitialize of the network library; 0x574920:ptr NetGetNetMode of the network library (1 on the game master); 0x574970:ptr NetGetNumPlayers; 0x47fb48:i32 player count (read back for the limit); 0x4dd928:u32 network game flag; 0x470156 text of the Mplayer Launch Error message |
| Writes | 0x4afc18 live palette entries 10 to 245 (0x3b0 bytes); 0x47fab0:u32 connection kind (2); 0x47fab8:u32 host player (0); 0x47faac:u32 join chosen (0 on the game master, 1 on the others); 0x47fb4c:u32 City Centers to win; 0x47fb58:u32 computer skill level; 0x47fb48:u32 player count (at most 7); 0x47fb50:u32 Random Events option; 0x47fb54:u32 Fast Production option; 0x47fb78:u32 Auto End timer on; 0x47fb80:u32 Last Player timer on; 0x47fb7c:u32 Auto End seconds; 0x47fb84:u32 Last Player seconds; 0x47fb88:u32 racial abilities option; 0x47f3c4:i32 Planet Type selection; 0x47fb5c:u32 computer flags; 0x47fb60 20 bytes of world settings 0x47fb60-0x47fb74 (world seeds 1 and 2, territory count, width, height, Terrain Color, terrain sliders, territory size) |
| Random | none |
| Calls | 0x45f2dc; 0x439bc0 PaletteRebuildAndMainWindowInvalidate; indirect@0x410b2d; indirect@0x410b4c; 0x410aa8 RegistryValueRead; 0x45a5fc MessageBoxShow; indirect@0x410bb2; 0x43cc73 WaitingForGameDialogShowUntilGameStarts |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | palette.csv |
| Tests |  |

## What it does

Setup state 19, a game launched from Mplayer (F29.3): loads the menu colors, starts the network library (NetInitialize; on failure quit), sets connection kind 2 and host player 0. The game master reads the 68-byte DEADLOCK_OPTIONS value from HKEY_LOCAL_MACHINE\Software\Mpath\Mplayer\TEMP (F29.2) into the game options, the player count being the value's third number + the network player count, at most 7, and the last 20 bytes the world settings, and goes to state 12 (on a read failure a Mplayer Launch Error box, then quit); every other computer waits in the Waiting for Game box (0x43cc73) and goes to state 15 when the game arrived, else quits.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x48; push ebx           ; 0x410aff-0x410b05
ptr options = address of local_0x48     # 68-byte buffer for the registry value DEADLOCK_OPTIONS ; 0x410b06
call 0x45f2dc(0x4afc18, 0x4af718, 0x3b0)     # C runtime copy: the menu colors to live palette entries 10 to 245 ; 0x410b09-0x410b1d
PaletteRebuildAndMainWindowInvalidate 0x439bc0()     # palette refresh and repaint ; 0x410b20
i32 started = call through u32[0x5748e0](u32[0x4dd908], 8)     # NetInitialize(modeless waiting box handle, 8) ; 0x410b25-0x410b2d
if started == 0                                                  ; 0x410b33-0x410b35
    return 0     # setup state 0: quit                           ; 0x410c58
end
u32[0x47fab0] = 2     # connection kind                          ; 0x410b3b
u32[0x47fab8] = 0     # host player                              ; 0x410b45-0x410b47
i32 master = call through u32[0x574920]()     # NetGetNetMode: 1 on the game master ; 0x410b4c
if master - 1 != 0     # not the game master                     ; 0x410b52-0x410b53
    u32[0x47faac] = 1     # join chosen                          ; 0x410c35
    WaitingForGameDialogShowUntilGameStarts 0x43cc73()     # Waiting for Game box and network wait loop ; 0x410c3f
    if u32[0x4dd928] != 0     # network game flag: the game arrived ; 0x410c44-0x410c4b
        return 15     # setup state 15                           ; 0x410c51-0x410c56
    end
    return 0     # setup state 0: quit                           ; 0x410c4d-0x410c4f
end
u32[0x47faac] = 0     # join chosen                              ; 0x410b59-0x410b5b
u32 size = 0x44     # local_0x4, size of the buffer in bytes (68) ; 0x410b60
i32 failed = call 0x410aa8(0x80000002, 0x470114 "Software\Mpath\Mplayer\TEMP", 0x470130 "DEADLOCK_OPTIONS", options, address of size)     # registry read, HKEY_LOCAL_MACHINE; not 0 on failure ; 0x410b67-0x410b7b
if failed != 0                                                   ; 0x410b80-0x410b82
    MessageBoxShow 0x45a5fc(0x470141 "Mplayer Launch Error", 0x470156 "Unable to load Deadlock on Mplayer game options from registry! ...", 4, 0, 0x481adc)     # message box; 0x481adc frame record 0 of group 014 ; 0x410b84-0x410b97
    return 0     # setup state 0: quit                           ; 0x410b9c-0x410b9e
end
u32[0x47fb4c] = u32[options + 0]     # City Centers to win       ; 0x410ba3-0x410ba5
u32[0x47fb58] = u32[options + 4]     # computer skill level      ; 0x410baa-0x410bad
i32 network_players = call through u32[0x574970]()     # NetGetNumPlayers ; 0x410bb2
u32[0x47fb48] = network_players + u32[options + 8]     # player count ; 0x410bb8-0x410bbb
if i32[0x47fb48] > 7 (signed), u32[0x47fb48] = 7     # no lower limit ; 0x410bc0-0x410bc9
u32[0x47fb50] = u32[options + 0xc]     # Random Events option    ; 0x410bd3-0x410bd6
u32[0x47fb54] = u32[options + 0x10]     # Fast Production option ; 0x410bdb-0x410bde
u32[0x47fb78] = u32[options + 0x14]     # Auto End timer on      ; 0x410be3-0x410be6
u32[0x47fb80] = u32[options + 0x18]     # Last Player timer on   ; 0x410beb-0x410bee
u32[0x47fb7c] = u32[options + 0x1c]     # Auto End seconds       ; 0x410bf3-0x410bf6
u32[0x47fb84] = u32[options + 0x20]     # Last Player seconds    ; 0x410bfb-0x410bfe
u32[0x47fb88] = u32[options + 0x24]     # racial abilities option ; 0x410c03-0x410c06
u32[0x47f3c4] = u32[options + 0x28]     # Planet Type selection  ; 0x410c0b-0x410c0e
u32[0x47fb5c] = u32[options + 0x2c]     # computer flags         ; 0x410c13-0x410c16
call 0x45f2dc(0x47fb60, options + 0x30, 0x14)     # C runtime copy: 20 bytes of world settings (seeds 1 and 2, territory count, width, height, Terrain Color, sliders) ; 0x410c1b-0x410c2b
return 12     # setup state 12: open the session and wait for players ; 0x410c2e-0x410c33
frame pop ebx; mov esp, ebp; pop ebp; ret     # returns the next setup state in eax ; 0x410c5a-0x410c5e
```
