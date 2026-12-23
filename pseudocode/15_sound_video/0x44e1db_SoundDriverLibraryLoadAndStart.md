# 0x44e1db SoundDriverLibraryLoadAndStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44e1db |
| Name | SoundDriverLibraryLoadAndStart |
| Range | 0x44e1db-0x44e5d3 1016 sha256:83d34f0c348d0bf14d066ab94883872bc2ca24a69b16564a33b3fa2e70a56101 |
| System | 15 |
| File | 15_sound_video/0x44e1db_SoundDriverLibraryLoadAndStart.md |
| Status | written |
| Build order | 3 |
| Tracker | 1728;166 |
| Rules | Appendix: Developer labels |
| Arguments | cdecl, none |
| Returns | none (eax holds what the last call left; the caller does not read it) |
| Reads | 0x4d1c8c:u32 platform id (set by 0x4303ce; always 1 in this exe); 0x57e0fc:u32 WAIL32.DLL module handle (0 when the sound library is not loaded); 0x4a06c0 text block of the sound names ('WAV\inf1.WAV' first, WAIL32.DLL at +0x697, the 31 function names at +0x6a2 to +0x91b); 0x4a01e0:ptr _AIL_startup; 0x4a01e8:ptr _AIL_set_preference; 0x57e0cc:u32 digital sound driver handle; 0x4a75ec:ptr SmackSoundUseMSS (0 when not loaded); 0x4b4cac:u32 MPLAYER mode; 0x57e0f0:i32 count of sample handles opened (0 to 8); 0x57e0d0-0x57e0f0 sample handles (the table's address and the last handle's cell are passed to Mpsound.dll); 0x4b4cb4:ptr MPSInitDigital_Miles of Mpsound.dll; 0x4b4cd0:ptr MPSInitRecorder of Mpsound.dll |
| Writes | 0x57e0fc:u32 WAIL32.DLL module handle (0 on platform id 2); 0x4a01e0:ptr _AIL_startup; 0x4a01e4:ptr _AIL_shutdown; 0x4a01e8:ptr _AIL_set_preference; 0x4a01ec:ptr AIL_register_timer; 0x4a01f0:ptr AIL_set_timer_user; 0x4a01f4:ptr AIL_set_timer_period; 0x4a01f8:ptr AIL_start_timer; 0x4a01fc:ptr _AIL_waveOutOpen; 0x4a0200:ptr _AIL_last_error; 0x4a0204:ptr _AIL_allocate_sample_handle; 0x4a0208:ptr _AIL_sample_status; 0x4a020c:ptr _AIL_init_sample; 0x4a0210:ptr _AIL_set_sample_file; 0x4a0214:ptr _AIL_set_sample_volume; 0x4a0218:ptr _AIL_set_sample_pan; 0x4a021c:ptr _AIL_set_sample_loop_count; 0x4a0220:ptr _AIL_set_sample_playback_rate; 0x4a0224:ptr _AIL_set_sample_type; 0x4a0228:ptr _AIL_set_sample_address; 0x4a022c:ptr _AIL_start_sample; 0x4a0230:ptr _AIL_stop_sample; 0x4a0234:ptr _AIL_resume_sample; 0x4a0238:ptr _AIL_end_sample; 0x4a023c:ptr _MEM_alloc_lock; 0x4a0240:ptr _MEM_free_lock; 0x4a0244:ptr _FILE_read; 0x4a0248:ptr _FILE_size; 0x4a024c:ptr _AIL_serve; 0x4a0250:ptr _AIL_sample_buffer_ready; 0x4a0254:ptr _AIL_load_sample_buffer; 0x4a0258:ptr _AIL_minimum_sample_buffer_size (each 0 when the library lacks the function); 0x57e100:u32 switch of a branch never taken (set to 0); 0x57e0cc:u32 digital sound driver handle (0, then the first format that opens); 0x4a04a8:u32 voice chat started (0 in MPLAYER mode, then 1 when MPSInitRecorder returns 0) |
| Random | none |
| Calls | 0x4303ce WindowsVersionReadAndDescribe; 0x46586f; 0x465845; indirect@0x44e491; 0x44eb29 SoundWaveDeviceOpen; indirect@0x44e500; 0x44e157 SoundSampleBuffersAllocate; indirect@0x44e577; 0x41138a SoundVoiceChatLibraryOpen; indirect@0x44e5b1; indirect@0x44e5ba |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | audio_video.json#tables.sound_cells; strings.json |
| Tests |  |

