# 0x41138a SoundVoiceChatLibraryOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41138a |
| Name | SoundVoiceChatLibraryOpen |
| Range | 0x41138a-0x4113e0 86 sha256:7a0ca81a02481bbfd337e402f34764979efe2514041cdb66a56db4aa4e81b38f |
| System | 15 |
| File | 15_sound_video/0x41138a_SoundVoiceChatLibraryOpen.md |
| Status | written |
| Build order | 2 |
| Tracker | 453 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 4; init_argument:u32@[ebp+8] (passed to MPSInit; the only caller passes 0) |
| Returns | u32@eax 1 when Mpsound.dll is open (now or already), 0 when it was not found |
| Reads | 0x4705e4:u32 Mpsound.dll use count; 0x4b4ce0:ptr MPSInit (Mpsound.dll function address); 0x470706 text 'Mpsound.dll not found'; 0x470614 text 'Warning' |
| Writes | 0x4705e0:u32 Mpsound.dll module handle; 0x4705e4:u32 Mpsound.dll use count (+1 when opened or already open) |
| Random | none |
| Calls | 0x41127d SoundVoiceChatLibraryLoad; indirect@0x4113ad; 0x465959 |
| Called by | 0x44e1db SoundDriverLibraryLoadAndStart |
| Data | none |
| Tests |  |

## What it does

When Mpsound.dll is not yet open (use count 0x4705e4 is 0), loads it with its 14 functions (0x41127d), keeps the module handle in 0x4705e0 and calls MPSInit with the argument; when the file is missing it shows the Windows box Warning 'Mpsound.dll not found' (no owner, OK) and returns 0 with the count left at 0. Otherwise, or after a successful load, it adds 1 to the use count and returns 1.

## How it is used

Called once by the sound driver start 0x44e1db (at 0x44e590, argument 0) in a game launched from Mplayer (0x4b4cac set); the close routine 0x4113e0 takes 1 from the count and frees the library at the last user.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41138a-0x41138d
u32 result = 1                                                   ; 0x41138e
if u32[0x4705e4] == 0     # 0x4705e4 Mpsound.dll use count: not yet opened ; 0x411393-0x41139a
    u32 module = SoundVoiceChatLibraryLoad 0x41127d()     # Mpsound.dll loader: LoadLibraryA and the 14 function addresses; 0 when the file is missing ; 0x41139c
    u32[0x4705e0] = module     # 0x4705e0 Mpsound.dll module handle ; 0x4113a1
    if module != 0                                               ; 0x4113a6-0x4113a8
        call through u32[0x4b4ce0](argument 1)     # MPSInit (cdecl: the caller removes the argument) ; 0x4113aa-0x4113b3
        u32[0x4705e4] = u32[0x4705e4] + 1     # then to the return ; 0x4113b4-0x4113ba
    else
        MessageBoxA 0x465959(0, 0x470706 "Mpsound.dll not found", 0x470614 "Warning", 0)     # no owner window, OK button ; 0x4113bc-0x4113ca
        result = 0     # the use count stays 0; then to the return ; 0x4113cf-0x4113d1
    end
else
    u32[0x4705e4] = u32[0x4705e4] + 1     # already open: one more user ; 0x4113d3
end
return result     # 1 opened, 0 Mpsound.dll not found            ; 0x4113d9
frame pop ebx; pop ebp; ret 4                                    ; 0x4113db-0x4113dd
```
