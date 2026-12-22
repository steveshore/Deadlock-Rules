# 0x45f2bc MemoryByteFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45f2bc |
| Name | MemoryByteFind |
| Range | 0x45f2bc-0x45f2da 30 sha256:1a4563d55b58ddfc32bb859a37fb571f8279b1d41c608521b68bf93c15fceaa8 |
| System | 0 |
| File | 00_program/0x45f2bc_MemoryByteFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 2067 |
| Rules |  |
| Arguments | cdecl; bytes:ptr@[ebp+8]; wanted:u8@[ebp+0xc]; count:u32@[ebp+0x10] |
| Returns | ptr@eax the address of the first equal byte, or 0 when there is none or count is 0 |
| Reads | the bytes from argument 1 on, at most count of them |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4627a8; 0x462814; 0x462944 |
| Data | none |
| Tests |  |

## What it does

The C runtime's memchr: looks through at most count bytes for the given byte and returns the address of the first match, or 0.

## How it is used

Called only by the C runtime's text-mode file reading: 0x4627a8 looks for a carriage return (0x0d), 0x462814 for the end-of-file mark Ctrl+Z (0x1a) and 0x462944 for a line feed (0x0a).

## Pseudocode

```
frame push ebp; mov ebp, esp; push edi ; 0x45f2bc-0x45f2bf
ptr scan = argument 1 ; 0x45f2c0
u32 bytes_left = argument 3 ; 0x45f2c3
if bytes_left != 0 ; 0x45f2c6
    u8 wanted = u8 argument 2     # the scan goes toward higher addresses (direction flag cleared) ; 0x45f2c8-0x45f2cb
    while bytes_left != 0     # one repeated compare instruction (repne scasb), which stops after the first equal byte ; 0x45f2cc
        bytes_left = bytes_left - 1 ; 0x45f2cc
        scan = scan + 1     # one past the byte compared ; 0x45f2cc
        if u8[scan - 1] == wanted ; 0x45f2cc-0x45f2ce
            return scan - 1     # the address of the first equal byte ; 0x45f2d0
        end
    end
end
return 0     # count 0, or no equal byte ; 0x45f2d6-0x45f2d8
frame pop edi; pop ebp; ret ; 0x45f2d3-0x45f2d5
```
