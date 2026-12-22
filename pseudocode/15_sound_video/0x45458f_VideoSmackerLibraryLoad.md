# 0x45458f VideoSmackerLibraryLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45458f |
| Name | VideoSmackerLibraryLoad |
| Range | 0x45458f-0x454694 261 sha256:0f021279843f1dbdfa4ea9de724b3ddd4d07e64d89d404649c60c4173a7c949e |
| System | 15 |
| File | 15_sound_video/0x45458f_VideoSmackerLibraryLoad.md |
| Status | written |
| Build order | 1 |
| Tracker | 1871;165 |
| Rules | Appendix: Developer labels |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x4d1c8c:u32 platform id (set by 0x4303ce; always 1 in this exe); 0x57e998:u32 SMACKW32.DLL module handle; 0x4a7638 text block of the Smacker names ('%s.SMK', then SMACKW32.DLL at +0x54 and the function names at +0x61 to +0xc3) |
| Writes | 0x57e998:u32 SMACKW32.DLL module handle; 0x4a75d0:ptr SmackDoFrame; 0x4a75d4:ptr SmackToBufferRect; 0x4a75d8:ptr SmackNextFrame; 0x4a75dc:ptr SmackOpen; 0x4a75e0:ptr SmackToBuffer; 0x4a75e4:ptr SmackWait; 0x4a75e8:ptr SmackClose; 0x4a75ec:ptr SmackSoundUseMSS (platform id 0 or 1 only) |
| Random | none |
| Calls | 0x4303ce WindowsVersionReadAndDescribe; 0x46586f; 0x465845 |
| Called by | 0x440c75 ScreenSizeReadAndLibrariesLoad; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Reads the Windows version (0x4303ce), loads SMACKW32.DLL when the platform id is 0, 1 or 2, and when the library loaded sets the seven Smacker pointers 0x4a75d0-0x4a75e8 from it, and SmackSoundUseMSS 0x4a75ec as well when the platform id is 0 or 1. A function that is not found is stored as 0; when the library does not load the pointers are left as they were.

## How it is used

Called twice at start-up: in the screen set-up 0x440c75 (0x440cd2, main routine call 7) and again at 0x44303a (developer label LoadSmacker), just after 0x454694 freed the library loaded the first time (label FreeSmacker).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45458f-0x454593
ptr library = 0x57e998     # SMACKW32.DLL module handle cell     ; 0x454594
ptr names = 0x4a7638     # text block: '%s.SMK', then the library and function names ; 0x454599
WindowsVersionReadAndDescribe 0x4303ce()     # Windows version: sets the platform id 0x4d1c8c (always 1 in this exe) ; 0x45459e
if u32[0x4d1c8c] == 0     # platform id                          ; 0x4545a3-0x4545aa
    u32[library] = LoadLibraryA 0x46586f(names + 0x54 "SMACKW32.DLL") ; 0x4545ac-0x4545b7
else if u32[0x4d1c8c] == 1                                       ; 0x4545b9-0x4545c0
    u32[library] = LoadLibraryA 0x46586f(names + 0x54 "SMACKW32.DLL") ; 0x4545c2-0x4545cd
else if u32[0x4d1c8c] == 2                                       ; 0x4545cf-0x4545d6
    u32[library] = LoadLibraryA 0x46586f(names + 0x54 "SMACKW32.DLL") ; 0x4545d8-0x4545e1
end
# any other platform id leaves the handle cell as it was
if u32[library] == 0     # no library loaded                    ; 0x4545e3
    return     # jumps to the frame exit; the eight pointers keep what they held ; 0x4545e6
end
u32[0x4a75d0] = GetProcAddress 0x465845(u32[library], names + 0x61 "_SmackDoFrame")     # 0 when not found ; 0x4545ec-0x4545f7
u32[0x4a75d4] = GetProcAddress 0x465845(u32[library], names + 0x6f "_SmackToBufferRect") ; 0x4545fc-0x454607
u32[0x4a75d8] = GetProcAddress 0x465845(u32[library], names + 0x82 "_SmackNextFrame") ; 0x45460c-0x45461a
u32[0x4a75dc] = GetProcAddress 0x465845(u32[library], names + 0x92 "_SmackOpen") ; 0x45461f-0x45462d
u32[0x4a75e0] = GetProcAddress 0x465845(u32[library], names + 0x9d "_SmackToBuffer") ; 0x454632-0x454640
u32[0x4a75e4] = GetProcAddress 0x465845(u32[library], names + 0xac "_SmackWait") ; 0x454645-0x454653
u32[0x4a75e8] = GetProcAddress 0x465845(u32[library], names + 0xb7 "_SmackClose") ; 0x454658-0x454666
if u32[0x4d1c8c] == 1 or u32[0x4d1c8c] == 0                      ; 0x45466b-0x45467b
    u32[0x4a75ec] = GetProcAddress 0x465845(u32[library], names + 0xc3 "_SmackSoundUseMSS") ; 0x45467d-0x45468b
end
frame pop esi; pop ebx; pop ebp; ret                             ; 0x454690-0x454693
```
