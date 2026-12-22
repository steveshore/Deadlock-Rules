# 0x44f3c6 AmbienceSlotsStop
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f3c6 |
| Name | AmbienceSlotsStop |
| Range | 0x44f3c6-0x44f431 107 sha256:c6e2064ff5fbab58490e2d9c3d864f66dabc241f6e31d3e81840507b15550012 |
| System | 13 |
| File | 13_interface/0x44f3c6_AmbienceSlotsStop.md |
| Status | written |
| Build order | 0 |
| Tracker | 1749 |
| Rules | UI U9.2; UI U1.5 |
| Arguments | cdecl, none |
| Returns | none |
| Reads | 0x57e0f4:i32 ambience slot count (3); 0x57e104:u32 ambience slots + 0x0 state (16-byte slots: 0 draw an entry, 1 wait, 2 fade up, 3 hold, 4 fade down, 5 playing once), + 0x4 (u32 channel); 0x57e0d0:ptr sample handles, one per channel (0x57e0d0 + 4 x channel); 0x4a0208:ptr _AIL_sample_status; 0x4a0238:ptr _AIL_end_sample |
| Writes | 0x57e104:u32 ambience slots + 0x0 state = 0, every slot |
| Random | none |
| Calls | indirect@0x44f3fc; indirect@0x44f413 |
| Called by | 0x424d2f MapAreaLayoutForCurrentView; 0x440fac GameCloseAndResourcesFree; 0x44f431 AmbienceSettlementStart |
| Data | audio_video.json#tables.ambience_lists |
| Tests |  |

## What it does

Stops the settlement ambience: for each of the 3 ambience slots whose state is neither 0 (draw an entry) nor 1 (wait), ends the sample on the slot's channel unless the library says it is done (status 2); every slot's state is then set to 0.

## How it is used

Run when the map area is laid out for the world or battle view, before a settlement's ambience starts (0x44f431) and when the game is closed (0x440fac).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x44f3c6-0x44f3cb
ptr slots = 0x57e104     # ambience slots, 16 bytes each: + 0 state, + 4 channel ; 0x44f3cc
ptr sample_handles = 0x57e0d0     # one sample handle per channel ; 0x44f3d1
i32 slot = 0     # then the jump to the loop test                ; 0x44f3d6-0x44f3d8
while slot < i32[0x57e0f4] slot_count (signed)     # tested before each pass; the count is 3 ; 0x44f424-0x44f42a
    // states: 0 draw an entry, 1 wait, 2 fade up, 3 hold, 4 fade down, 5 playing once
    if u32[slots + slot * 16] != 0 and u32[slots + slot * 16] != 1 ; 0x44f3da-0x44f3ee
        u32 status = call through u32[0x4a0208](u32[sample_handles + u32[slots + slot * 16 + 4] * 4])     # _AIL_sample_status of the slot's channel ; 0x44f3f0-0x44f3fc
        if status != 2     # 2: the sample is done               ; 0x44f402-0x44f405
            call through u32[0x4a0238](u32[sample_handles + u32[slots + slot * 16 + 4] * 4])     # _AIL_end_sample ; 0x44f407-0x44f413
        end
    end
    u32[slots + slot * 16] = 0     # every slot, playing or not  ; 0x44f419-0x44f420
    slot = slot + 1                                              ; 0x44f423
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                    ; 0x44f42c-0x44f430
```
