# 0x4423ae ResynchingMachinesDialogClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4423ae |
| Name | ResynchingMachinesDialogClose |
| Range | 0x4423ae-0x4423ce 32 sha256:41541e0532d207cca11a752f15244d6642fe5f4941e8de2fe788e6aa49925c14 |
| System | 13 |
| File | 13_interface/0x4423ae_ResynchingMachinesDialogClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 1408 |
| Rules | UI U6.5 |
| Arguments | cdecl; none |
| Returns | none (no caller reads eax) |
| Reads | 0x4dd908:u32 waiting box handle (dialog 10400, modeless; 0 when none is open) |
| Writes | 0x4dd908:u32 waiting box handle (set to 0) |
| Random | none |
| Calls | 0x4659c5 |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x4424e5 NetworkSynchronizationWait; 0x44252a NetworkSynchronizationSingleWait |
| Data | none |
| Tests |  |

## What it does

Destroys the modeless box held in the shared handle 0x4dd908 (after a synchronization, the Re-synching Machines box) and clears the handle; does nothing when no box is open.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x4423ae-0x4423af
if u32[0x4dd908] modeless_box != 0 ; 0x4423b1-0x4423b8
    DestroyWindow 0x4659c5(u32[0x4dd908]) ; 0x4423ba-0x4423c0
    u32[0x4dd908] modeless_box = 0 ; 0x4423c5-0x4423c7
end
frame pop ebp; ret ; 0x4423cc-0x4423cd
```
