# 0x410148 NetworkLoadChunkUnpack
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410148 |
| Name | NetworkLoadChunkUnpack |
| Range | 0x410148-0x4101a3 91 sha256:32ad91803fb09aeaa68b88d3a82dee16939f6b3b309c06f244d0da088f90ddda |
| System | 2 |
| File | 02_turn_flow/0x410148_NetworkLoadChunkUnpack.md |
| Status | written |
| Build order | 0 |
| Tracker | 419 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 0xc; packed:ptr@[ebp+8] (the packed chunk, 0x4b469c); output:ptr@[ebp+0xc] (where the unpacked bytes go, 0x4b428c); unpacked_length:u32@[ebp+0x10] (length of the unpacked chunk, 1 to 1,024, from the command 58 message) |
| Returns | none |
| Reads | packed + 0 onward (u8 control bytes, run bytes and literal bytes) |
| Writes | output + 0 onward (u8 unpacked bytes) |
| Random | none |
| Calls | none |
| Called by | 0x41099f ReceiveNetworkSaveChunkEnd |
| Data | none |
| Tests |  |

## What it does

Unpacks one run-length packed chunk of a saved game sent over the network (UI U6.5): each control byte with its top bit set is a run, 1 - control copies (2 to 129, 8-bit) of the byte after it; any other control byte is followed by control + 1 literal bytes (1 to 128) copied as they are. It stops when the bytes the blocks stand for reach the unpacked length (unsigned compare); it does not check the output length inside a block.

## How it is used

Called by the command 58 receiver 0x41099f with the packed buffer 0x4b469c, the output buffer 0x4b428c and the chunk length from message 16-bit values +0x14 (high byte) and +0x16 (low byte); the result is then written to NetGame.Sav.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x410148-0x41014d
ptr output = argument 2     # the unpacked bytes go here       ; 0x41014e
ptr input = argument 1      # the packed chunk                  ; 0x410151
u32 unpacked_count = 0      # bytes the blocks read so far say  ; 0x410154
while unpacked_count < argument 3 (unsigned)     # argument 3 = length of the unpacked chunk, tested again at the end of each pass ; 0x410156-0x410159, 0x410197-0x41019a
{
    u8 control = u8[input]                                      ; 0x41015b
    input = input + 1                                           ; 0x41015d
    if (control & 0x80) != 0     # a run: 1 - control copies of the next byte (2 to 129) ; 0x41015e-0x410161
    {
        u8 count = trunc8(0 - control) + 1     # 8-bit, no carry for control 0x80 to 0xff  ; 0x410163-0x410165
        unpacked_count = unpacked_count + zx8(count)            ; 0x410166-0x41016a
        u8 run_byte = u8[input]                                 ; 0x41016c
        input = input + 1                                       ; 0x41016e
        while count != 0     # tested before each pass ; 0x41016f, 0x410174, 0x410179-0x41017d
        {
            count = trunc8(count - 1)     # 8-bit; lowered with every test, the last one too; not read after the loop ; 0x410176
            u8[output] = run_byte                               ; 0x410171
            output = output + 1                                 ; 0x410173
        }
    }
    else
    {
        # literals: the next control + 1 bytes (1 to 128) are copied as they are
        u8 count = control + 1                                  ; 0x41017f
        unpacked_count = unpacked_count + zx8(count)            ; 0x410180-0x410184
        while count != 0     # tested before each pass ; 0x410186, 0x41018e, 0x410193-0x410195
        {
            count = trunc8(count - 1)     # 8-bit; lowered with every test, the last one too; not read after the loop ; 0x410190
            u8[output] = u8[input]                              ; 0x410188-0x41018a
            input = input + 1                                   ; 0x41018c
            output = output + 1                                 ; 0x41018d
        }
    }
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc     # eax is left at output (not used by the caller) ; 0x41019c-0x4101a0
```
