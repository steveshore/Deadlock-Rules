# 0x41122c SoundVoiceChatFunctionAddressLookup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41122c |
| Name | SoundVoiceChatFunctionAddressLookup |
| Range | 0x41122c-0x41127d 81 sha256:a48b16494faa69a186ff5aef8f1e7bc238b215b084754e1537b202c476d08483 |
| System | 15 |
| File | 15_sound_video/0x41122c_SoundVoiceChatFunctionAddressLookup.md |
| Status | written |
| Build order | 0 |
| Tracker | 451 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 8; module:u32@[ebp+8] (Mpsound.dll module handle); function_name:ptr@[ebp+0xc] (the function's name) |
| Returns | ptr@eax the function's address, or 0 when Mpsound.dll has no such function |
| Reads | 0x4705e8 text 'Unable to load function %s from Mpsound.dll'; 0x470614 text 'Warning' |
| Writes | none |
| Random | none |
| Calls | 0x465845; 0x461e8c; 0x465959 |
| Called by | 0x41127d SoundVoiceChatLibraryLoad |
| Data | none |
| Tests |  |

## What it does

Looks up one function of the Mplayer voice chat library Mpsound.dll (GetProcAddress); when it is missing, shows a Windows message box with no owner, caption Warning and the text 'Unable to load function <name> from Mpsound.dll' (built in a 256-byte buffer) with an OK button, and returns 0.

## How it is used

Called 14 times by the Mpsound.dll loader 0x41127d, once per function name (MPSInit to MPSRegisterNotification at 0x47061c-0x4706ee), each result stored in 0x4b4ce0, 0x4b4ce4 or 0x4b4cb0-0x4b4cdc.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx; push esi ; 0x41122c-0x411236
ptr function_name = argument 2                                   ; 0x411237
ptr function_address = GetProcAddress 0x465845(argument 1, function_name)     # argument 1: the Mpsound.dll module handle ; 0x41123a-0x411243
if function_address == 0                                         ; 0x411245-0x411247
    call 0x461e8c(address of local_0x100, 0x4705e8 "Unable to load function %s from Mpsound.dll", function_name)     # C runtime sprintf into the 256-byte text buffer ; 0x411249-0x41125b
    MessageBoxA 0x465959(0, address of local_0x100, 0x470614 "Warning", 0)     # no owner window, OK button ; 0x41125e-0x41126e
end
return function_address     # 0 when not found                   ; 0x411273
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8             ; 0x411275-0x41127a
```
