# 0x410651 NetworkLoadSavedGamePickSendAndLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410651 |
| Name | NetworkLoadSavedGamePickSendAndLoad |
| Range | 0x410651-0x410886 565 sha256:a379f92cd19965c222a115c1fa424dda41e6ac8a22a15f2c502deab0dd1339ad |
| System | 13 |
| File | 13_interface/0x410651_NetworkLoadSavedGamePickSendAndLoad.md |
| Status | written |
| Build order | 23 |
| Tracker | 426 |
| Rules | UI U6.5; T8 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when the file was opened, sent and loaded (the result of 0x410565 is not read); 0 when the file dialog was canceled or the file could not be opened; LoadGameCommand 0x4387fc returns it |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4dd920:u32 local player number; 0x47fa90:u32 busy bits; 0x4b4244:u32 message counter of the bar update; 0x4b4248:u32 size of the saved game being sent; 0x4d2d10:u32 progress box window (Downloading Save Game, 18500); 0x4b428c:u8 unpacked-chunk buffer, 1,024 bytes (the address is passed only: fread fills it, 0x4101a3 reads it); 0x4b469c:u8 packed-chunk buffer, 0x610 bytes (the address is passed only: 0x446ac6 reads 64 bytes at a time); 0x4a17f8:ptr text "Could not open file %s."; 0x4a17fc:ptr text "Load Game Error"; 0x481adc:frame record 0 of sprite group 014, the message box picture (the address is passed only); 0x4700df:text "rb" (the address is passed only); [ebp-4] ptr file name; [ebp-8] i32 bytes left; [ebp-0xc], [ebp-0x10], [ebp-0x14] i32 the 1,024 limit |
| Writes | 0x47fa90:u32 busy bits, 0x2000 set while the file is sent, then cleared; 0x4b4244:u32 message counter of the bar update (0, then + 1 per block); 0x4b4248:u32 size of the saved game being sent; 0x4d2d10:u32 progress box window (the new box; not cleared after DestroyWindow); 0x4b428c-0x4b468c:u8 unpacked-chunk buffer (through fread 0x4618b8); 0x4b469c-0x4b4cac:u8 packed-chunk buffer (set to 0 by 0x45f34c, then the packed bytes through 0x4101a3); [ebp-0x64] message text (wsprintfA, no length limit) |
| Random | none |
| Calls | 0x43834f SavedGameFileNameDialog; 0x465abb; 0x46162c; 0x461948; 0x4619ac; 0x461ddc; 0x446945 SendCommand; 0x4618b8; 0x45f34c; 0x4101a3 NetworkLoadChunkPack; 0x446ac6 SendNetworkSaveBlock; 0x465a5b; 0x46130c; 0x4659c5; 0x410565 NetworkLoadSavedGameAndClaimColony; 0x465a85; 0x45a5fc MessageBoxShow |
| Called by | 0x4387fc LoadGameCommand |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

The host's network Load Game (spec T8, UI U6.5): asks for a saved game (0x43834f(0)), opens the modeless Downloading Save Game box (18500) and the file; when the file opens it sends its size (command 55), then the file in chunks of up to 1,024 bytes, each run-length packed (0x4101a3) and sent in 64-byte messages (command 56, 0x446ac6) and closed by command 58 with its unpacked length, setting the bar every 16th message, then command 57; it closes the file and the box and loads the file itself with NetworkLoadSavedGameAndClaimColony 0x410565, returning 1. When the file does not open it shows Load Game Error "Could not open file <name>." and returns 0, leaving the progress box open.

## How it is used

