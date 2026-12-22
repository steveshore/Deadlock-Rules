# 0x44d44d TutorialMessageShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44d44d |
| Name | TutorialMessageShow |
| Range | 0x44d44d-0x44d4b6 105 sha256:08d3e7779dacc0c615abba1d7586e53c73f1a047a07f2a027bb16a64a6eeea05 |
| System | 13 |
| File | 13_interface/0x44d44d_TutorialMessageShow.md |
| Status | written |
| Build order | 1 |
| Tracker | 1709 |
| Rules | F37.12 |
| Arguments | stdcall ret 4; record:i32@[ebp+8] (tutorial step-table record number, 5 to 51, pushed as a constant by the step machine 0x44d4c6, or the last record 0x499c2c from 0x44d4b6 and the 300-tick repeat) |
| Returns | i32@eax the tutorial flag 0x499c20: 0 when no tutorial runs (nothing shown) or when End Tutorial was pressed in the box |
| Reads | 0x499c20:u32 tutorial runs; 0x4dd8bc:u32 program handle |
| Writes | 0x499c24:u32 tutorial ticks since the last message (set to 0 before and after the box); 0x499c28:u32 tutorial message box open (1 while the box is open, then 0); 0x499c2c:i32 last tutorial message record (the record, after the box closes) |
| Random | none |
| Calls | 0x42621e BalloonHelpClose; 0x46598f; 0x465ab5; 0x4542a7 AdvisorClipWindowClose |
| Called by | 0x44d4b6 TutorialLastMessageShowAgain; 0x44d4c6 TutorialStepCheckAndAdvance |
| Data | none |
| Tests |  |

## What it does

In the tutorial, closes any balloon help, shows the Oolan's Advice box (dialog 10200, procedure 0x44d2cf, owned by the active window) for one step-table record, closes the advisor clip window afterwards, and records the record as the last message with the tick counter reset; returns the tutorial flag, read again after the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x44d44d-0x44d450
i32 record = argument 1     # tutorial step-table record number ; 0x44d451
if u32[0x499c20] == 0     # tutorial runs ; 0x44d454-0x44d45b
    return 0     # no tutorial: nothing is shown               ; 0x44d45d-0x44d45f
end
BalloonHelpClose 0x42621e()                                    ; 0x44d461
u32[0x499c28] = 1     # tutorial message box open             ; 0x44d466
u32[0x499c24] = 0     # ticks since the last message          ; 0x44d470-0x44d472
DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x27d8, GetActiveWindow 0x46598f(), 0x44d2cf, record)     # program handle; dialog 10200 "Oolan's Advice"; procedure 0x44d2cf gets the record as its parameter; GetActiveWindow is called after the record and procedure are pushed ; 0x44d477-0x44d48e
AdvisorClipWindowClose 0x4542a7()                              ; 0x44d493
u32[0x499c24] = 0                                              ; 0x44d498-0x44d49a
u32[0x499c2c] = record     # last tutorial message record, shown again after 300 ticks or on a refused action ; 0x44d49f
u32[0x499c28] = 0     # the box is closed                     ; 0x44d4a5-0x44d4a7
return u32[0x499c20]     # read again: 0 when End Tutorial was pressed in the box ; 0x44d4ac
frame pop ebx; pop ebp; ret 4                                  ; 0x44d4b1-0x44d4b3
```
