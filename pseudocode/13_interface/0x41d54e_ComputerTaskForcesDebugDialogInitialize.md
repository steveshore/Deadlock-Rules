# 0x41d54e ComputerTaskForcesDebugDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d54e |
| Name | ComputerTaskForcesDebugDialogInitialize |
| Range | 0x41d54e-0x41d566 24 sha256:47b82a9fbac4538bd6440d785cfbb2df8e29824e6149befd09ee203c8f10e5e4 |
| System | 13 |
| File | 13_interface/0x41d54e_ComputerTaskForcesDebugDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 661 |
| Rules | UI U6.6 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of dialog 9050 AI Task Forces); start_value:u32@[ebp+0xc] (not read) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x41d32c ComputerTaskForcesDialogTextsFill; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x41d5d4 ComputerTaskForcesDebugDialogProcedure |
| Data | dialogs.json#dialogs.9050 |
| Tests |  |

## What it does

Initializes the AI Task Forces debug dialog (9050): fills its title and task force texts for player 0x470ce4 (0x41d32c) and places the box (0x441339).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x41d54e-0x41d551
ptr dialog = argument 1     # argument 2 is not read         ; 0x41d552
ComputerTaskForcesDialogTextsFill 0x41d32c(dialog)           ; 0x41d555-0x41d556
DialogPlaceCenteredUpperThird 0x441339(dialog)               ; 0x41d55b-0x41d55c
frame pop ebx; pop ebp; ret 8                                ; 0x41d561-0x41d563
```
