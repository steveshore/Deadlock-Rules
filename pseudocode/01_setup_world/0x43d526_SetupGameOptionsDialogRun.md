# 0x43d526 SetupGameOptionsDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d526 |
| Name | SetupGameOptionsDialogRun |
| Range | 0x43d526-0x43d569 67 sha256:6d62c765aec613cfc29c5f1325a0fccce8e1938ebd63963f898cf9ffd4c8f176 |
| System | 1 |
| File | 01_setup_world/0x43d526_SetupGameOptionsDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 1316 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: OK (1) 9 Planet Type; Cancel or any other result 0 (quit) with TEN, else 2 the start menu |
| Reads | 0x47fabc:u32 TEN mode; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 8 (spec F29.3): opens the Game Options dialog (9000, procedure 0x459805); OK goes on to Planet Type, Cancel (and any other result) returns to the start menu, or quits when launched with TEN.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d526-0x43d527
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x2328 (dialog 9000 Game Options), u32[0x4dd8c4] main window, 0x459805 (dialog procedure), 0) ; 0x43d529-0x43d541
if result == 1     # OK                                           ; 0x43d546-0x43d547
    return 9     # Planet Type                                   ; 0x43d54e
    frame pop ebp; ret                                           ; 0x43d553-0x43d554
end
test result == 2, then jump to the Cancel case either way     # Cancel and any other result go the same way ; 0x43d549-0x43d54c
if u32[0x47fabc] TEN mode != 0                                   ; 0x43d555-0x43d55c
    return 0     # quit                                          ; 0x43d55e
    frame pop ebp; ret                                           ; 0x43d560-0x43d561
end
return 2     # the start menu                                    ; 0x43d562
frame pop ebp; ret                                               ; 0x43d567-0x43d568
```
