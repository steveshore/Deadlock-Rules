# 0x430a1d PointerPictureRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430a1d |
| Name | PointerPictureRemove |
| Range | 0x430a1d-0x430a38 27 sha256:ee5e0f95fd30c99ccf2a269f517736f67c26ae1f2c48604b58478047d3d3da9f |
| System | 13 |
| File | 13_interface/0x430a1d_PointerPictureRemove.md |
| Status | written |
| Build order | 4 |
| Tracker | 1041 |
| Rules | UI U3.3 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4d1e20:address of the pointer picture record, 40 bytes (the address is passed only) |
| Writes | 0x4d1e20-0x4d1e48: the pointer picture record, 40 bytes, set to 0 |
| Random | none |
| Calls | 0x430728 PointerPictureBackgroundRestore; 0x45f34c |
| Called by | 0x4253ce MapAreaLayOutAgainAndRedraw; 0x430a38 PointerPictureDrop; 0x430a66 PointerPictureAttach; 0x435b18 WorldAndSettlementViewSwitch; 0x43a978 PanelPictureListItemDrawOnDeviceContext; 0x43acea PaintingDrawInOwnerDrawnControl; 0x43b39b PaintingDrawCenteredFromFile; 0x43b9d9 HelpDialogOpenAtEntry; 0x4444c2 PointerPictureRemoveAndBalloonHelpClose; 0x44d167 MessagePictureWindowMake; 0x4546ad AdvisorClipStillPictureShow |
| Data | none |
| Tests |  |

## What it does

Puts back what lay under the picture on the pointer and clears the whole 40-byte record 0x4d1e20, so no picture is on the pointer; the drop routine is not run.

## How it is used

0x430a38 runs the drop routine itself after this call; every other caller lets the picture go without it (deactivation, Esc, zoom, relayout, and the routines that load a frame into the shared buffer 0x4e11a8).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x430a1d-0x430a1e
PointerPictureBackgroundRestore 0x430728()     # puts back what lay under the picture (nothing when nothing is saved) ; 0x430a20
call 0x45f34c(0x4d1e20, 0, 0x28)     # C runtime memset: the whole pointer picture record, 40 bytes, to 0; cdecl, the caller removes the arguments ; 0x430a25-0x430a33
frame pop ebp; ret                                               ; 0x430a36-0x430a37
```
