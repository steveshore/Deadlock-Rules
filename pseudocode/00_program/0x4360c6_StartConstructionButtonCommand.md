# 0x4360c6 StartConstructionButtonCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4360c6 |
| Name | StartConstructionButtonCommand |
| Range | 0x4360c6-0x4360f7 49 sha256:9acf72624a9b2be0a8cc7126da3343bee081a2253e93d99d13cacf085b3fb1cc |
| System | 0 |
| File | 00_program/0x4360c6_StartConstructionButtonCommand.md |
| Status | written |
| Build order | 7 |
| Tracker | 1149 |
| Rules | Appendix: Key code locations + F37.12; F37.4 |
| Arguments | cdecl, no arguments |
| Returns | none (eax holds what 0x436018 left; not set when the view is not the settlement view) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle); 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none (0x436018 writes 0x4d1e74 building type on the mouse pointer) |
| Random | none |
| Calls | 0x465ab5; 0x436018 BuildingChosenPointerPictureAttach |
| Called by | ptr@0x4813a0 |
| Data | dialogs.json |
| Tests |  |

## What it does

The Start Construction toolbar button (id 12): in the settlement view only (0x47fa9c = 1; else it does nothing) it opens dialog 12800 Select Building as a modal box over the main window with procedure 0x45c497 (DialogBoxParamA, initialization parameter 0) and passes the box's end value unchanged to 0x436018, which puts that building type on the pointer unless it is -1 (Cancel, a refused build or a failed dialog); while the tutorial runs the box at every step but 13 and 36 ends before it shows with 0, and that 0 (No Building) goes on the pointer too (spec F37.12 .417751; the type-0 building it then starts: Quirks .845316).

## How it is used

Reached only through the routine cell 0x4813a0 of record 15 of the settlement toolbar list 0x4810a4 (Start Construction, id 12, the only settlement button with that id), run by the toolbar on the left button's release (F37.6); no key or menu command calls it.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x4360c6-0x4360c7
if u32[0x47fa9c] view == 1     # the settlement view only; any other view does nothing ; 0x4360c9-0x4360d0
    # DialogBoxParamA(instance, template, parent, procedure, initialization parameter); the arguments are pushed last to first
    i32 building_type = DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x3200 (12800 Select Building template), u32[0x4dd8c4] main_window, 0x45c497 SelectBuildingDialogProcedure, 0)     # modal: returns the dialog's end value: the chosen type, -1 for Cancel or a failed dialog, 0 when the tutorial refuses the opening ; 0x4360d2-0x4360ea
    BuildingChosenPointerPictureAttach 0x436018(building_type)     # passed unchanged; it skips only -1 ; 0x4360ef-0x4360f0
end
frame pop ebp; ret     # eax holds what the last call left ; 0x4360f5-0x4360f6
```
