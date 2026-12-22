# 0x4536d8 VideoSmackerFunctionNotLoaded
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4536d8 |
| Name | VideoSmackerFunctionNotLoaded |
| Range | 0x4536d8-0x4536db 3 sha256:4bc724f3b1d0caf4fe369c18cba3102e6c4ea057f63fe1587e3973134a7f755e |
| System | 15 |
| File | 15_sound_video/0x4536d8_VideoSmackerFunctionNotLoaded.md |
| Status | written |
| Build order | 0 |
| Tracker | 2501 |
| Rules | UI U11 .160143 |
| Arguments | cdecl, none |
| Returns | i32@eax 0 |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x4a75d0; ptr@0x4a75d4; ptr@0x4a75d8; ptr@0x4a75dc; ptr@0x4a75e0; ptr@0x4a75e4; ptr@0x4a75e8; ptr@0x4a75ec |
| Data | none |
| Tests |  |

## What it does

Returns 0: the stand-in that all eight Smacker pointers 0x4a75d0-0x4a75ec (SmackDoFrame, SmackToBufferRect, SmackNextFrame, SmackOpen, SmackToBuffer, SmackWait, SmackClose, SmackSoundUseMSS) hold in the file until VideoSmackerLibraryLoad 0x45458f fills them from SMACKW32.DLL.

## How it is used

Every caller of those slots removes its own arguments (0x4537eb, 0x453970, 0x4539eb, 0x453a15, 0x453dcc, 0x453fc3, 0x453b01, 0x4541f4, 0x44e577), so the stand-in is safe for each; SmackSoundUseMSS 0x4a75ec keeps it when the platform id is not 0 or 1.

## Pseudocode

```
return 0     # stands in for every SMACKW32.DLL function until 0x45458f loads it ; 0x4536d8
frame ret                                                        ; 0x4536da
```
