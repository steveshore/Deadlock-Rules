# 0x447548 NetworkLibraryLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447548 |
| Name | NetworkLibraryLoad |
| Range | 0x447548-0x4477d6 654 sha256:23a0335131e6c1fe5d3077a5fd5c0173f63c38d130127c90d6168656b5979f31 |
| System | 13 |
| File | 13_interface/0x447548_NetworkLibraryLoad.md |
| Status | written |
| Build order | 1 |
| Tracker | 1580 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | none (eax holds the last look-up, or 0 when the library did not load) |
| Reads | 0x4d1c8c:u32 platform id; 0x480134-0x4801cc:ptr 38 function names of the network library; 0x48087a text 'DLNETNT.DLL'; 0x480886 text 'DLNET.DLL'; 0x5748d8:u32 network library module handle |
| Writes | 0x5748d8:u32 network library module handle (0 when it did not load); 0x5748e4:ptr NetShutdown; 0x5748dc:ptr NetTest; 0x5748e0:ptr NetInitialize; 0x5748e8:ptr NetMasterGame; 0x5748f8:ptr NetEnterGame; 0x574910:ptr NetInitDLLPtrs; 0x574914:ptr NetInitDispatcherFunc; 0x574918:ptr NetGetSlaveNumber; 0x574904:ptr NetSendCapsule; 0x574900:ptr NetSync; 0x57490c:ptr NetAckSlave; 0x5748f0:ptr NetProbeInit; 0x5748fc:ptr NetBroadcastPending; 0x5748f4:ptr NetGetGameInfo; 0x57491c:ptr NetClearBroadcastPending; 0x5748ec:ptr NetSendGameInfo; 0x574920:ptr NetGetNetMode; 0x574924:ptr NetNewMasterSetup; 0x574928:ptr NetSwitchMasters; 0x57492c:ptr ComAssignIDs; 0x574934:ptr ComInitVarPtrs; 0x574940:ptr ComGetComData; 0x574930:ptr ComService; 0x574938:ptr ComInvited; 0x57493c:ptr ComAccepted; 0x574944:ptr ComPeekConnect; 0x574948:ptr TenService; 0x57494c:ptr TenCheckMaster; 0x574950:ptr TenAddStringParam; 0x574954:ptr TenGameOptions; 0x574958:ptr TenGameState; 0x57495c:ptr TenPlayerState; 0x574960:ptr TenButton; 0x574964:ptr IsNetQueueEmpty; 0x574968:ptr ForceDisconnect; 0x57496c:ptr NetDebug; 0x574970:ptr NetGetNumPlayers; 0x574974:ptr NetInitAllReceives |
| Random | none |
| Calls | 0x4303ce WindowsVersionReadAndDescribe; 0x46586f; 0x465845 |
| Called by | 0x440c75 ScreenSizeReadAndLibrariesLoad |
| Data | strings.json#tables.runtime_strings; strings.json#tables.code_literals |
| Tests |  |

## What it does

Loads the network library, DLNETNT.DLL when the platform id 0x4d1c8c is 2, else DLNET.DLL (always DLNET.DLL in this exe, since the version routine 0x4303ce stores 1), and looks up its 38 functions by name into the cells 0x5748dc to 0x574974. A failed load or look-up gives no message and leaves 0.

## How it is used

Called once at start-up, after the movie library is loaded; 0x4477d6 frees the library at program exit.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x447548-0x44754d
ptr library_cell = 0x5748d8     # the cell of the network library's module handle ; 0x44754e
ptr name_pointers = 0x480134     # 38 pointers to function names ; 0x447553
WindowsVersionReadAndDescribe 0x4303ce()     # fills the platform id 0x4d1c8c, always with 1 (its patched store at 0x4303e4) ; 0x447558
ptr library_name                                             ; 0x44755d
if u32[0x4d1c8c] platform_id == 2     # the Windows NT family; never true in this exe ; 0x44755d-0x447564
    library_name = 0x48087a "DLNETNT.DLL"                    ; 0x447566-0x44756b
else
    library_name = 0x480886 "DLNET.DLL"                      ; 0x44756d
