# 0x43d4e7 SetupModemConfigurationDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d4e7 |
| Name | SetupModemConfigurationDialogRun |
| Range | 0x43d4e7-0x43d526 63 sha256:984280d880bbd03b85989047ff95a2dc771a4be69dd46b8cb8f0f4c4acbdbda8 |
| System | 1 |
| File | 01_setup_world/0x43d4e7_SetupModemConfigurationDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 1315 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: Cancel (2) 4 Multi-Player Setup; any other result 7 Enter Name, or 11 Join a Network Game when Join was chosen |
| Reads | 0x47faac:u32 join chosen; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 6 (spec F29.3): opens the Modem / Serial Link configuration dialog (9100, procedure 0x459ce7); Cancel returns to Multi-Player Setup, any other result goes on to Enter Name for a new game or to Join a Network Game when Join was chosen.

## How it is used

Reached from Multi-Player Setup (state 4, 0x43d43f) with the modem connection; that state is not reached in play (F29.3 .423684).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d4e7-0x43d4e8
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x238c (dialog 9100 Modem / Serial Link configuration), u32[0x4dd8c4] main window, 0x459ce7 (dialog procedure), 0) ; 0x43d4ea-0x43d502
if result == 2     # Cancel                                       ; 0x43d507-0x43d50a
    return 4     # Multi-Player Setup                            ; 0x43d50c
    frame pop ebp; ret                                           ; 0x43d511-0x43d512
end
i32 next_state = 7     # Enter Name (start a new game)            ; 0x43d513
if u32[0x47faac] join chosen != 0                                ; 0x43d518-0x43d51f
    next_state = next_state + 4     # 11, Join a Network Game     ; 0x43d521
end
return next_state                                                ; 0x43d525
frame pop ebp; ret     # returns next_state                      ; 0x43d524-0x43d525
```
