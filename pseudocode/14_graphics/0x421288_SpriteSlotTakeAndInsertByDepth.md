# 0x421288 SpriteSlotTakeAndInsertByDepth
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421288 |
| Name | SpriteSlotTakeAndInsertByDepth |
| Range | 0x421288-0x42133c 180 sha256:5b3f0be132855799aee905598e493afc24815445e32839731e392041f7a4de49 |
| System | 14 |
| File | 14_graphics/0x421288_SpriteSlotTakeAndInsertByDepth.md |
| Status | written |
| Build order | 0 |
| Tracker | 734 |
| Rules | UI U9 |
| Arguments | stdcall ret 4; depth:i32@[ebp+8] (the depth to sort by; the only caller 0x421790 passes 1) |
| Returns | ptr@eax the slot taken and linked into the moving-sprite list (64-byte record in 0x4bce8c-0x4bf40c), or 0 when the free chain holds only one slot |
| Reads | 0x4bf410:ptr free_chain_head (first free slot); 0x4bce88:ptr sprite_list_head; 0x4bf40c:ptr sprite_list_tail (its address is held in a register); slot +0x38:ptr next, +0x3c:ptr previous; sprite +0x4:i16 depth, +0x38:ptr next, +0x3c:ptr previous |
| Writes | 0x4bf410:ptr free_chain_head; 0x4bce88:ptr sprite_list_head; 0x4bf40c:ptr sprite_list_tail; new free head +0x3c:ptr previous (0); slot +0x38:ptr next, +0x3c:ptr previous; the neighbors' +0x38 next and +0x3c previous |
| Random | none |
| Calls | none |
| Called by | 0x421790 SpriteCreateFromGroup |
| Data | none |
| Tests |  |

## What it does

Takes the first slot of the free chain 0x4bf410 for a new moving sprite, unless it is the last free slot (then returns 0, so at most 149 of the 150 slots are ever in use), and links it into the depth-sorted list 0x4bce88-0x4bf40c before the first sprite whose depth (16-bit value +4, signed) is equal to or greater than the argument, or after the tail when every sprite is shallower. Only the link fields of the slot are set; the caller fills the rest, its depth 16-bit value included.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x421288-0x42128c
i32 depth = argument 1                                           ; 0x42128d
ptr tail_address = 0x4bf40c     # address of the list tail u32[0x4bf40c] sprite_list_tail ; 0x421290
if u32[u32[0x4bf410] + 0x38] == 0     # u32[0x4bf410] free_chain_head; the head is the last free slot ; 0x421295-0x42129e
    return 0     # refused: the last free slot is never taken     ; 0x421334
end
ptr slot = u32[0x4bf410]     # take the head of the free chain   ; 0x4212a4
u32[0x4bf410] = u32[slot + 0x38]     # the free chain starts at the next free slot ; 0x4212aa-0x4212ad
u32[u32[0x4bf410] + 0x3c] = 0     # the new head has no previous slot ; 0x4212b2-0x4212b9
if u32[0x4bce88] == 0     # u32[0x4bce88] sprite_list_head; the list is empty ; 0x4212bc-0x4212c3
    u32[0x4bce88] = slot                                         ; 0x4212c5
    u32[tail_address] = slot     # the slot is head and tail     ; 0x4212cb
    u32[slot + 0x38] = 0     # no next                            ; 0x4212cd-0x4212cf
    u32[slot + 0x3c] = 0     # no previous                        ; 0x4212d2-0x4212d4
    return slot     # jumps to 0x421330                           ; 0x4212d7, 0x421330-0x421332
end
ptr sprite = u32[0x4bce88]     # walk from the head               ; 0x4212d9-0x4212de
while depth > sx16(i16[sprite + 0x4]) (signed) and sprite != u32[tail_address]     # stop at the first sprite of depth >= the argument, or at the tail ; 0x4212e3-0x4212ed
    sprite = u32[sprite + 0x38]     # next                         ; 0x4212e0
end
if sprite == u32[tail_address] and depth > sx16(i16[sprite + 0x4]) (signed)     # every sprite is shallower: link after the tail ; 0x4212ef-0x4212f9
    u32[u32[tail_address] + 0x38] = slot                         ; 0x4212fb-0x4212fd
    u32[slot + 0x3c] = u32[tail_address]                         ; 0x421300-0x421302
    u32[slot + 0x38] = 0                                         ; 0x421305-0x421307
    u32[tail_address] = slot                                     ; 0x42130a
    return slot     # jumps to 0x421330                           ; 0x42130c, 0x421330-0x421332
end
# link the slot in before sprite
if sprite == u32[0x4bce88]                                       ; 0x42130e-0x421314
    u32[0x4bce88] = slot     # the slot becomes the head          ; 0x421316-0x42131c
else
    u32[u32[sprite + 0x3c] + 0x38] = slot     # the previous sprite's next ; 0x42131e-0x421321
end
u32[slot + 0x3c] = u32[sprite + 0x3c]                            ; 0x421324-0x421327
u32[sprite + 0x3c] = slot                                        ; 0x42132a
u32[slot + 0x38] = sprite                                        ; 0x42132d
return slot                                                      ; 0x421330-0x421332
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x421336-0x421339
```
