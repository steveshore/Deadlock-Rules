# 0x44af6c SettlementPictureBufferAllocate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44af6c |
| Name | SettlementPictureBufferAllocate |
| Range | 0x44af6c-0x44b01c 176 sha256:5319700cb0cee13cefab12ab1fb2023e19bf956d1e47b1479d84e9e76258a201 |
| System | 13 |
| File | 13_interface/0x44af6c_SettlementPictureBufferAllocate.md |
| Status | written |
| Build order | 3 |
| Tracker | 1651 |
| Rules | UI U9.5 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when a buffer was allocated, 0 when both tries failed |
| Reads | 0x4dd8ec:i32 screen width; 0x4dd8f0:i32 screen height; 0x577f8c:i32 toolbar height; 0x480c39 text 'Back Buf'; 0x480c42 text 'Back Buf 2' |
| Writes | 0x480a70:ptr settlement picture buffer; 0x577f80:i32 largest settlement picture width; 0x577f84:i32 largest settlement picture height |
| Random | none |
| Calls | 0x46595f; 0x41f1a0 MemoryAllocationTableAllocate |
| Called by | 0x44279a MainWindowGameScreenSetUpAtPlayStart |
| Data | strings.json#tables.code_literals |
| Tests |  |

## What it does

Allocates the settlement and battle picture buffer, the screen width by the smaller of 1,280 and the screen height less caption, menu bar and toolbar, and records that size as the picture's largest. When that fails it tries 256,000 bytes as 640 x 400.

## How it is used

Called when play begins; on 0 the start of play 0x44279a shows 'Out of Memory Error' and sets the quit flag.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx          ; 0x44af6c-0x44af72
i32 caption_height = GetSystemMetrics 0x46595f(4)     # 4 = the height of a window caption ; 0x44af73-0x44af75
i32 height_left = i32[0x4dd8f0] screen_height - caption_height ; 0x44af7a-0x44af82
height_left = height_left - GetSystemMetrics 0x46595f(15)     # 15 = the height of a one-line menu bar ; 0x44af83-0x44af8c
i32 height_limit = 1280     # local_0x4                      ; 0x44af8e
height_left = height_left - i32[0x577f8c] toolbar_height     # local_0x8 ; 0x44af95-0x44af9b
i32 height = the smaller of height_left and height_limit (signed) ; 0x44af9e-0x44afae
ptr buffer = MemoryAllocationTableAllocate 0x41f1a0(0x480c39 "Back Buf", i32[0x4dd8ec] screen_width * height)     # bytes: the product signed, lower 32 bits kept ; 0x44afb0-0x44afbd
ptr[0x480a70] settlement_picture = buffer                    ; 0x44afc2
if buffer == 0                                               ; 0x44afc7-0x44afc9
    buffer = MemoryAllocationTableAllocate 0x41f1a0(0x480c42 "Back Buf 2", 256000) ; 0x44afcb-0x44afd5
    ptr[0x480a70] settlement_picture = buffer                ; 0x44afda
    if buffer == 0                                           ; 0x44afdf-0x44afe1
        return 0     # jumps to the frame exit               ; 0x44afe3-0x44afe5
    end
    i32[0x577f80] largest_picture_width = 640                ; 0x44afe7
    i32[0x577f84] largest_picture_height = 400               ; 0x44aff1
    return 1     # jumps to the frame exit                   ; 0x44affb-0x44b000
end
i32[0x577f80] largest_picture_width = i32[0x4dd8ec] screen_width ; 0x44b002-0x44b007
i32[0x577f84] largest_picture_height = height                ; 0x44b00c
return 1                                                     ; 0x44b012
frame pop ebx; pop ecx; pop ecx; pop ebp; ret                ; 0x44b017-0x44b01b
```
