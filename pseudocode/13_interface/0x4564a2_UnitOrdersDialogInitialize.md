# 0x4564a2 UnitOrdersDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4564a2 |
| Name | UnitOrdersDialogInitialize |
| Range | 0x4564a2-0x456535 147 sha256:2dc52bcf02ec16ddde99a9f883d21236baa0524c1add762955cdfffd95f1291c |
| System | 13 |
| File | 13_interface/0x4564a2_UnitOrdersDialogInitialize.md |
| Status | written |
| Build order | 5 |
| Tracker | 1912 |
| Rules | U10 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Unit Orders dialog 12900); unit:ptr@[ebp+0xc] (unit record, the dialog's parameter from DialogBoxParamA at 0x4350c2 or 0x458571) |
| Returns | none (eax holds what DialogPlaceCenteredUpperThird 0x441339 leaves; the procedure 0x4567a7 returns 1) |
| Reads | 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step (26 is the step that allows Unit Orders); 0x57e9c8:u32 group orders flag (read back after it is set); the Alt key state (GetKeyState 0x12, bit 15) |
| Writes | 0x57e9c8:u32 group orders flag (1 when Alt is held as the dialog opens outside the tutorial, else 0); 0x499c38:u32 dialog open for the tutorial (4 Unit Orders, set in every case); 0x57e9cc:ptr orders dialog's unit record (the unit argument); dialog control 10 (name box: 'Group orders' and disabled, in group orders only); the other controls through UnitOrdersDialogControlsFill 0x45615a |
| Random | none |
| Calls | 0x46596b; 0x44d4b6 TutorialLastMessageShowAgain; 0x4659a7; 0x465a55; 0x465a61; 0x4659ad; 0x45615a UnitOrdersDialogControlsFill; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x4567a7 UnitOrdersDialogProcedure |
| Data | dialogs.json; strings.json#tables.code_literals |
| Tests |  |

## What it does

Opens the Unit Orders dialog (12900): sets the group orders flag when Alt is held and no tutorial runs, closes the dialog at once (after showing the last tutorial message again) when the tutorial runs and the current step is not 26, keeps the unit record, writes 'Group orders' into the disabled name box for group orders, fills the controls (0x45615a) and places the dialog centered in the upper third of the screen (0x441339).

## How it is used

The WM_INITDIALOG step of the Unit Orders procedure 0x4567a7, which the world view's double-click on a unit 0x434fc5 and the Statistics dialog's double-click on one of the colony's units 0x4584b5 open with the unit record as the parameter.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi               ; 0x4564a2-0x4564a6
u32 dialog = argument 1     # the Unit Orders dialog window      ; 0x4564a7
u32 group_orders = 1                                             ; 0x4564aa
if u32[0x499c20] != 0 or (GetKeyState 0x46596b(0x12) & 0x8000) == 0     # tutorial runs (GetKeyState is then not called), or Alt (VK_MENU) is not held now: bit 15 of the 16-bit answer, tested as bit 7 of ah ; 0x4564af-0x4564c2
    group_orders = group_orders - 1     # 0: orders for this unit only ; 0x4564c4
end
u32[0x57e9c8] = group_orders     # group orders flag             ; 0x4564c5
if u32[0x499c20] != 0 and u32[0x499c34] != 0x1a     # tutorial runs and the current tutorial step is not 26 ; 0x4564cb-0x4564dc
    TutorialLastMessageShowAgain 0x44d4b6()                      ; 0x4564de
    EndDialog 0x4659a7(dialog, 0)     # the dialog is closed as soon as it would show; the steps below still run ; 0x4564e3-0x4564e6
end
u32[0x499c38] = 4     # dialog open for the tutorial: 4 Unit Orders ; 0x4564eb
u32[0x57e9cc] = argument 2     # orders dialog's unit record (the dialog's parameter) ; 0x4564f5-0x4564f8
if u32[0x57e9c8] != 0     # group orders flag                  ; 0x4564fd-0x456504
    SetDlgItemTextA 0x465a55(dialog, 10, 0x4aef7c)     # name box: 'Group orders' ; 0x456506-0x45650e
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 10), 0)     # the name box is disabled ; 0x456513-0x45651e
end
UnitOrdersDialogControlsFill 0x45615a(dialog)                   ; 0x456523-0x456524
DialogPlaceCenteredUpperThird 0x441339(dialog)                  ; 0x456529-0x45652a
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x45652f-0x456532
```
