# 0x43846e SavedGameFileWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43846e |
| Name | SavedGameFileWrite |
| Range | 0x43846e-0x438579 267 sha256:d729428a976be32bdcc814c73a9e6366c0a06e84c5b54ed34de433d8a7a769be |
| System | 16 |
| File | 16_files/0x43846e_SavedGameFileWrite.md |
| Status | written |
| Build order | 3 |
| Tracker | 1206;203 |
| Rules | Appendix: Save file layout; F23.2 |
| Arguments | stdcall ret 8; name:ptr@[ebp+8] (path of the save file; 0 = ask for it with the save dialog 0x43834f(1)); retry:u32@[ebp+0xc] (0 from the autosave 0x4432eb: a failure just returns 0; 1 from the other callers: a failure asks Save Game Error; Yes and No both end with 0) |
| Returns | i32@eax 1 when every block was written; 0 when the dialog was canceled, or on a failure, whatever retry is and whatever is answered |
| Reads | 0x4a17f0:u32 pointer to the text "Save Game Error" (message box title); 0x4a17f4:u32 pointer to the text "Unable to save current game. Would you like to try again?"; 0x481adc:ptr frame record 0 of the 64 x 64 frame table of sprite group 014 (the message box picture, passed on) |
| Writes | 0x4d2adc:u32 saved flag (set to 1 before the file is opened, also when the save then fails; the id block writer 0x4373dc writes it into the file) |
| Random | none |
| Calls | 0x43834f SavedGameFileNameDialog; 0x46582d; 0x4373dc SaveFileIdentifierBlockWrite; 0x4374c9 SaveFileGameHeaderBlockWrite; 0x43768a SaveFileWorldSeedsBlockWrite; 0x4376c6 SaveFilePlayerRecordsBlockWrite; 0x437721 SaveFileRaceTableBlockWrite; 0x437763 SaveFileTechnologiesBlockWrite; 0x437831 SaveFileMessageLogBlockWrite; 0x437992 SaveFileWorldCellsBlockWrite; 0x437a58 SaveFileBuildingsBlockWrite; 0x437be7 SaveFileUnitsBlockWrite; 0x437dbe SaveFileTerritoriesBlockWrite; 0x4380d8 SaveFileComputerPlayersBlockWrite; 0x46590b; 0x45a5fc MessageBoxShow; 0x43846e SavedGameFileWrite |
| Called by | 0x435c8f NewGameCommand; 0x43846e SavedGameFileWrite; 0x44214a ResynchingMachinesDialogProcedure; 0x442dd1 MainRoutineAndTurnLoop; 0x4443b5 MainWindowCloseConfirmAndQuit; 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Saves the game (Appendix Save file layout .498032): takes the name from the save dialog when none is given, sets the saved flag 0x4d2adc, opens the file with CreateFileA (write access, OPEN_ALWAYS, so a longer old file keeps its tail) and calls the twelve block writers in file order, stopping at the first that returns 0. On success it closes the file and returns 1; on any failure it closes the handle and, when retry is not 0, shows the Save Game Error box (Yes and No), then returns 0. The code compares the answer with 6 and would then call itself again with the same name argument and retry 1, but the box returns 1 for Yes and 2 for No (0x45a2cc-0x45a2db), so that call never runs: Yes does the same as No.

## How it is used

The autosave before each turn's resolve (0x4432eb in the main routine) passes AUTOSAVE.SAV and retry 0; the Save Game command and the save prompts pass no name and retry 1 (F23.2, .498032).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x43846e-0x438472
ptr name = argument 1     # the file path; 0 = ask for it with the save dialog ; 0x438473
ptr path = name                                               ; 0x438476
if name == 0                                                  ; 0x438478-0x43847a
    path = SavedGameFileNameDialog 0x43834f(1)     # 1 = save dialog; 0 when canceled ; 0x43847c-0x43847e
end
if path == 0                                                  ; 0x438483-0x438485
    return 0     # no name: nothing is written, no retry box   ; 0x438487-0x438489
end
u32[0x4d2adc] saved_flag = 1     # set before the file is opened, kept on failure ; 0x43848e
# CreateFileA(path, GENERIC_WRITE 0x40000000, no sharing 0, no security 0, OPEN_ALWAYS 4, FILE_FLAG_SEQUENTIAL_SCAN 0x8000000, no template 0); arguments pushed last to first
u32 file = CreateFileA 0x46582d(path, 0x40000000, 0, 0, 4, 0x8000000, 0)     # OPEN_ALWAYS keeps an existing file's bytes ; 0x438498-0x4384b0
if file != -1     # INVALID_HANDLE_VALUE                       ; 0x4384b2-0x4384b5
    # each block writer returns 0 on a failed write; the first 0 stops the chain and goes to failed
    if SaveFileIdentifierBlockWrite 0x4373dc(file) == 0, go to failed     # block 1 ; 0x4384b7-0x4384bf
    if SaveFileGameHeaderBlockWrite 0x4374c9(file) == 0, go to failed     # block 2 ; 0x4384c1-0x4384c9
    if SaveFileWorldSeedsBlockWrite 0x43768a(file) == 0, go to failed     # block 3 ; 0x4384cb-0x4384d3
    if SaveFilePlayerRecordsBlockWrite 0x4376c6(file) == 0, go to failed     # block 4 ; 0x4384d5-0x4384dd
    if SaveFileRaceTableBlockWrite 0x437721(file) == 0, go to failed     # block 5 ; 0x4384df-0x4384e7
    if SaveFileTechnologiesBlockWrite 0x437763(file) == 0, go to failed     # block 6 ; 0x4384e9-0x4384f1
    if SaveFileMessageLogBlockWrite 0x437831(file) == 0, go to failed     # block 7 ; 0x4384f3-0x4384fb
    if SaveFileWorldCellsBlockWrite 0x437992(file) == 0, go to failed     # block 8 ; 0x4384fd-0x438505
    if SaveFileBuildingsBlockWrite 0x437a58(file) == 0, go to failed     # block 9, buildings ; 0x438507-0x43850f
    if SaveFileUnitsBlockWrite 0x437be7(file) == 0, go to failed     # block 10, units ; 0x438511-0x438519
    if SaveFileTerritoriesBlockWrite 0x437dbe(file) == 0, go to failed     # block 11 ; 0x43851b-0x438523
    if SaveFileComputerPlayersBlockWrite 0x4380d8(file) != 0     # block 12, computer players ; 0x438525-0x43852d
        CloseHandle 0x46590b(file)                            ; 0x438568-0x438569
        return 1     # every block written                     ; 0x43856e
    end
end
failed: CloseHandle 0x46590b(file)     # also called with -1 when the file could not be opened ; 0x43852f-0x438530
if retry != 0     # u32 retry = argument 2: 0 from the autosave, 1 from the other callers ; 0x438535-0x438539
    # message box: title u32[0x4a17f0] "Save Game Error", text u32[0x4a17f4] "Unable to save current game. Would you like to try again?", style 0x18 (Yes and No), picture 0x481adc
    i32 answer = MessageBoxShow 0x45a5fc(u32[0x4a17f0], u32[0x4a17f4], 0x18, 0, 0x481adc) ; 0x43853b-0x438550
    if answer == 6     # meant as Yes, but the box returns 1 for Yes and 2 for No: never true                          ; 0x438555-0x438558
        return SavedGameFileWrite 0x43846e(name, 1)     # never reached; the same name again, retry 1 ; 0x43855a-0x438562
    end
end
return 0                                                      ; 0x438564-0x438566
frame pop esi; pop ebx; pop ebp; ret 8                        ; 0x438573-0x438576
```
