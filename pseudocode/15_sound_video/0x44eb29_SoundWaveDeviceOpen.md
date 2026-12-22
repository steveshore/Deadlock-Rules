# 0x44eb29 SoundWaveDeviceOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44eb29 |
| Name | SoundWaveDeviceOpen |
| Range | 0x44eb29-0x44ec58 303 sha256:77f71414396a6368f1e527c474ac87f06546291cf5b73dac625f7ac465493dc3 |
| System | 15 |
| File | 15_sound_video/0x44eb29_SoundWaveDeviceOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 1736 |
| Rules | UI U11.1 |
| Arguments | stdcall ret 0x10; rate:u32@[ebp+8] (samples per second, 22,050 or 11,025); bits:u32@[ebp+0xc] (bits per sample, 16 or 8; its low 16 bits are used); channels:u32@[ebp+0x10] (2 stereo or 1 mono; its low 16 bits are used); show_failure:u16@[ebp+0x14] (not 0: show a box when the open fails; pushed as 4 bytes, only the low 16 bits are read) |
| Returns | u32@eax the digital driver handle from AIL_waveOutOpen; 0 when the sound library is not loaded, Windows reports no wave device, or the open fails |
| Reads | 0x57e0fc:u32 WAIL32.DLL module handle (0 when the sound library is not loaded); 0x4dd8c4:u32 main window; 0x4a1a4c:ptr text "No wave devices!\n"; 0x4a01fc:ptr AIL_waveOutOpen; 0x4a0200:ptr AIL_last_error; 0x4a0204:ptr AIL_allocate_sample_handle; 0x57e0d0-0x57e0f0 sample handles (each read back after it is written); 0x57e158 wave format record (its address is passed to AIL_waveOutOpen) |
| Writes | 0x57e158:u16 wave format tag (1, PCM); 0x57e15a:u16 channel count; 0x57e15c:u32 samples per second; 0x57e160:u32 bytes per second (bits / 8 x rate x channels); 0x57e164:u16 bytes per sample frame (bits / 8 x channels); 0x57e166:u16 bits per sample; 0x57e0d0-0x57e0f0 sample handles (8 of u32, one per channel; the first 0 is written too); 0x57e0f0:i32 count of sample handles opened (0 to 8) |
| Random | none |
| Calls | 0x465b75; 0x465959; 0x465b7b; indirect@0x44ebe0; 0x461e8c; indirect@0x44ec09; indirect@0x44ec29 |
| Called by | 0x44e1db SoundDriverLibraryLoadAndStart |
| Data | audio_video.json#tables.sound_cells; strings.json |
| Tests |  |

## What it does

Opens the wave output device through the sound library for one format: fills the PCM wave format record at 0x57e158 from the rate, bits and channel count, calls AIL_waveOutOpen, and on success allocates up to 8 sample handles into 0x57e0d0, stopping at the first that fails, and returns the driver handle. With no wave device it shows the "No wave devices!" box; when the open fails and show_failure is not 0 it shows a box with the library's error text.

## How it is used

Called 8 times by the driver open 0x44e1db (0x44e4ab-0x44e55b), each only while no driver is open yet: 22,050/16/stereo, 11,025/8/stereo, 22,050/16/mono, 11,025/8/mono (only this fourth with show_failure 1), then AIL_set_preference(15, 1) and the same four again; the caller keeps the result in the driver cell it points to.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x58; push ebx; push esi; push edi ; 0x44eb29-0x44eb31
u32 channels = argument 3     # 2 stereo, 1 mono             ; 0x44eb32
u32 bits = argument 2     # bits per sample, 16 or 8         ; 0x44eb35
u32 rate = argument 1     # samples per second, 22,050 or 11,025 ; 0x44eb38
if u32[0x57e0fc] == 0     # sound library (WAIL32.DLL) not loaded ; 0x44eb3b-0x44eb42
    return 0                                                 ; 0x44eb44-0x44eb46
