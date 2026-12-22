# 0x44ce34 SpriteSetGlobalAndPhaseSetsFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44ce34 |
| Name | SpriteSetGlobalAndPhaseSetsFree |
| Range | 0x44ce34-0x44ce6c 56 sha256:2daaad253ab240619291ccd53200c8de329c1e4851e0fdf98968934a6d71020b |
| System | 14 |
| File | 14_graphics/0x44ce34_SpriteSetGlobalAndPhaseSetsFree.md |
| Status | written |
| Build order | 5 |
| Tracker | 1701 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | none (eax 0x577fa0, the fill's result) |
| Reads | 0x49776c:ptr global sprite set block 'G Sprite' (0 when none) |
| Writes | 0x49776c:ptr global sprite set block (set 0 after it is freed); 0x577fa0:u32 loaded group bits (74 values; a fill of 0 bytes is called, so none is changed) |
| Random | none |
| Calls | 0x44ce22 SpriteSetFreeAll; 0x41f260 MemoryAllocationTableFree; 0x45f34c |
| Called by | 0x440fac GameCloseAndResourcesFree; 0x44cda3 SpriteSetFreeAllAndRingReset; 0x44ce6c SpriteSetGlobalLoad |
| Data | sprite_groups.json#loading |
| Tests |  |

## What it does

Frees every phase sprite set on the ring (SpriteSetFreeAll 0x44ce22, which clears those groups' loaded bits and pictures), then frees the global block 'G Sprite' through the tracked free 0x41f260 and clears its pointer 0x49776c. It then calls the fill 0x45f34c(0x577fa0, 0x4a, 0), which fills 0 bytes, so the loaded bits of the global groups stay set and their frame records keep their picture pointers.

## How it is used

Called at program exit or when a game is closed (0x440fac), and before every load of the global set (0x44ce6c, and 0x44cda3 from start-up).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44ce34-0x44ce35
SpriteSetFreeAll 0x44ce22(1)     # every phase set on the ring freed, its groups' bits cleared ; 0x44ce37-0x44ce39
if u32[0x49776c] != 0     # 0x49776c global sprite set block ('G Sprite') ; 0x44ce3e-0x44ce45
    MemoryAllocationTableFree 0x41f260(u32[0x49776c])     # frees a block made by the tracked allocation 0x41f1a0 ; 0x44ce47-0x44ce4d
    u32 zero = 0                                                 ; 0x44ce52
    u32[0x49776c] = zero                                         ; 0x44ce54
end
call 0x45f34c(0x577fa0, 0x4a, 0)     # fill(destination, byte, count): fills 0 bytes, so the loaded bits 0x577fa0 stay as they are ; 0x44ce59-0x44ce67
frame pop ebp; ret                                               ; 0x44ce6a-0x44ce6b
```
