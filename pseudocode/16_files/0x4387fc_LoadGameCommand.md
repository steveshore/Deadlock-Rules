# 0x4387fc LoadGameCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4387fc |
| Name | LoadGameCommand |
| Range | 0x4387fc-0x43883b 63 sha256:69ba6a9760c8aae768e07ba8d0cb1ef69e0c51fbe86765cd82b2a38ed16f5f6e |
| System | 16 |
| File | 16_files/0x4387fc_LoadGameCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 1208 |
| Rules | F29.3; F37.1; UI U1.2 |
| Arguments | cdecl; none |
| Returns | i32@eax in a network game the result of 0x410651; else 0 when the file dialog is canceled, otherwise the result of the load 0x438579 (1 when loaded); setup state 14 starts the game when it is not 0, the command switch does not read it |
| Reads | 0x4dd928:u32 network game flag; 0x4dd920:u32 local player number |
| Writes | none |
| Random | none |
| Calls | 0x410651 NetworkLoadSavedGamePickSendAndLoad; 0x43834f SavedGameFileNameDialog; 0x446dd6 NetworkSessionDropPlayer; 0x438579 SavedGameFileRead |
| Called by | 0x43ddcd SetupStateFourteenLoadGame; 0x444b09 MainWindowCommand |
| Data | menus_keys.json#commands |
| Tests |  |

## What it does

The Load Game command: in a network game it hands over to the network load 0x410651, which sends the chosen file to the other players; otherwise it opens the load file dialog (0x43834f(0)), stops with 0 when no file is chosen, calls 0x446dd6(local player, 1) and loads the file with 0x438579(name, 1).

## How it is used

Called by the start menu's Load Game (setup state 14, 0x43dde4) and by command 120 File: Load Game (0x444e26, after the Save Game prompt).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x4387fc-0x4387ff
if u32[0x4dd928] != 0     # network game flag                    ; 0x438800-0x438807
    return NetworkLoadSavedGamePickSendAndLoad 0x410651()     # network Load Game: picks the file and sends it to the other players, then loads it ; 0x438809
    frame pop ebx; pop ebp; ret                                  ; 0x43880e-0x438810
end
ptr file_name = SavedGameFileNameDialog 0x43834f(0)     # 0 = the load dialog; 0 when canceled ; 0x438811-0x438818
if file_name == 0                                                ; 0x43881a-0x43881c
    return 0                                                     ; 0x43881e
    frame pop ebx; pop ebp; ret                                  ; 0x438820-0x438822
end
NetworkSessionDropPlayer 0x446dd6(u32[0x4dd920], 1)     # local player; called though no network game is running ; 0x438823-0x43882b
return SavedGameFileRead 0x438579(file_name, 1)     # the load; 1 = from Load Game ; 0x438830-0x438833
frame pop ebx; pop ebp; ret                                      ; 0x438838-0x43883a
```
