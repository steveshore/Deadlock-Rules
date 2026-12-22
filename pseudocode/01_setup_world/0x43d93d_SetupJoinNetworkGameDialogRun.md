# 0x43d93d SetupJoinNetworkGameDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d93d |
| Name | SetupJoinNetworkGameDialogRun |
| Range | 0x43d93d-0x43d9b2 117 sha256:b2432fa96c50a25e4c2cbe5e5757eedea4c617c64e3af30a38585cc038304a3f |
| System | 1 |
| File | 01_setup_world/0x43d93d_SetupJoinNetworkGameDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 1322 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: OK (1) 13 connect to the game (0x43dd46); Cancel or any other result 4 Multi-Player Setup |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd908:u32 waiting box handle (dialog 10400) |
| Writes | 0x4dd908:u32 waiting box handle (dialog 10400; set to the Initializing Network box, then 0) |
| Random | none |
| Calls | 0x465abb; 0x465ab5; 0x4659c5 |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 11 (spec F29.3): opens the Initializing Network box (dialog 10400, procedure 0x455b24) without waiting, then the Join a Network Game dialog (9200, procedure 0x459d68); after it closes, destroys the box and clears its handle. OK goes on to connect (state 13), anything else returns to Multi-Player Setup.

## How it is used

Reached from Multi-Player Setup (state 4) or the modem configuration (state 6) for Join Game; neither is reached in play (F29.3 .423684).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x43d93d-0x43d940
u32[0x4dd908] waiting box handle = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program handle, 0x28a0 (dialog 10400, the Initializing Network box), u32[0x4dd8c4] main window, 0x455b24 (dialog procedure), 0) ; 0x43d941-0x43d95e
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x23f0 (dialog 9200 Join a Network Game), u32[0x4dd8c4], 0x459d68 (dialog procedure), 0) ; 0x43d963-0x43d980
DestroyWindow 0x4659c5(u32[0x4dd908])     # closes the Initializing Network box ; 0x43d982-0x43d988
u32[0x4dd908] = 0                                                ; 0x43d98d-0x43d98f
if result == 1     # OK: a game was picked                        ; 0x43d994-0x43d995
    return 13     # connect to the game (0x43dd46)               ; 0x43d9a2
    frame pop ebx; pop ebp; ret                                  ; 0x43d9a7-0x43d9a9
end
if result == 2     # Cancel                                       ; 0x43d997-0x43d998
    return 4     # Multi-Player Setup                            ; 0x43d99a
    frame pop ebx; pop ebp; ret                                  ; 0x43d99f-0x43d9a1
end
return 4     # any other result: Multi-Player Setup              ; 0x43d9aa
frame pop ebx; pop ebp; ret                                      ; 0x43d9af-0x43d9b1
```
