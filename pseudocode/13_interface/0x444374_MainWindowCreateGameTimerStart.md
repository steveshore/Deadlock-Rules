# 0x444374 MainWindowCreateGameTimerStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444374 |
| Name | MainWindowCreateGameTimerStart |
| Range | 0x444374-0x444389 21 sha256:dd832ca33412070f9b523cd83792cab79151e688f1110d3309b84c2ef1bc825b |
| System | 13 |
| File | 13_interface/0x444374_MainWindowCreateGameTimerStart.md |
| Status | written |
| Build order | 0 |
| Tracker | 1461 |
| Rules | UI U2 |
| Arguments | stdcall ret 4; window:u32@[ebp+8] (the main window) |
| Returns | none (eax holds SetTimer's result, not read) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x465a37 |
| Called by | 0x445199 MainWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Handles the main window's create message: starts the game timer, id 1, every 66 milliseconds, with no timer routine, so its ticks arrive as timer messages.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x444374-0x444375
SetTimer 0x465a37(argument 1, 1, 0x42, 0)     # timer id 1, every 66 milliseconds; no timer routine, so the ticks arrive as WM_TIMER; the result is not tested ; 0x444377-0x444380
frame pop ebp; ret 4                                         ; 0x444385-0x444386
```
