# 0x41127d SoundVoiceChatLibraryLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41127d |
| Name | SoundVoiceChatLibraryLoad |
| Range | 0x41127d-0x41138a 269 sha256:0ea4fb742eb881aa4ef96c07ae27c0b743dabc2a84b7ee051e51d435c380b981 |
| System | 13 |
| File | 13_interface/0x41127d_SoundVoiceChatLibraryLoad.md |
| Status | written |
| Build order | 1 |
| Tracker | 452 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | u32@eax the Mpsound.dll module handle; 0 when the library was not found |
| Reads | 0x4705e8:text block of the Mpsound.dll routines (+ 0x20 the library name 'Mpsound.dll', + 0x34 to + 0x106 the 14 function names; addresses passed only) |
| Writes | 0x4b4ce0:ptr MPSInit of Mpsound.dll; 0x4b4ce4:ptr MPSDestroy of Mpsound.dll; 0x4b4cb0:ptr MPSInitDigital_Mpath of Mpsound.dll; 0x4b4cb4:ptr MPSInitDigital_Miles of Mpsound.dll; 0x4b4cb8:ptr MPSPlaySound of Mpsound.dll; 0x4b4cbc:ptr MPSPlaySoundFile of Mpsound.dll; 0x4b4cc0:ptr MPSStopSound of Mpsound.dll; 0x4b4cc4:ptr MPSCanPlaySoundNow of Mpsound.dll; 0x4b4cc8:ptr MPSInitMusic_Mpath of Mpsound.dll; 0x4b4ccc:ptr MPSInitMusic_Miles of Mpsound.dll; 0x4b4cd0:ptr MPSInitRecorder of Mpsound.dll; 0x4b4cd4:ptr MPSStartRecorder of Mpsound.dll; 0x4b4cd8:ptr MPSStopRecorder of Mpsound.dll; 0x4b4cdc:ptr MPSRegisterNotification of Mpsound.dll |
| Random | none |
| Calls | 0x46586f; 0x41122c SoundVoiceChatFunctionAddressLookup |
| Called by | 0x41138a SoundVoiceChatLibraryOpen |
| Data | strings.json#tables.runtime_strings |
| Tests |  |

## What it does

Loads Mpsound.dll and, when it loads, looks up its 14 functions into the pointers 0x4b4ce0, 0x4b4ce4 and 0x4b4cb0-0x4b4cdc; returns the library handle, or 0 when the library is missing (the pointers are then left as they are).

## How it is used

Called by 0x41138a SoundVoiceChatLibraryOpen while the use count is 0. The program calls seven of the pointers: MPSInit, MPSDestroy, MPSInitDigital_Miles, MPSCanPlaySoundNow, MPSInitRecorder, MPSStartRecorder and MPSStopRecorder; the other seven are never read.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi       ; 0x41127d-0x411281
ptr text_block = 0x4705e8     # start of the texts of the Mpsound.dll routines; each name below is reached from it ; 0x411282
u32 module = LoadLibraryA 0x46586f(text_block + 0x20 "Mpsound.dll")     # 0x470608 ; 0x411287-0x411290
if module != 0     # 0: the library was not found ; 0x411292-0x411294
    ptr[0x4b4ce0] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x34 "MPSInit")     # 0 (after a Warning box) when the library lacks it ; 0x41129a-0x4112a4
    ptr[0x4b4ce4] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x3c "MPSDestroy")     # 0 (after a Warning box) when the library lacks it ; 0x4112a9-0x4112b3
    ptr[0x4b4cb0] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x47 "MPSInitDigital_Mpath")     # 0 (after a Warning box) when the library lacks it ; 0x4112b8-0x4112c2
    ptr[0x4b4cb4] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x5c "MPSInitDigital_Miles")     # 0 (after a Warning box) when the library lacks it ; 0x4112c7-0x4112d1
    ptr[0x4b4cb8] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x71 "MPSPlaySound")     # 0 (after a Warning box) when the library lacks it ; 0x4112d6-0x4112e0
    ptr[0x4b4cbc] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x7e "MPSPlaySoundFile")     # 0 (after a Warning box) when the library lacks it ; 0x4112e5-0x4112ef
    ptr[0x4b4cc0] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x8f "MPSStopSound")     # 0 (after a Warning box) when the library lacks it ; 0x4112f4-0x411301
    ptr[0x4b4cc4] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x9c "MPSCanPlaySoundNow")     # 0 (after a Warning box) when the library lacks it ; 0x411306-0x411313
    ptr[0x4b4cc8] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0xaf "MPSInitMusic_Mpath")     # 0 (after a Warning box) when the library lacks it ; 0x411318-0x411325
    ptr[0x4b4ccc] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0xc2 "MPSInitMusic_Miles")     # 0 (after a Warning box) when the library lacks it ; 0x41132a-0x411337
    ptr[0x4b4cd0] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0xd5 "MPSInitRecorder")     # 0 (after a Warning box) when the library lacks it ; 0x41133c-0x411349
    ptr[0x4b4cd4] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0xe5 "MPSStartRecorder")     # 0 (after a Warning box) when the library lacks it ; 0x41134e-0x41135b
    ptr[0x4b4cd8] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0xf6 "MPSStopRecorder")     # 0 (after a Warning box) when the library lacks it ; 0x411360-0x41136d
    ptr[0x4b4cdc] = SoundVoiceChatFunctionAddressLookup 0x41122c(module, text_block + 0x106 "MPSRegisterNotification")     # 0 (after a Warning box) when the library lacks it ; 0x411372-0x41137f
end
return module                                                ; 0x411384
frame pop esi; pop ebx; pop ebp; ret                         ; 0x411386-0x411389
```