## What it does

Loads WAIL32.DLL (platform id 0 or 1; platform id 2 would get no sound, but 0x4303e4 always stores 1), fills the 31 sound library pointers 0x4a01e0-0x4a0258 by name, calls _AIL_startup and opens the digital driver by trying 22,050 Hz 16-bit stereo, 11,025 Hz 8-bit stereo, 22,050 Hz 16-bit mono and 11,025 Hz 8-bit mono, then _AIL_set_preference(15, 1) and the same four again, stopping at the first that opens. With a driver open it allocates the sample buffers, hands the driver to Smacker (SmackSoundUseMSS) and, in MPLAYER mode, loads Mpsound.dll, gives it the driver and the last sample handle opened (MPSInitDigital_Miles) and starts its recorder, marking voice chat started when that returns 0.

## How it is used

Called once at start-up by the main routine at 0x44304b (developer label LoadWail, spec .203407), just after the Smacker library is loaded again (0x44303a, LoadSmacker), so SmackSoundUseMSS is already set when the driver opens.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi      ; 0x44e1db-0x44e1e0
ptr library_cell = 0x57e0fc     # WAIL32.DLL module handle cell  ; 0x44e1e1
ptr names = 0x4a06c0     # text block: 'WAV\inf1.WAV' first, then the library name at +0x697 and the 31 function names from +0x6a2 ; 0x44e1e6
ptr driver_cell = 0x57e0cc     # digital sound driver handle cell ; 0x44e1eb
WindowsVersionReadAndDescribe 0x4303ce()     # Windows version: sets the platform id 0x4d1c8c (always 1 in this exe); its result is not used ; 0x44e1f0
if u32[0x4d1c8c] == 0     # platform id                          ; 0x44e1f5-0x44e1fc
    u32[library_cell] = LoadLibraryA 0x46586f(names + 0x697 "WAIL32.DLL") ; 0x44e1fe-0x44e20a
else if u32[0x4d1c8c] == 1     # the only platform id in this exe ; 0x44e20c, 0x44e20e-0x44e215
    u32[library_cell] = LoadLibraryA 0x46586f(names + 0x697 "WAIL32.DLL") ; 0x44e217-0x44e223
else if u32[0x4d1c8c] == 2     # never taken in this exe        ; 0x44e225, 0x44e227-0x44e22e
    u32[library_cell] = 0     # no sound library on this platform ; 0x44e230-0x44e232
end
# any other platform id leaves the handle cell as it was
if u32[library_cell] == 0     # no sound library: the function table keeps its stubs, no driver is opened ; 0x44e234
    return     # jumps to the frame exit                         ; 0x44e237