end
u32[0x5748d8] network_library = 0                            ; 0x447572-0x447574
u32[0x5748d8] network_library = LoadLibraryA 0x46586f(library_name) ; 0x447576-0x44757c
if u32[0x5748d8] network_library != 0     # a failed load only skips the look-ups, with no message ; 0x44757e-0x447580
    # no result is tested: a name that is not found leaves 0 in its cell
    ptr[0x5748e4] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x0] "NetShutdown") ; 0x447586-0x44758f
    ptr[0x5748dc] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x4] "NetTest") ; 0x447594-0x44759e
    ptr[0x5748e0] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x8] "NetInitialize") ; 0x4475a3-0x4475ad
    ptr[0x5748e8] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0xc] "NetMasterGame") ; 0x4475b2-0x4475bc
    ptr[0x5748f8] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x10] "NetEnterGame") ; 0x4475c1-0x4475cb
    ptr[0x574910] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x14] "NetInitDLLPtrs") ; 0x4475d0-0x4475da
    ptr[0x574914] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x18] "NetInitDispatcherFunc") ; 0x4475df-0x4475e9
    ptr[0x574918] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x1c] "NetGetSlaveNumber") ; 0x4475ee-0x4475f8
    ptr[0x574904] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x20] "NetSendCapsule") ; 0x4475fd-0x447607
    ptr[0x574900] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x24] "NetSync") ; 0x44760c-0x447616
    ptr[0x57490c] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x28] "NetAckSlave") ; 0x44761b-0x447625
    ptr[0x5748f0] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x2c] "NetProbeInit") ; 0x44762a-0x447634
    ptr[0x5748fc] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x30] "NetBroadcastPending") ; 0x447639-0x447643
    ptr[0x5748f4] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x34] "NetGetGameInfo") ; 0x447648-0x447652
    ptr[0x57491c] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x38] "NetClearBroadcastPending") ; 0x447657-0x447661
    ptr[0x5748ec] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x3c] "NetSendGameInfo") ; 0x447666-0x447670
    ptr[0x574920] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x40] "NetGetNetMode") ; 0x447675-0x44767f
    ptr[0x574924] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x44] "NetNewMasterSetup") ; 0x447684-0x44768e
    ptr[0x574928] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x48] "NetSwitchMasters") ; 0x447693-0x44769d
    ptr[0x57492c] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x4c] "ComAssignIDs") ; 0x4476a2-0x4476ac
    ptr[0x574934] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x50] "ComInitVarPtrs") ; 0x4476b1-0x4476bb
    ptr[0x574940] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x54] "ComGetComData") ; 0x4476c0-0x4476ca
    ptr[0x574930] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x58] "ComService") ; 0x4476cf-0x4476d9
    ptr[0x574938] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x5c] "ComInvited") ; 0x4476de-0x4476e8
    ptr[0x57493c] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x60] "ComAccepted") ; 0x4476ed-0x4476f7
    ptr[0x574944] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x64] "ComPeekConnect") ; 0x4476fc-0x447706
    ptr[0x574948] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x68] "TenService") ; 0x44770b-0x447715
    ptr[0x57494c] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x6c] "TenCheckMaster") ; 0x44771a-0x447724
    ptr[0x574950] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x70] "TenAddStringParam") ; 0x447729-0x447733
    ptr[0x574954] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x74] "TenGameOptions") ; 0x447738-0x447742
    ptr[0x574958] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x78] "TenGameState") ; 0x447747-0x447751
    ptr[0x57495c] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x7c] "TenPlayerState") ; 0x447756-0x447760
    ptr[0x574960] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x80] "TenButton") ; 0x447765-0x447772
    ptr[0x574964] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x84] "IsNetQueueEmpty") ; 0x447777-0x447784
    ptr[0x574968] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x88] "ForceDisconnect") ; 0x447789-0x447796
    ptr[0x57496c] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x8c] "NetDebug") ; 0x44779b-0x4477a8
    ptr[0x574970] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x90] "NetGetNumPlayers") ; 0x4477ad-0x4477ba
    ptr[0x574974] = GetProcAddress 0x465845(u32[0x5748d8], ptr[name_pointers + 0x94] "NetInitAllReceives") ; 0x4477bf-0x4477cc
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                ; 0x4477d1-0x4477d5
```