Called only by LoadGameCommand 0x4387fc in a network game (0x4dd928), that is by command 120 File: Load Game after the Save Game prompt; F37.2 grays Load Game for every player but the host. It is the sending half: NetworkLoadSavedGameAndClaimColony 0x410565 is the load itself, which this routine runs at its end on the file the host picked, and which every other machine runs on the received NetGame.Sav from command 57 (0x410a20). Draw order: no draw of its own; while each block is sent, 0x446ac6 waits in 0x446aaa, whose message pump 0x4411b8 passes the main window's timer messages on (step 0x444445: the copy check 0x42fe65, one first-generator draw per tick from turn 20, spec .496108, and received commands applied); 0x446945 waits and pumps only for a computer player, never here; then the draws of 0x410565 in its order: 0x438579 (GameVariablesReset second generator x1 @0x441965, SkirineenVisitCheckAndSchedule(1) first generator x1 @0x42b4e0, the world picture 0x43f115 only when the world settings differ, the computer colonies' setups 0x4120a4), the first synchronization 0x4423ce (RandomShort at 0x44243a, second generator, drawn on this host), and on the claim path the second synchronization's RandomShort and the setups of the slots left unclaimed (0x410510 > 0x4120a4, first generator), or on the race-not-found path 0x446dd6, which draws nothing itself but removes the local colony with 0x44552e (the draws of the map relayout 0x4253ce at 0x441f80) and applies received commands while it waits (0x446eac). On the failure path the Load Game Error box's message loop lets the timer run the copy check the same way.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x64; push ebx; push esi; push edi     # 0x64 bytes of locals: the message text at [ebp-0x64] up to the file name at [ebp-4] ; 0x410651-0x410659
ptr file_name = SavedGameFileNameDialog 0x43834f(0)     # 0 = the load dialog; 0 when canceled; local [ebp-4] ; 0x41065a-0x410661
if file_name == 0                                                ; 0x410664-0x410668
    return 0     # jumps to the frame exit                       ; 0x41066a-0x41066c
