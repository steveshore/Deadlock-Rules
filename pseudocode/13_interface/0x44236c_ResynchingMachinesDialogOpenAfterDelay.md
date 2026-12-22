# 0x44236c ResynchingMachinesDialogOpenAfterDelay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44236c |
| Name | ResynchingMachinesDialogOpenAfterDelay |
| Range | 0x44236c-0x4423ae 66 sha256:3ce729708fe17811d0761d932c83fb889320897099207532c83b803594a4ac91 |
| System | 13 |
| File | 13_interface/0x44236c_ResynchingMachinesDialogOpenAfterDelay.md |
| Status | written |
| Build order | 0 |
| Tracker | 1407 |
| Rules | UI U6.5 |
| Arguments | cdecl; none |
| Returns | none (no caller reads eax) |
| Reads | 0x4dd908:u32 waiting box handle (dialog 10400, modeless; 0 when none is open); 0x5720e8:u32 start time of the network synchronization, in milliseconds; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x4dd908:u32 waiting box handle (the new box) |
| Random | none |
| Calls | 0x465b81; 0x465abb |
| Called by | 0x4423ce NetworkSynchronizationWaitLoop |
| Data | dialogs.json |
| Tests |  |

## What it does

Opens the modeless Re-synching Machines box (dialog 10400) once more than 750 milliseconds have passed since the synchronization started, unless another box is already open in the shared handle 0x4dd908.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x44236c-0x44236d
if u32[0x4dd908] modeless_box == 0     # no waiting box is open ; 0x44236f-0x442376
    i32 waited = timeGetTime 0x465b81() - u32[0x5720e8] synchronization_start_time     # milliseconds; wraps ; 0x442378-0x44237d
    if waited > 750 (signed) ; 0x442383-0x442388
        u32[0x4dd908] modeless_box = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program_handle, 0x28a0, u32[0x4dd8c4] main_window, 0x44214a, 0)     # dialog 10400 as the Re-synching Machines box, procedure ResynchingMachinesDialogProcedure 0x44214a; modeless ; 0x44238a-0x4423a7
    end
end
frame pop ebp; ret ; 0x4423ac-0x4423ad
```
