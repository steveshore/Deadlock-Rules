# 0x43d8e4 SetupWorldCreationDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d8e4 |
| Name | SetupWorldCreationDialogRun |
| Range | 0x43d8e4-0x43d93d 89 sha256:1ada2ffae11c384f3b6cccbc4b94ac97a86b7377c18ad7d0373cd147c48f22df |
| System | 1 |
| File | 01_setup_world/0x43d8e4_SetupWorldCreationDialogRun.md |
| Status | written |
| Build order | 2 |
| Tracker | 1321 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: OK (1) 10 World Creation again when the memory check answer is Yes, else 15 start the game without a connection or 12 the host session with one; Cancel (2) or any other result 9 Planet Type |
| Reads | 0x47fab0:u32 connection kind (-1 no network); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5; 0x43c89c SetupLargeWorldMemoryCheck |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 10 (spec F29.3 .422966, .423207): opens the World Creation dialog (9750, procedure 0x45ec40); OK runs the large-world memory check (0x43c89c) and then starts the game (15) or, with a network connection, hosts it (12), or stays on World Creation when the player chose to go back; Cancel and any other result return to Planet Type.

## How it is used

Reached from Planet Type (state 9, 0x43d7fc) when Custom is selected.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d8e4-0x43d8e5
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x2616 (dialog 9750 World Creation), u32[0x4dd8c4] main window, 0x45ec40 (dialog procedure), 0) ; 0x43d8e7-0x43d8ff
if result == 1     # OK; the code subtracts 1 and tests for 0        ; 0x43d904-0x43d905
{
    if SetupLargeWorldMemoryCheck 0x43c89c() == 0     # the player answered Yes: go back for a smaller world ; 0x43d90c-0x43d913
    {
        return 10     # World Creation again                      ; 0x43d915
        frame pop ebp; ret                                       ; 0x43d91a-0x43d91b
    }
    i32 next_state = 15     # start the game                     ; 0x43d91c
    if u32[0x47fab0] connection_kind != -1     # a network game: when it is -1 the jump goes to the shared exit and 15 is returned ; 0x43d921-0x43d928
    {
        next_state = next_state - 3     # 12, the host session (0x43d9b2) ; 0x43d92a
        return 12                                                ; 0x43d92e
        frame pop ebp; ret     # returns 12                      ; 0x43d92d-0x43d92e
    }
}
else if result == 2     # Cancel; the code subtracts 1 again and tests for 0 ; 0x43d907-0x43d908
{
    return 9     # Planet Type                                   ; 0x43d92f
    frame pop ebp; ret                                           ; 0x43d934-0x43d935
}
else
{
    next_state = 9     # any other result: Planet Type           ; 0x43d90a, 0x43d936
}
return next_state                                                ; 0x43d93c
frame pop ebp; ret     # returns next_state: 15 after OK without a connection, else 9 ; 0x43d93b-0x43d93c
```
