# 0x41099f ReceiveNetworkSaveChunkEnd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41099f |
| Name | ReceiveNetworkSaveChunkEnd |
| Range | 0x41099f-0x410a20 129 sha256:ebd995c520313338c82d161c6d517b356c02f14587fb4fe01962ca5465b6f2a0 |
| System | 2 |
| File | 02_turn_flow/0x41099f_ReceiveNetworkSaveChunkEnd.md |
| Status | written |
| Build order | 2 |
| Tracker | 430;147 |
| Rules | UI U6.5; T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 58 message, end of a save chunk) |
| Returns | none |
| Reads | message + 0x14 (u16 high byte of the unpacked chunk length), + 0x16 (u16 low byte); 0x470084:ptr NetGame.Sav file of the save transfer (C runtime file, 0 none); 0x4b469c packed-chunk buffer of the save transfer (its address passed to 0x410148); 0x4b428c unpacked-chunk buffer of the save transfer (its address passed to 0x410148, which fills it, and to fwrite); 0x4b424c:u32 bytes of the saved game received so far; 0x4b4248:u32 size of the saved game being transferred (set by command 55, 0x4108fd); 0x4d2d10:u32 progress box window (the Downloading Save Game box, dialog 18500) |
| Writes | 0x4b424c:u32 bytes of the saved game received so far (plus the chunk length); 0x4b4288:u32 fill offset of the packed-chunk buffer (set to 0); 0x4b428c unpacked-chunk buffer (through 0x410148) |
| Random | none |
| Calls | 0x410148 NetworkLoadChunkUnpack; 0x461a30; 0x430287 DebugLogMessageWrite; 0x465a5b |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 58 receiver, end of a save chunk: when NetGame.Sav is open, unpacks the 64-byte blocks gathered in 0x4b469c into 0x4b428c (length = message 16-bit value + 0x14 x 256 + 16-bit value + 0x16), writes them to the file, adds the length to the received count, restarts the packed-chunk buffer and sets item 12 of the progress box to received x 100 / size (signed 32-bit, rounds toward zero). A write of 0 bytes only puts "Error Saving Block" in DEBUG.TXT.

## How it is used

Run by the network command dispatcher 0x44717a for command 58, after the command 56 blocks of one chunk (0x410938); the sender is 0x410651, which sends the length as its high and low byte.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41099f-0x4109a2
ptr message = argument 1     # the received command 58 message (end of a save chunk) ; 0x4109a3
if u32[0x470084] save_file != 0     # NetGame.Sav is open; else the chunk is dropped and nothing else is done ; 0x4109a6-0x4109ad
    u32 length = (zx16(u16[message + 0x14]) << 8) | zx16(u16[message + 0x16])     # unpacked length: high byte, low byte; 1 to 1,024 ; 0x4109af-0x4109ba
    NetworkLoadChunkUnpack 0x410148(0x4b469c, 0x4b428c, length)     # packed-chunk buffer into the unpacked-chunk buffer ; 0x4109bc-0x4109c7
    u32 written = call 0x461a30(0x4b428c, 1, length, u32[0x470084] save_file)     # C runtime fwrite: items of 1 byte written ; 0x4109cc-0x4109df
    if written == 0     # any count above 0 passes ; 0x4109e2-0x4109e4
        DebugLogMessageWrite 0x430287(0x4700e6)     # writes "Error Saving Block" to DEBUG.TXT; the transfer goes on ; 0x4109e6-0x4109eb
    end
    u32[0x4b424c] bytes_received = u32[0x4b424c] + length        ; 0x4109f0
    u32[0x4b4288] fill_offset = 0     # the packed-chunk buffer starts again ; 0x4109f6-0x4109f8
    i32 percent = (u32[0x4b424c] * 100) / u32[0x4b4248] save_size     # product signed, lower 32 bits kept; division signed, rounds toward zero, quotient kept ; 0x4109fd-0x410a05
    SetDlgItemInt 0x465a5b(u32[0x4d2d10] progress_box_window, 12, percent, 0)     # item 12 of the Downloading Save Game box, unsigned ; 0x410a0b-0x410a16
end
frame pop ebx; pop ebp; ret 4                                    ; 0x410a1b-0x410a1d
```
