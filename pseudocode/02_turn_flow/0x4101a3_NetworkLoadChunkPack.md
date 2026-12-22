# 0x4101a3 NetworkLoadChunkPack
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4101a3 |
| Name | NetworkLoadChunkPack |
| Range | 0x4101a3-0x41027d 218 sha256:6ee9c514d470069caec11f8f9d994b989ed900b9c377034b27b2825cc04096ef |
| System | 2 |
| File | 02_turn_flow/0x4101a3_NetworkLoadChunkPack.md |
| Status | written |
| Build order | 0 |
| Tracker | 420 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 0xc; input:ptr@[ebp+8] (the unpacked chunk, 0x4b428c); output:ptr@[ebp+0xc] (where the packed bytes go, 0x4b469c); length:i32@[ebp+0x10] (bytes of the chunk, up to 1,024; used as the count still to pack) |
| Returns | i32@eax the packed length in bytes (output end - output) |
| Reads | input + 0 to input + length (u8 bytes of the chunk; the literal scan also reads the byte at input + length) |
| Writes | output + 0 onward (u8 control bytes and data bytes); [ebp-5] (u8 run byte), [ebp-4] (ptr next byte of the literal scan) |
| Random | none |
| Calls | none |
| Called by | 0x410651 NetworkLoadSavedGamePickSendAndLoad |
| Data | none |
| Tests |  |

## What it does

Run-length packs one chunk of a saved game for sending over the network (UI U6.5): at each position it first takes the run of equal bytes and, when the run is 2 or more long or is the chunk's last byte, writes it in blocks of up to 128 as a control byte 1 - n (8-bit) and the byte; then it takes the bytes up to the first one equal to the byte after it and writes them in literal blocks of up to 127 after a control byte n - 1. It returns the packed length.

## How it is used

Called by the save sender 0x410651 for each chunk of up to 1,024 bytes (input 0x4b428c, output 0x4b469c, cleared to 0x610 bytes first); the packed bytes then go out in 64-byte messages (command 56).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi     ; 0x4101a3-0x4101ab
ptr input = argument 1      # the unpacked chunk               ; 0x4101ac
ptr output = argument 2     # the packed bytes go here         ; 0x4101af
i32 remaining = argument 3     # [ebp+0x10] itself, the bytes still to pack, lowered in place ; 0x4101b2
while remaining > 0 (signed)     # tested again at the end of each pass ; 0x4101b2-0x4101b6, 0x410267-0x41026b
{
    # 1. a run of equal bytes at the start of what remains
    i32 count = 1                                               ; 0x4101bc
    ptr next = input + 1                                        ; 0x4101c1
    u8 run_byte = u8[input]     # local [ebp-5]                 ; 0x4101c4-0x4101c6
    while count < remaining (signed) and u8[next] == run_byte  ; 0x4101c9, 0x4101cd-0x4101d7
    {
        count = count + 1                                       ; 0x4101cb
        next = next + 1                                         ; 0x4101cc
    }
    if count > 1 (signed) or remaining < 2 (signed)     # a lone byte is left to the literals, unless it is the last byte ; 0x4101d9-0x4101e2
    {
        remaining = remaining - count                           ; 0x4101e4
        input = input + count                                   ; 0x4101e7
        while count > 0 (signed)     # tested again at the end of each pass ; 0x4101e9-0x4101eb, 0x410210-0x410212
        {
            i32 piece = count     # at most 0x80 = 128 bytes per run block ; 0x4101fc
            if count > 0x80 (signed), piece = 0x80              ; 0x4101ed-0x4101fa
            u8[output] = trunc8(0 - trunc8(piece - 1))     # control byte 1 - piece (0 for a last lone byte, which reads as one literal) ; 0x4101fe-0x410205
            output = output + 1                                 ; 0x410207
            u8[output] = run_byte                               ; 0x410208-0x41020b
            output = output + 1                                 ; 0x41020d
            count = count - piece                               ; 0x41020e
        }
    }
    # 2. literals: bytes up to the first that equals the byte after it
    i32 literal_count = 0                                       ; 0x410214
    ptr this_byte = input                                       ; 0x410216
    ptr following_byte = input + 1     # local [ebp-4]         ; 0x410218-0x41021b
    while literal_count < remaining (signed) and u8[this_byte] != u8[following_byte]     # the last test reads input[remaining], one byte past the chunk ; 0x41021e, 0x410225-0x410231
    {
        literal_count = literal_count + 1                       ; 0x410220
        this_byte = this_byte + 1                               ; 0x410221
        following_byte = following_byte + 1                     ; 0x410222
    }
    remaining = remaining - literal_count                       ; 0x410233
    while literal_count > 0 (signed)     # tested again at the end of each pass ; 0x410236-0x410238, 0x410263-0x410265
    {
        i32 piece = literal_count     # at most 0x7f = 127 bytes per literal block ; 0x410246
        if literal_count > 0x7f (signed), piece = 0x7f          ; 0x41023a-0x410244
        literal_count = literal_count - piece                   ; 0x410248
        u8[output] = trunc8(piece - 1)     # control byte piece - 1 ; 0x41024a-0x41024f
        output = output + 1                                     ; 0x410251
        while piece != 0     # tested before each pass ; 0x410252, 0x41025a, 0x41025f-0x410261
        {
            piece = piece - 1     # lowered with every test, the last one too; not read after the loop ; 0x41025c
            u8[output] = u8[input]                              ; 0x410254-0x410256
            input = input + 1                                   ; 0x410258
            output = output + 1                                 ; 0x410259
        }
    }
}
return output - argument 2     # the packed length in bytes   ; 0x410271
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x410274-0x41027a
```