end
# the WAIL32.DLL function table 0x4a01e0-0x4a0258, in table order
u32[0x4a01e0] = GetProcAddress 0x465845(u32[library_cell], names + 0x6a2 "_AIL_startup@0")     # 0 when the library lacks the function (the stub pointer is then lost) ; 0x44e23d-0x44e24b
u32[0x4a01e4] = GetProcAddress 0x465845(u32[library_cell], names + 0x6b1 "_AIL_shutdown@0") ; 0x44e250-0x44e25e
u32[0x4a01e8] = GetProcAddress 0x465845(u32[library_cell], names + 0x6c1 "_AIL_set_preference@8") ; 0x44e263-0x44e271
u32[0x4a01ec] = GetProcAddress 0x465845(u32[library_cell], names + 0x6d7 "AIL_register_timer@4") ; 0x44e276-0x44e284
u32[0x4a01f0] = GetProcAddress 0x465845(u32[library_cell], names + 0x6ec "AIL_set_timer_user@8") ; 0x44e289-0x44e297
u32[0x4a01f4] = GetProcAddress 0x465845(u32[library_cell], names + 0x701 "AIL_set_timer_period@8") ; 0x44e29c-0x44e2aa
u32[0x4a01f8] = GetProcAddress 0x465845(u32[library_cell], names + 0x718 "AIL_start_timer@4") ; 0x44e2af-0x44e2bd
u32[0x4a01fc] = GetProcAddress 0x465845(u32[library_cell], names + 0x72a "_AIL_waveOutOpen@16") ; 0x44e2c2-0x44e2d0
u32[0x4a0200] = GetProcAddress 0x465845(u32[library_cell], names + 0x73e "_AIL_last_error@0") ; 0x44e2d5-0x44e2e3
u32[0x4a0204] = GetProcAddress 0x465845(u32[library_cell], names + 0x750 "_AIL_allocate_sample_handle@4") ; 0x44e2e8-0x44e2f6
u32[0x4a0208] = GetProcAddress 0x465845(u32[library_cell], names + 0x76e "_AIL_sample_status@4") ; 0x44e2fb-0x44e309
u32[0x4a020c] = GetProcAddress 0x465845(u32[library_cell], names + 0x783 "_AIL_init_sample@4") ; 0x44e30e-0x44e31c
u32[0x4a0210] = GetProcAddress 0x465845(u32[library_cell], names + 0x796 "_AIL_set_sample_file@12") ; 0x44e321-0x44e32f
u32[0x4a0214] = GetProcAddress 0x465845(u32[library_cell], names + 0x7ae "_AIL_set_sample_volume@8") ; 0x44e334-0x44e342
u32[0x4a0218] = GetProcAddress 0x465845(u32[library_cell], names + 0x7c7 "_AIL_set_sample_pan@8") ; 0x44e347-0x44e355
u32[0x4a021c] = GetProcAddress 0x465845(u32[library_cell], names + 0x7dd "_AIL_set_sample_loop_count@8") ; 0x44e35a-0x44e368
u32[0x4a0220] = GetProcAddress 0x465845(u32[library_cell], names + 0x7fa "_AIL_set_sample_playback_rate@8") ; 0x44e36d-0x44e37b
u32[0x4a0224] = GetProcAddress 0x465845(u32[library_cell], names + 0x81a "_AIL_set_sample_type@12") ; 0x44e380-0x44e38e
u32[0x4a0228] = GetProcAddress 0x465845(u32[library_cell], names + 0x832 "_AIL_set_sample_address@12") ; 0x44e393-0x44e3a1
u32[0x4a022c] = GetProcAddress 0x465845(u32[library_cell], names + 0x84d "_AIL_start_sample@4") ; 0x44e3a6-0x44e3b4
u32[0x4a0230] = GetProcAddress 0x465845(u32[library_cell], names + 0x861 "_AIL_stop_sample@4") ; 0x44e3b9-0x44e3c7
u32[0x4a0234] = GetProcAddress 0x465845(u32[library_cell], names + 0x874 "_AIL_resume_sample@4") ; 0x44e3cc-0x44e3da
u32[0x4a0238] = GetProcAddress 0x465845(u32[library_cell], names + 0x889 "_AIL_end_sample@4") ; 0x44e3df-0x44e3ed
u32[0x4a023c] = GetProcAddress 0x465845(u32[library_cell], names + 0x89b "_MEM_alloc_lock@4") ; 0x44e3f2-0x44e400
u32[0x4a0240] = GetProcAddress 0x465845(u32[library_cell], names + 0x8ad "_MEM_free_lock@4") ; 0x44e405-0x44e413
u32[0x4a0244] = GetProcAddress 0x465845(u32[library_cell], names + 0x8be "_FILE_read@8") ; 0x44e418-0x44e426
u32[0x4a0248] = GetProcAddress 0x465845(u32[library_cell], names + 0x8cb "_FILE_size@4") ; 0x44e42b-0x44e439
u32[0x4a024c] = GetProcAddress 0x465845(u32[library_cell], names + 0x8d8 "_AIL_serve@0") ; 0x44e43e-0x44e44c
u32[0x4a0250] = GetProcAddress 0x465845(u32[library_cell], names + 0x8e5 "_AIL_sample_buffer_ready@4") ; 0x44e451-0x44e45f
u32[0x4a0254] = GetProcAddress 0x465845(u32[library_cell], names + 0x900 "_AIL_load_sample_buffer@16") ; 0x44e464-0x44e472
u32[0x4a0258] = GetProcAddress 0x465845(u32[library_cell], names + 0x91b "_AIL_minimum_sample_buffer_size@12") ; 0x44e477-0x44e485
u32[0x57e100] = 0     # switch of a branch never taken: the music feed's call through 0x4a025c needs it not 0 ; 0x44e48a-0x44e48c
call through u32[0x4a01e0]()     # _AIL_startup; its result is not used ; 0x44e491
u32[driver_cell] = 0                                             ; 0x44e497-0x44e499
# first pass: four formats, each tried only while no driver is open
if u32[driver_cell] == 0     # always true: the cell was just cleared ; 0x44e49b-0x44e49e
    u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x5622, 0x10, 2, 0)     # 22,050 Hz, 16 bits, stereo, no failure box ; 0x44e4a0-0x44e4b0
