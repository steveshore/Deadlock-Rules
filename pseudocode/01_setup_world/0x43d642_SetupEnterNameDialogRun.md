# 0x43d642 SetupEnterNameDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d642 |
| Name | SetupEnterNameDialogRun |
| Range | 0x43d642-0x43d678 54 sha256:a89b8823d2873ddc1016174ecbdd244b0e1988eca8d2452551d9b9adbc94289a |
| System | 1 |
| File | 01_setup_world/0x43d642_SetupEnterNameDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 1318 |
| Rules | F29.3 |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the next setup state: OK (1) 8 Game Options; Cancel or any other result 4 Multi-Player Setup |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x43de1c SetupStateMachineRun |
| Data | dialogs.json |
| Tests |  |

## What it does

Setup state 7 (spec F29.3): opens the Enter Name dialog (8980, procedure 0x43d569); OK goes on to Game Options, anything else returns to Multi-Player Setup.

## How it is used

Reached from Multi-Player Setup (state 4) or the modem configuration (state 6) for Start New Game; neither is reached in play (F29.3 .423684).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d642-0x43d643
i32 result = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x2314 (dialog 8980 Enter Name), u32[0x4dd8c4] main window, 0x43d569 (dialog procedure), 0) ; 0x43d645-0x43d65d
if result == 1     # OK                                           ; 0x43d662-0x43d663
    return 8     # Game Options                                  ; 0x43d66a
    frame pop ebp; ret                                           ; 0x43d66f-0x43d670
end
test result == 2, then jump to the Cancel case either way     # Cancel and any other result go the same way ; 0x43d665-0x43d668
return 4     # Multi-Player Setup                                ; 0x43d671
frame pop ebp; ret                                               ; 0x43d676-0x43d677
```
