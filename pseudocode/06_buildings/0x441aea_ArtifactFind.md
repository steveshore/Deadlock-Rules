# 0x441aea ArtifactFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441aea |
| Name | ArtifactFind |
| Range | 0x441aea-0x441be5 251 sha256:7382e756dcdfa9f4527b06ff0409b0a79112bcea73f23e721910878a2803fb57 |
| System | 6 |
| File | 06_buildings/0x441aea_ArtifactFind.md |
| Status | written |
| Build order | 8 |
| Tracker | 1397 |
| Rules | F10.1 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record that holds an artifact) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x498be4:i16 technology table (40-byte records, technology t at 0x498be4 + 40 x t): + 0 known-by-player bits, + 0x1c level; 0x498bf8:ptr technology table + 0x14 name string of a technology; territory + 0x20 (i8 owner), + 0x1c (u32 flags) |
| Writes | territory + 0x1c (u32 flags: bit 0x10, the artifact, cleared when a technology is found) |
| Random | second generator x1 @0x441b0e |
| Calls | 0x440678 RandomBelowLimit; 0x437118 EventMessagePostWithLogValues; 0x44de3b TechnologyLearn |
| Called by | 0x42306f TerritoryShrineAndArtifactCheck |
| Data | technologies.csv |
| Tests | T3-0x441aea-01 |

## What it does

Runs the artifact find for the territory's owner (spec F10.1 [.219760]): n is random 1 to 6; walking technologies 1 to 35 in table order and keeping L, the level of the latest one the owner knows (0 if none yet), it stops at the n-th one the owner does not know and takes it if its level is at most L + 2, else the nearest earlier unknown one (not technology 0) whose level is at most L + 2. When one is taken, the owner gets message 60 naming it (0x437118), learns it (0x44de3b) and the territory's artifact flag is cleared; when the owner has fewer than n unknown technologies or none qualifies, nothing happens and the artifact stays.

## How it is used

Called by the territory check 0x42306f when the territory's flag + 0x1c bit 0x10 is set. Draw order: this covers the routine's own draws only: one number from the second generator (RandomBelowLimit 0x440678, limit 6) before the table walk; the message post 0x437118 can run a computer player's reaction through the handler table 0x470b24 (an indirect call), but message 60 has no case in the reaction routines 0x4153dd and 0x415138, so it draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x441aea-0x441af2
ptr territory = argument 1     # territory record that holds the artifact ; 0x441af3
i32 owner = sx8(i8[territory + 0x20])     # local_0x4         ; 0x441af6-0x441afa
u32 owner_bit = 1 << owner     # shift count is the low byte of owner ; 0x441afd-0x441b05
i32 unknown_left = RandomBelowLimit 0x440678(6, 0x47fe0e "FindArtifact") + 1     # local_0x8: 1 to 6, the place of the unknown technology to pick ; 0x441b07-0x441b14
i32 latest_known_level = 0     # level of the latest technology the owner knows, in table order ; 0x441b17
i32 gift = 0     # local_0xc: technology number found, 0 for none ; 0x441b19-0x441b1b
i32 technology = 1                                           ; 0x441b1e
while technology < 36 (signed)     # 0x24; tested at the end of each pass; the first test would always pass ; 0x441b8f-0x441b92
{
    ptr record = 0x498be4 + technology * 40     # technology table record ; 0x441b23-0x441b2b
    if (sx16(i16[record + 0]) & owner_bit) != 0     # known-by-player bits: the owner knows it ; 0x441b31-0x441b36
    {
        latest_known_level = sx16(i16[record + 0x1c])     # level; then jumps to next ; 0x441b38-0x441b3c
    }
    else
    {
        unknown_left = unknown_left - 1                      ; 0x441b3e
        if unknown_left > 0 (signed), go to next             ; 0x441b41-0x441b46
        if sx16(i16[record + 0x1c]) <= latest_known_level + 2 (signed), go to take_this     # level at most L + 2 ; 0x441b48-0x441b51
        # else look backward from this record for the nearest unknown technology of level at most L + 2
        go to back_test                                      ; 0x441b53
        back_loop: if (sx16(i16[record + 0]) & owner_bit) == 0 and sx16(i16[record + 0x1c]) <= latest_known_level + 2 (signed)     # the first pass rechecks the n-th record, which fails ; 0x441b55-0x441b65
        {
            gift = (record - 0x498be4) / 40     # signed, rounds toward zero (exact) ; 0x441b67-0x441b77
            go to found                                      ; 0x441b7a
        }
        record = record - 40                                 ; 0x441b7c
        back_test: if record > 0x498be4 (unsigned), go to back_loop     # record 0 (Nothing) is never taken ; 0x441b7f-0x441b85
        go to found     # none qualifies: gift stays 0       ; 0x441b87
        take_this: gift = technology                         ; 0x441b89
        go to found                                          ; 0x441b8c
    }
    next: technology = technology + 1                        ; 0x441b8e
}
found: if gift == 0, go to done     # fewer than n unknown technologies, or none qualifies: the artifact stays ; 0x441b94-0x441b98
EventMessagePostWithLogValues 0x437118(owner, 60, territory, u32[0x498bf8 + gift * 40] name string of the technology, 0, 0, gift, 0)     # message 60 to the owner ; 0x441b9a-0x441bb8
call 0x44de3b(owner, 0x498be4 + gift * 40)     # the owner learns the technology (as finished research) ; 0x441bbd-0x441bd0
u32[territory + 0x1c] = u32[territory + 0x1c] & 0xffffffef     # flags: clear bit 0x10, the artifact ; 0x441bd5-0x441bd8
done: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x441bdc-0x441be2
```