end
u32[0x4d2d10] progress_box_window = CreateDialogParamA 0x465abb(u32[0x4dd8bc] program_handle, 0x4844, u32[0x4dd8c4] main_window, 0x410074, 0)     # dialog 18500 Downloading Save Game, procedure DownloadingSaveGameDialogProcedure 0x410074; modeless; opened before the file is tried ; 0x410671-0x41068e
ptr file = call 0x46162c(file_name, 0x4700df "rb")     # C runtime fopen; cdecl, the caller removes the arguments ; 0x410693-0x4106a3
if file != 0                                                     ; 0x4106a5-0x4106a7
    u32[0x47fa90] busy_bits = u32[0x47fa90] | 0x2000     # save being sent: the command switch 0x444b09 ignores commands while any busy bit is set ; 0x4106ad
    call 0x461948(file, 0, 2)     # C runtime fseek to the end (2 = from the end); cdecl ; 0x4106b7-0x4106c1
    i32 bytes_left = call 0x4619ac(file)     # C runtime ftell: the file size in bytes; local [ebp-8]; pop ecx removes the argument ; 0x4106c4-0x4106cb
    call 0x461ddc(file)     # C runtime rewind: back to the start of the file; pop ecx removes the argument ; 0x4106ce-0x4106d4
    u32[0x4b4244] message_counter = 0     # message counter of the bar update ; 0x4106d5-0x4106d7
    u32[0x4b4248] save_size = bytes_left     # size of the saved game being sent ; 0x4106dc-0x4106df
    SendCommand 0x446945(u32[0x4dd920] local_player, 0x37, 0, bytes_left >> 16 (signed, rounds toward minus infinity), bytes_left & 0xffff)     # sends command 55, start of the transfer: the size as its high and low 16 bits (the receiver 0x410886 reads them at message + 0x14 and + 0x16) ; 0x4106e4-0x4106fe
    while bytes_left > 0 (signed)     # tested before the first pass and again at the end of each pass; one chunk of up to 1,024 bytes a pass ; 0x410703-0x410707, 0x410808-0x41080c
        i32 chunk_limit = 0x400     # local [ebp-0xc]            ; 0x41070e
        i32 read_length = bytes_left     # the smaller of bytes_left and 1,024 (signed test) ; 0x410715-0x41071d
        if bytes_left >= chunk_limit (signed), read_length = chunk_limit ; 0x410720-0x410722
        u32 items_read = call 0x4618b8(0x4b428c, 1, read_length, file)     # C runtime fread: up to 1,024 items of 1 byte into the unpacked-chunk buffer; cdecl ; 0x41070d, 0x410725-0x410733
        if items_read != 0     # a read of 0 items skips the chunk: no blocks and no command 58 are sent for it ; 0x410736-0x410738
            call 0x45f34c(0x4b469c, 0, 0x610)     # C runtime memset: the packed-chunk buffer, 1,552 bytes, to 0; cdecl ; 0x41073e-0x41074f
            i32 chunk_limit_again = 0x400     # local [ebp-0x10] ; 0x410752
            i32 pack_length = bytes_left     # the smaller of bytes_left and 1,024 (signed test), whatever fread returned ; 0x410759-0x410761
            if bytes_left >= chunk_limit_again (signed), pack_length = chunk_limit_again ; 0x410764-0x410766
            i32 packed_length = NetworkLoadChunkPack 0x4101a3(0x4b428c, 0x4b469c, pack_length)     # run-length packs the chunk; returns the packed length ; 0x410769-0x41077a
            i32 block_offset = 0                                 ; 0x41077c
            while block_offset < packed_length (signed)     # tested before the first pass and again at the end of each pass ; 0x41077e-0x410780, 0x4107c3-0x4107c5
                SendNetworkSaveBlock 0x446ac6(0x4b469c + block_offset)     # command 56: the 64 bytes from there (the last block runs past the packed bytes into the zeroed rest of the buffer) ; 0x410782-0x41078a
                u32[0x4b4244] message_counter = u32[0x4b4244] + 1 ; 0x41078f
                if (u32[0x4b4244] & 0xf) == 0     # every 16th block message, counted over the whole file (low byte tested) ; 0x410795-0x41079c
                    i32 percent = ((u32[0x4b4248] save_size - bytes_left) * 0x64) / u32[0x4b4248]     # bytes sent before this chunk x 100 / size: the product signed, lower 32 bits kept; cdq, then idiv signed, rounds toward zero, the quotient kept ; 0x41079e-0x4107aa
                    SetDlgItemInt 0x465a5b(u32[0x4d2d10] progress_box_window, 12, percent, 0)     # the bar, control 12, as an unsigned number ; 0x4107b0-0x4107bb
                end
                block_offset = block_offset + 0x40                ; 0x4107c0
            end
            i32 chunk_limit_third = 0x400     # local [ebp-0x14] ; 0x4107c7
            i32 chunk_length = bytes_left     # the smaller of bytes_left and 1,024 (signed test) ; 0x4107ce-0x4107d6
            if bytes_left >= chunk_limit_third (signed), chunk_length = chunk_limit_third ; 0x4107d9-0x4107de
            SendCommand 0x446945(u32[0x4dd920] local_player, 0x3a, 0, (chunk_length >> 8 (signed, rounds toward minus infinity)) & 0xff, chunk_length & 0xff)     # sends command 58, end of the chunk: its unpacked length as high and low byte (the receiver 0x41099f unpacks and writes it) ; 0x4107e0-0x4107fc
        end
        bytes_left = bytes_left - 0x400                          ; 0x410801
    end
    SendCommand 0x446945(u32[0x4dd920] local_player, 0x39, 0, 0, 0)     # sends command 57, end of the transfer: every other machine loads NetGame.Sav (0x410a20) ; 0x410812-0x410820
    call 0x46130c(file)     # C runtime fclose; pop ecx removes the argument ; 0x410825-0x41082b
    DestroyWindow 0x4659c5(u32[0x4d2d10] progress_box_window)     # the Downloading Save Game box; the cell keeps the old handle (0x410963 would set it to 0) ; 0x41082c-0x410832
    u32[0x47fa90] busy_bits = u32[0x47fa90] & 0xffffdfff     # clears 0x2000 ; 0x410837
    NetworkLoadSavedGameAndClaimColony 0x410565(file_name)     # the host loads the file it picked (not NetGame.Sav) and claims its colony; its result is not read ; 0x410841-0x410844
    return 1                                                     ; 0x410849-0x41084e
else
    # the file could not be opened: the Downloading Save Game box opened above stays open
    wsprintfA 0x465a85(address of message_text, u32[0x4a17f8] "Could not open file %s.", file_name)     # USER32 wsprintfA (cdecl, add esp 0xc) into message_text at [ebp-0x64]: no length limit, and only the 100 bytes up to the saved frame pointer lie below it ; 0x410850-0x410862
    MessageBoxShow 0x45a5fc(u32[0x4a17fc] "Load Game Error", address of message_text, 4 (OK), 0 (no help), 0x481adc (frame record 0 of sprite group 014))     # message box, template 10402 ; 0x410865-0x410878
    return 0                                                     ; 0x41087d
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret       ; 0x41087f-0x410885
```
