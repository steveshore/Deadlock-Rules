# 0x44e5d3 SoundDriverLibraryStopAndUnload
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e5d3 |
| Name | SoundDriverLibraryStopAndUnload |
| Range | 0x44e5d3-0x44e60c 57 sha256:1d78c1ed6d2b4ece77ea6aa3da7464135446984f3526b6ec2948169486992b0e |
| System | 13 |
| File | 13_interface/0x44e5d3_SoundDriverLibraryStopAndUnload.md |
| Status | written |
| Build order | 1 |
| Tracker | 1729 |
| Rules |  |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x57e0fc:ptr WAIL32.DLL module handle; 0x4a01e4:ptr _AIL_shutdown; 0x4b4cac:u32 MPLAYER mode |
| Writes | 0x57e0fc:ptr WAIL32.DLL module handle (0) |
| Random | none |
| Calls | indirect@0x44e5df; 0x44e1b2 SoundSampleBuffersFree; 0x46583f; 0x4113e0 SoundVoiceChatLibraryClose |
| Called by | 0x441073 ProgramExitCleanUpAndQuit |
| Data | none |
| Tests |  |

## What it does

When WAIL32.DLL is loaded, shuts the sound library down (_AIL_shutdown), frees the sample buffers (0x44e1b2), frees the library and clears its handle 0x57e0fc, then, in a game launched from Mplayer, closes the voice chat library (0x4113e0). It is the pair of SoundDriverLibraryLoadAndStart 0x44e1db.

## How it is used

Called once by the program exit 0x441073 (UI .124966), between FreeSmacker and NetworkLibraryUnload.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44e5d3-0x44e5d4
if u32[0x57e0fc] sound_library == 0, return     # WAIL32.DLL is not loaded: the voice chat library is not closed either; jumps to the frame exit ; 0x44e5d6-0x44e5dd
call through u32[0x4a01e4]()     # _AIL_shutdown; no arguments   ; 0x44e5df
SoundSampleBuffersFree 0x44e1b2()                                ; 0x44e5e5
FreeLibrary 0x46583f(u32[0x57e0fc])                              ; 0x44e5ea-0x44e5f0
u32[0x57e0fc] = 0                                                ; 0x44e5f5-0x44e5f7
if u32[0x4b4cac] mplayer_mode != 0     # launched from Mplayer   ; 0x44e5fc-0x44e603
    SoundVoiceChatLibraryClose 0x4113e0()                        ; 0x44e605
end
frame pop ebp; ret                                               ; 0x44e60a-0x44e60b
```
