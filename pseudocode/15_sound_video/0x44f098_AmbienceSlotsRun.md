# 0x44f098 AmbienceSlotsRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44f098 |
| Name | AmbienceSlotsRun |
| Range | 0x44f098-0x44f3c6 814 sha256:3eb0d1b805c3a45c97f8abad91c7691c39d9e78aa476a97de38f8060dcadb60c |
| System | 15 |
| File | 15_sound_video/0x44f098_AmbienceSlotsRun.md |
| Status | written |
| Build order | 4 |
| Tracker | 1748 |
| Rules | Assets: audio |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4a04b8:u32 sound paused (0 or 1); 0x57e0f4:i32 ambience slot count (3); 0x57e104:u32 ambience slots + 0x0 state (16-byte slots, + 16 x slot: 0 draw an entry, 1 wait, 2 fade up, 3 hold, 4 fade down, 5 playing once); 0x57e104+0x4:i32 ambience slot channel (1 to 6, or -1 after a failed start); 0x57e104+0x8:i32 ambience slot volume percent (0 to 100); 0x57e104+0xc:u32 ambience slot time (wait or hold end, timeGetTime milliseconds); 0x57e0d0:u32 sample handles (indexed by channel; channel -1 reads 0x57e0cc, the digital driver handle); 0x47fb40:i32 sound volume (0 to 127); 0x57e0f8:ptr active ambience list (32 entries of i32: a sound number, or -6000 for 6 seconds of silence); 0x4a03e0:u8 loop flag of each sound (88 bytes, indexed by sound number); 0x4a0208:ptr SoundDriver slot AIL_sample_status; 0x4a0214:ptr SoundDriver slot AIL_set_sample_volume; 0x4a021c:ptr SoundDriver slot AIL_set_sample_loop_count |
| Writes | 0x57e104:u32 ambience slots + 0x0 state (16-byte slots, + 16 x slot; also set to 0 for each later slot recorded on the channel just started); 0x57e104+0x4:i32 ambience slot channel (the channel started, or -1); 0x57e104+0x8:i32 ambience slot volume percent (0 at a looping start, then + 4 or - 4 per pass); 0x57e104+0xc:u32 ambience slot time (now + 1,000 to 2,999 after a sound ends, now + 6,000 for silence, now + 2,000 to 5,999 for a hold) |
| Random | first generator xN @0x44f0f8,0x44f1c3,0x44f29f,0x44f2d5 loop |
| Calls | indirect@0x44f0d8; 0x440696 FirstGeneratorNext; 0x465b81; indirect@0x44f1b3; indirect@0x44f277; 0x44ee58 SoundChannelEnd; 0x44ede2 SoundEffectPlayAtVolumeAndRandomPitch; indirect@0x44f35b |
| Called by | 0x4257c9 MapAreaWindowTimerStep; 0x44f431 AmbienceSettlementStart |
| Data | audio_video.json#tables.ambience_lists; audio_video.json#tables.loop_flags; audio_video.json#tables.sound_cells |
| Tests |  |

## What it does

Runs the settlement ambience slots once (nothing while sound is paused): for each slot in turn it notes a sample that has ended (wait 1 to 3 seconds), ends a wait, fades a looping sound up 4 percent per pass to full volume (then holds it 2 to 6 seconds) or down 4 percent per pass to silence (then ends it), and a slot in state 0 draws an entry of the active list: silence waits 6 seconds, a sound starts at a random pan (left 0x20, center 0x40 or right 0x5f), at volume 0 with 100 plays when its loop flag is set, else at full volume. A slot that starts a sound sends every later slot recorded on the same channel back to state 0, so that slot draws again in the same pass.

## How it is used