end
if waveOutGetNumDevs 0x465b75() == 0     # Windows reports no wave device ; 0x44eb4b-0x44eb52
    MessageBoxA 0x465959(u32[0x4dd8c4], u32[0x4a1a4c], 0x4a0ffe, 0)     # main window; text pointer 0x4a1a4c "No wave devices!\n"; caption "waveOutGetNumDevs()"; OK; shown whatever argument 4 is ; 0x44eb54-0x44eb67
    u32 driver = 0     # local_0x4, the driver handle, cleared ; 0x44eb6c-0x44eb6e
    return 0                                                 ; 0x44eb71-0x44eb73
end
waveOutGetDevCapsA 0x465b7b(0, address of local_0x38, 0x34)     # device 0 into a 52-byte record that nothing reads; the result is not tested ; 0x44eb78-0x44eb80
# wave format record (PCM wave format, 16 bytes) at 0x57e158
u16[0x57e158] = 1     # format tag: PCM                      ; 0x44eb85
u16[0x57e15a] = trunc16(channels)     # channel count        ; 0x44eb8e
u32[0x57e15c] = rate     # samples per second                ; 0x44eb95
i32 bytes_per_sample = zx16(trunc16(bits))     # never below 0, so the add of 7 is never done ; 0x44eb9b-0x44eba2
bytes_per_sample = bytes_per_sample >> 3 (signed, rounds toward minus infinity)     # bits / 8 ; 0x44eba5
u32[0x57e160] = lower32(lower32(bytes_per_sample * rate) * zx16(trunc16(channels)))     # bytes per second; both products signed, lower 32 bits kept ; 0x44eba8-0x44ebaf
i32 block_size = zx16(trunc16(bits))     # the add of 7 is never done ; 0x44ebb4-0x44ebbb
block_size = block_size >> 3 (signed, rounds toward minus infinity) ; 0x44ebbe
u16[0x57e164] = trunc16(lower32(block_size * zx16(trunc16(channels))))     # bytes per sample frame (block align); signed product ; 0x44ebc1-0x44ebc6
u16[0x57e166] = trunc16(bits)     # bits per sample          ; 0x44ebcc
i32 error = call through u32[0x4a01fc](address of driver, 0, 0, 0x57e158)     # AIL_waveOutOpen(driver out, wave out handle out none, device 0, format); 0 on success ; 0x44ebd3-0x44ebe0
if error != 0                                                ; 0x44ebe6-0x44ebe8
    if u16 argument 4 != 0     # show the failure box        ; 0x44ebea-0x44ebef
        call 0x461e8c(address of local_0x58, 0x4a1012, error)     # C runtime sprintf: caption "AIL_waveOutOpen() Error=%d" into a 32-byte buffer; cdecl ; 0x44ebf1-0x44ec00
        ptr error_text = call through u32[0x4a0200]()     # AIL_last_error: the library's error text ; 0x44ec03-0x44ec09
        MessageBoxA 0x465959(u32[0x4dd8c4], error_text, address of local_0x58, 0)     # main window; OK; the type 0 and the caption were pushed before the AIL_last_error call ; 0x44ec0f-0x44ec16
    end
    driver = 0                                               ; 0x44ec1b-0x44ec1d
    return 0                                                 ; 0x44ec20-0x44ec22
end
i32 handle_count = 0                                         ; 0x44ec24
while handle_count < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44ec41-0x44ec44
    u32[0x57e0d0 + handle_count * 4] = call through u32[0x4a0204](driver)     # AIL_allocate_sample_handle; the slot is written even when 0 ; 0x44ec26-0x44ec2f
    if u32[0x57e0d0 + handle_count * 4] == 0, break     # no more handles ; 0x44ec36-0x44ec3e
    handle_count = handle_count + 1                          ; 0x44ec40
end
u32[0x57e0f0] = handle_count     # count of sample handles opened, 0 to 8 ; 0x44ec46
return driver     # the digital driver handle from AIL_waveOutOpen ; 0x44ec4c
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x44ec4f-0x44ec55
```