end
if u32[driver_cell] == 0                                         ; 0x44e4b2-0x44e4b5
    u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x2b11, 8, 2, 0)     # 11,025 Hz, 8 bits, stereo, no failure box ; 0x44e4b7-0x44e4c7
end
if u32[driver_cell] == 0                                         ; 0x44e4c9-0x44e4cc
    u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x5622, 0x10, 1, 0)     # 22,050 Hz, 16 bits, mono, no failure box ; 0x44e4ce-0x44e4de
end
if u32[driver_cell] == 0                                         ; 0x44e4e0-0x44e4e3
    u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x2b11, 8, 1, 1)     # 11,025 Hz, 8 bits, mono, failure box shown ; 0x44e4e5-0x44e4f5
end
# second pass: the same four formats after one library preference is changed
if u32[driver_cell] == 0                                         ; 0x44e4f7-0x44e4fa
    call through u32[0x4a01e8](0xf, 1)     # _AIL_set_preference(preference 15, value 1); stdcall; its result is not used ; 0x44e4fc-0x44e500
    if u32[driver_cell] == 0     # always true here              ; 0x44e506-0x44e509
        u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x5622, 0x10, 2, 0)     # 22,050 Hz, 16 bits, stereo ; 0x44e50b-0x44e51b
    end
    if u32[driver_cell] == 0                                     ; 0x44e51d-0x44e520
        u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x2b11, 8, 2, 0)     # 11,025 Hz, 8 bits, stereo ; 0x44e522-0x44e532
    end
    if u32[driver_cell] == 0                                     ; 0x44e534-0x44e537
        u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x5622, 0x10, 1, 0)     # 22,050 Hz, 16 bits, mono ; 0x44e539-0x44e549
    end
    if u32[driver_cell] == 0                                     ; 0x44e54b-0x44e54e
        u32[driver_cell] = SoundWaveDeviceOpen 0x44eb29(0x2b11, 8, 1, 1)     # 11,025 Hz, 8 bits, mono, failure box shown ; 0x44e550-0x44e560
    end
end
if u32[driver_cell] == 0     # no format opened: no buffers, no Smacker sound, no voice chat ; 0x44e562
    return     # jumps to the frame exit                         ; 0x44e565
end
SoundSampleBuffersAllocate 0x44e157()                            ; 0x44e567
if u32[0x4a75ec] != 0     # SmackSoundUseMSS pointer set (platform id 0 or 1) ; 0x44e56c-0x44e573
    call through u32[0x4a75ec](u32[driver_cell])     # SmackSoundUseMSS(digital driver handle): Smacker videos play their sound through this driver; cdecl ; 0x44e575-0x44e57d
end
if u32[0x4b4cac] == 0     # not MPLAYER mode: no voice chat     ; 0x44e57e
    return     # jumps to the frame exit                         ; 0x44e585
end
u32[0x4a04a8] = 0     # voice chat started: not yet             ; 0x44e587-0x44e589
SoundVoiceChatLibraryOpen 0x41138a(0)     # loads Mpsound.dll once and calls its MPSInit; returns 1 when loaded, 0 (after the "Mpsound.dll not found" box) when not; the result is not tested ; 0x44e58e-0x44e590
i32 last_index = u32[0x57e0f0] - 1     # count of sample handles opened, less 1: the last channel opened ; 0x44e595, 0x44e5a4-0x44e5a9
ptr last_handle_cell = 0x57e0cc + lower32(u32[0x57e0f0] << 2)     # = 0x57e0d0 + last_index * 4, the last sample handle opened ; 0x44e59a-0x44e59d
call through u32[0x4b4cb4](driver_cell, 0x57e0d0, last_index, last_handle_cell)     # MPSInitDigital_Miles of Mpsound.dll (address of the driver cell, the sample handle table, the last index, the last handle's cell); cdecl, 4 arguments; 0 (a call of address 0) when Mpsound.dll did not load ; 0x44e5a3, 0x44e5aa-0x44e5b7
if call through u32[0x4b4cd0]() == 0     # MPSInitRecorder of Mpsound.dll: 0 when the recorder started ; 0x44e5ba-0x44e5c2
    u32[0x4a04a8] = 1     # voice chat started                  ; 0x44e5c4
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x44e5ce-0x44e5d2
```