Runs on every 66-millisecond tick of the view window's timer while the settlement view is shown (0x42580a, view 0x47fa9c = 1), and once at once from the ambience start AmbienceSettlementStart 0x44f431. Draw order in one pass, slot 0 first: per slot, the wait draw at 0x44f0f8 (only when its sample has just ended while playing or fading), the hold draw at 0x44f1c3 (only when a fade-up reaches 100), then, for a slot in state 0, the entry draw at 0x44f29f and, for a sound entry, the pan draw at 0x44f2d5 and the pitch draw of SoundEffectPlayAtVolumeAndRandomPitch 0x44ede2 (0x44edea); its callee SoundEffectLoadIntoChannel 0x44e95a draws nothing for the ambience sounds. All are first generator draws.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x44f098-0x44f0a0
ptr slots = 0x57e104     # ambience slots, 16 bytes each: +0x0 state, +0x4 channel, +0x8 volume percent, +0xc time in milliseconds ; 0x44f0a1
if u32[0x4a04b8] == 0     # sound not paused; while paused nothing is done (jumps to the frame exit) ; 0x44f0a6-0x44f0ad
    i32 slot = 0                                                 ; 0x44f0b3
    while slot < i32[0x57e0f4] (signed)     # ambience slot count (3); tested first (jump 0x44f0b5) ; 0x44f0b5, 0x44f3b3-0x44f3b9
        u32 state = u32[slots + slot * 16]     # copy of the state at the start of this pass; the tests below use this copy ; 0x44f0ba-0x44f0bf
        i32 channel = i32[slots + slot * 16 + 0x4]     # local_0x4: the slot's channel (-1 after a start that failed) ; 0x44f0c2-0x44f0ce
        u32 status = call through u32[0x4a0208](u32[0x57e0d0 + channel * 4])     # AIL_sample_status of the channel's sample handle (channel -1 passes the driver handle 0x57e0cc) ; 0x44f0d1-0x44f0d8
        if status == 2 and state != 0 and state != 1     # sample done while the slot was playing or fading ; 0x44f0de-0x44f0ea
            u32[slots + slot * 16] = 1     # state 1: wait; the copy keeps the old state for the tests below ; 0x44f0ec-0x44f0f1
            u32 wait_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x44f0f8
            u32 wait = wait_draw % 2000     # div (unsigned): the remainder is kept, 0 to 1,999 ; 0x44f0fd-0x44f104
            u32[slots + slot * 16 + 0xc] = wait + timeGetTime 0x465b81() + 1000     # wait end, 1 to 3 seconds from now; edx is saved around the call; wraps ; 0x44f106-0x44f11a
        end
        if state == 1     # waiting: (old state - 1) == 0               ; 0x44f11e-0x44f121
            if timeGetTime 0x465b81() <= u32[slots + slot * 16 + 0xc] (unsigned), go to next_slot     # the wait is not over ; 0x44f139-0x44f147
            u32[slots + slot * 16] = 0     # state 0: draw an entry in this pass ; 0x44f14d-0x44f154
            state = 0     # then jumps to the draw test               ; 0x44f157-0x44f159
        else if state == 2     # fading up                            ; 0x44f123-0x44f124
            i32 volume_percent = i32[slots + slot * 16 + 0x8] + 4     # local_0xc ; 0x44f15e-0x44f16a
            u32[slots + slot * 16 + 0x8] = volume_percent                ; 0x44f16d-0x44f175
            i32 volume = i32[0x47fb40] * volume_percent / 100     # sound volume setting 0 to 127; imul keeps the lower 32 bits, cdq, idiv rounds toward zero and the quotient is kept ; 0x44f179-0x44f187
            if volume < i32[0x47fb40] (signed)                           ; 0x44f189-0x44f18f
                volume = i32[0x47fb40] * volume_percent / 100     # the same product and quotient computed again; then jumps over the else part ; 0x44f191-0x44f1a1
            else
                volume = i32[0x47fb40]     # never louder than the setting ; 0x44f1a3
            end
            call through u32[0x4a0214](u32[0x57e0d0 + channel * 4], volume)     # AIL_set_sample_volume ; 0x44f1a8-0x44f1b3
            if volume_percent == 100     # full volume reached          ; 0x44f1b9-0x44f1bd
                u32 hold_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x44f1c3
                u32 hold = hold_draw % 4000     # div (unsigned): the remainder is kept, 0 to 3,999 ; 0x44f1c8-0x44f1d1
                u32[slots + slot * 16 + 0xc] = hold + timeGetTime 0x465b81() + 2000     # hold end, 2 to 6 seconds from now; wraps ; 0x44f1d3-0x44f1e5
                u32[slots + slot * 16] = 3     # state 3: hold        ; 0x44f1e9-0x44f1f3
                state = 3     # then jumps to the draw test, which this state skips ; 0x44f1f6-0x44f1f8
            end
        else if state == 3     # holding at full volume              ; 0x44f126-0x44f127
            if timeGetTime 0x465b81() <= u32[slots + slot * 16 + 0xc] (unsigned), go to next_slot     # the hold is not over ; 0x44f1fd-0x44f20b
            u32[slots + slot * 16] = 4     # state 4: fade down       ; 0x44f211-0x44f21b
            state = 4     # then jumps to the draw test, which this state skips ; 0x44f21e-0x44f220
        else if state == 4     # fading down; any other state (0, 5) jumps on to the draw test (0x44f134) ; 0x44f12d-0x44f134
            i32 volume_percent = i32[slots + slot * 16 + 0x8] - 4     # local_0xc (add -4) ; 0x44f222-0x44f22e
            u32[slots + slot * 16 + 0x8] = volume_percent                ; 0x44f231-0x44f239
            i32 volume = i32[0x47fb40] * volume_percent / 100     # imul keeps the lower 32 bits, cdq, idiv rounds toward zero and the quotient is kept ; 0x44f23d-0x44f24b
            if volume < i32[0x47fb40] (signed)                           ; 0x44f24d-0x44f253
                volume = i32[0x47fb40] * volume_percent / 100     # the same product and quotient computed again; then jumps over the else part ; 0x44f255-0x44f265
            else
                volume = i32[0x47fb40]                                   ; 0x44f267
            end
            call through u32[0x4a0214](u32[0x57e0d0 + channel * 4], volume)     # AIL_set_sample_volume ; 0x44f26c-0x44f277
            if volume_percent == 0     # faded out                         ; 0x44f27d-0x44f281
                SoundChannelEnd 0x44ee58(channel)     # the sample stops; its status becomes done ; 0x44f283-0x44f286
                u32[slots + slot * 16] = 5     # state 5: the next pass sees the sample done and starts the wait; the copy stays 4 ; 0x44f28b-0x44f290
            end
        end
        if state != 0, go to next_slot     # only a slot in state 0 draws an entry ; 0x44f297-0x44f299
        u32 entry_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x44f29f
        i32 entry = i32[u32[0x57e0f8] + (entry_draw & 0x1f) * 4]     # entry 0 to 31 of the active ambience list: a sound number, or -6000 for silence ; 0x44f2a4-0x44f2ad
        if entry < 0 (signed)     # silence                               ; 0x44f2b0-0x44f2b2
            u32[slots + slot * 16] = 1     # state 1: wait            ; 0x44f2b4-0x44f2b9
            u32[slots + slot * 16 + 0xc] = timeGetTime 0x465b81() - entry     # wait end 6 seconds from now; wraps ; 0x44f2c0-0x44f2cc
            go to next_slot                                                 ; 0x44f2d0
        end
        u32 pan_draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x44f2d5
        u32 side = pan_draw % 3     # div (unsigned): the remainder is kept, 0 to 2 ; 0x44f2da-0x44f2e1
        # i32 pan (local_0x8) is set by the remainder; any other remainder (none can occur) would leave it as it was
        if side == 0     # side - 1 borrows                           ; 0x44f2e3-0x44f2e6
            pan = 0x20     # left; then jumps on                     ; 0x44f2ef-0x44f2f6
        else if side == 1                                            ; 0x44f2e8
            pan = 0x40     # center; then jumps on                   ; 0x44f2f8-0x44f2ff
        else if side == 2     # any other remainder jumps on (0x44f2ed) ; 0x44f2ea-0x44f2ed
            pan = 0x5f     # right                                   ; 0x44f301
        end
        # i32 start_volume_percent (local_0xc) is set by the loop flag
        if u8[0x4a03e0 + entry] != 0     # the sound's loop flag: a looping sound starts silent ; 0x44f308-0x44f30f
            start_volume_percent = 0     # then jumps over the else part ; 0x44f311-0x44f316
        else
            start_volume_percent = 100                               ; 0x44f318
        end
        i32 new_channel = SoundEffectPlayAtVolumeAndRandomPitch 0x44ede2(entry, pan, start_volume_percent)     # draws the pitch; the channel 1 to 6, or -1 when not started ; 0x44f31f-0x44f326
        u32[slots + slot * 16 + 0x4] = new_channel                   ; 0x44f32b-0x44f330
        if i32[slots + slot * 16 + 0x4] == -1, go to next_slot     # not started: the state stays 0 and the slot draws again in the next pass ; 0x44f334-0x44f33e
        if u8[0x4a03e0 + entry] != 0     # looping sound              ; 0x44f340-0x44f347
            call through u32[0x4a021c](u32[0x57e0d0 + i32[slots + slot * 16 + 0x4] * 4], 100)     # AIL_set_sample_loop_count: 100 plays ; 0x44f349-0x44f35b
            u32[slots + slot * 16] = 2     # state 2: fade up         ; 0x44f361-0x44f366
            u32[slots + slot * 16 + 0x8] = 0     # volume percent; then jumps over the else part ; 0x44f36d-0x44f378
        else
            u32[slots + slot * 16] = 5     # state 5: playing once    ; 0x44f37a-0x44f37f
        end
        i32 other = slot + 1     # only the later slots are looked at  ; 0x44f386
        while other < i32[0x57e0f4] (signed)     # tested first (jump 0x44f389) ; 0x44f389, 0x44f3aa-0x44f3b0
            if i32[slots + other * 16 + 0x4] == i32[slots + slot * 16 + 0x4]     # a later slot recorded on the channel just started ; 0x44f38b-0x44f39d
                u32[slots + other * 16] = 0     # back to state 0, whatever it was doing: it draws when its turn comes in this pass ; 0x44f39f-0x44f3a6
            end
            other = other + 1                                        ; 0x44f3a9
        end
        next_slot: slot = slot + 1              ; 0x44f3b2
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     ; 0x44f3bf-0x44f3c5
```
