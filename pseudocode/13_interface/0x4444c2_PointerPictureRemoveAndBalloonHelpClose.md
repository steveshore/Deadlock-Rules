# 0x4444c2 PointerPictureRemoveAndBalloonHelpClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4444c2 |
| Name | PointerPictureRemoveAndBalloonHelpClose |
| Range | 0x4444c2-0x4444d1 15 sha256:a852a8d5a1798020d6b6c0955c73852c59ea2e5bfec644d7bdc312989b7529a3 |
| System | 13 |
| File | 13_interface/0x4444c2_PointerPictureRemoveAndBalloonHelpClose.md |
| Status | written |
| Build order | 5 |
| Tracker | 1466 |
| Rules | UI U2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; 0x42621e BalloonHelpClose |
| Called by | 0x4444d1 MouseModeCancelAndMoviesClose; 0x44452d MainWindowActivationChanged |
| Data | none |
| Tests |  |

## What it does

Takes any picture off the pointer without running its drop routine (0x430a1d) and closes the balloon help window (0x42621e).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4444c2-0x4444c3
PointerPictureRemove 0x430a1d()     # without running the picture's drop routine ; 0x4444c5
BalloonHelpClose 0x42621e()                                  ; 0x4444ca
frame pop ebp; ret                                           ; 0x4444cf-0x4444d0
```
