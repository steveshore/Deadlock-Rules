# 0x4113e0 SoundVoiceChatLibraryClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4113e0 |
| Name | SoundVoiceChatLibraryClose |
| Range | 0x4113e0-0x411420 64 sha256:59859674b3c746ab8459ed24da3180b48a37fa980218cad6b1d49ade3b4dd666 |
| System | 0 |
| File | 00_program/0x4113e0_SoundVoiceChatLibraryClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 454 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4705e4:i32 Mpsound.dll use count; 0x4b4ce4:ptr MPSDestroy of Mpsound.dll; 0x4705e0:u32 Mpsound.dll module handle |
| Writes | 0x4705e4:i32 Mpsound.dll use count (0 at the last user, else - 1 when above 0) |
| Random | none |
| Calls | indirect@0x4113ec; 0x46583f |
| Called by | 0x44e5d3 SoundDriverLibraryStopAndUnload |
| Data | none |
| Tests |  |

## What it does

Closes Mpsound.dll for one user: when the use count 0x4705e4 is 1 it calls MPSDestroy, frees the library and sets the count to 0; above 1 it only lowers the count by 1, and at 0 or less it does nothing.

## How it is used

The pair of 0x41138a SoundVoiceChatLibraryOpen, which raises the use count; called by 0x44e5d3 SoundDriverLibraryStopAndUnload only when the program was started with MPLAYER (0x4b4cac not 0, 0x44e5fc).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4113e0-0x4113e1
if i32[0x4705e4] use_count == 1     # Mpsound.dll use count: the last user ; 0x4113e3-0x4113ea
    call through u32[0x4b4ce4] MPSDestroy()     # no argument; the pointer is not tested ; 0x4113ec
    if u32[0x4705e0] module_handle != 0                      ; 0x4113f2-0x4113f9
        FreeLibrary 0x46583f(u32[0x4705e0])     # the handle cell keeps its old value ; 0x4113fb-0x411401
    end
    i32[0x4705e4] use_count = 0                              ; 0x411406-0x411408
    return                                                   ; 0x41140d-0x41140e
end
if i32[0x4705e4] > 0 (signed)                                ; 0x41140f-0x411416
    i32[0x4705e4] use_count = i32[0x4705e4] - 1              ; 0x411418
end
frame pop ebp; ret                                           ; 0x41141e-0x41141f
```
