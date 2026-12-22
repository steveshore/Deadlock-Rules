# 0x41983b TechnologyMinisterResearchChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41983b |
| Name | TechnologyMinisterResearchChoose |
| Range | 0x41983b-0x4199cb 400 sha256:bb95805f41c02ad807911cb0e72348e644aed41b4af6da503178698a513477d6 |
| System | 12 |
| File | 12_computer_players/0x41983b_TechnologyMinisterResearchChoose.md |
| Status | written |
| Build order | 25 |
| Tracker | 604 |
| Rules | F33.1 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none (eax is left as the last test or callee left it; the caller 0x419eb9 does not read it) |
| Reads | 0x4ed546:i8 player records + 0x3a technology being researched (0x25e-byte records from 0x4ed50c, indexed by player); 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records); 0x498be6:i16 technology table + 2 visible-to-player bits (40-byte records); 0x4b5218:u32 research list address by player number, 0 (none); list + 4 x position:u32 technology number, the list ended by a 0; 0x4ed567:i8 player records + 0x5a + 0x56 x minister + 1: the minister slot's weight (ministers 0 to 5); 0x4b58f0:u32 research wishes (0x4b58f0 + 24 x player + 4 x minister, 0 none); 0x4b5998:i16 research turn counters (0x4b5998 + 12 x player + 2 x minister) |
| Writes | 0x4b5998:u16 research turn counters (0x4b5998 + 12 x player + 2 x minister): each wishing minister's raised by the larger of its weight and 1 per pass, the winner's lowered by 100 (16-bit, wraps) |
| Random | none |
| Calls | 0x4197d4 TechnologyMinisterResearchStart |
| Called by | 0x419eb9 TechnologyMinisterOrders |
| Data | computer_players.json#tables.research_lists; computer_players.json#tables.research_list_override; computer_players.json#tables.minister_start_wishes; technologies.csv |
| Tests |  |

## What it does

The Technology minister's research choice (spec F33.1): a colony researching a technology it does not know keeps it; otherwise the first technology on the personality's research list (0x4b5218) whose visible bit the player has is started, and with no such entry the ministers take turns: if some minister with a weight above 1 has a wish, passes add the larger of its weight and 1 to the counter of every minister with a wish until a counter reaches 100, then the highest counter (the lowest minister number among equals) loses 100 and its wish is started (TechnologyMinisterResearchStart 0x4197d4).

## How it is used

Called every turn by the Technology minister's orders 0x419eb9 right after the Technology minister names its wish (0x419ae0 with list 0x476a44); with no minister wish it returns and leaves the choice as it was.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x41983b-0x419843
i32 player = argument 1     # player number ; 0x419844
i32 researching = sx8(i8[0x4ed546 + player * 0x25e])     # player records + 0x3a technology being researched ; 0x419847-0x41984d
if researching != 0 and (1 << player) & sx16(i16[0x498be4 + researching * 40]) == 0, return     # not yet known: it keeps it; jumps to the frame exit ; 0x419855-0x41986f
if u32[0x4b5218 + player * 4] != 0     # research list address by player number: the personality has a list ; 0x419875-0x41987d
{
    ptr entry = u32[0x4b5218 + player * 4] ; 0x41987f
    while u32[entry] != 0     # tested before each pass; the list ends with a 0 ; 0x419886, 0x4198b2-0x4198b5
    {
        if (1 << player) & sx16(i16[0x498be6 + u32[entry] * 40]) != 0     # technology table + 2 visible-to-player bits: it may research it ; 0x419888-0x4198a0
        {
            TechnologyMinisterResearchStart 0x4197d4(player, u32[entry]) ; 0x4198a2-0x4198a5
            return     # jumps to the frame exit ; 0x4198aa
        }
        entry = entry + 4 ; 0x4198af
    }
}
i32 any_wish = 0     # local_0x4: some minister with a weight above 1 has a wish ; 0x4198b7-0x4198b9
i32 minister = 0 ; 0x4198bc
while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4198ed-0x4198f0
{
    if sx8(i8[0x4ed567 + player * 0x25e + minister * 0x56]) - 1 > 0 (signed) and u32[0x4b58f0 + player * 24 + minister * 4] != 0, any_wish = 1     # the minister slot's weight above 1, and research wish not 0 ; 0x4198be-0x4198e5
    minister = minister + 1 ; 0x4198ec
}
if any_wish == 0, return     # jumps to the frame exit ; 0x4198f2-0x4198f6
while any_wish != 0     # tested at the end of each pass; the first pass always runs (any_wish is 1 here, so it repeats until a counter wins) ; 0x4199b8-0x4199bc
{
    i32 best_counter = 0 ; 0x4198fc
    i32 best_minister = -1 ; 0x4198fe
    minister = 0 ; 0x419901
    while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x419986-0x419989
    {
        i32 weight = sx8(i8[0x4ed567 + player * 0x25e + minister * 0x56])     # local_0x8: the minister slot's weight ; 0x419903-0x419917
        if u32[0x4b58f0 + player * 24 + minister * 4] != 0     # the minister has a research wish (its weight is not tested here) ; 0x41991a-0x419928
        {
            i32 one = 1     # local_0xc ; 0x41992a
            u16 step = trunc16(weight); if one > weight (signed), step = trunc16(one)     # the larger of the weight and 1, its low 16 bits read through the local's address ; 0x419931-0x419941
            u16[0x4b5998 + player * 12 + minister * 2] = trunc16(u16[0x4b5998 + player * 12 + minister * 2] + step)     # research turn counter, 16-bit, wraps ; 0x419944-0x41994e
            if sx16(i16[0x4b5998 + player * 12 + minister * 2]) >= 100 (signed) and best_counter < sx16(i16[0x4b5998 + player * 12 + minister * 2]) (signed)     # strictly higher: on equal counters the lower minister number stays ; 0x419952-0x419973
            {
                best_counter = sx16(i16[0x4b5998 + player * 12 + minister * 2]) ; 0x419975-0x41997f
                best_minister = minister ; 0x419983
            }
        }
        minister = minister + 1 ; 0x419985
    }
    if best_minister != -1     # some counter reached 100 ; 0x41998f-0x419992
    {
        u16[0x4b5998 + player * 12 + best_minister * 2] = trunc16(u16[0x4b5998 + player * 12 + best_minister * 2] - 100)     # the winner loses 100 ; 0x419994-0x41999e
        TechnologyMinisterResearchStart 0x4197d4(player, u32[0x4b58f0 + player * 24 + best_minister * 4])     # the winner's wish, not tested for known or visible here ; 0x4199a3-0x4199b1
        return     # jumps to the frame exit ; 0x4199b6
    }
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x4199c2-0x4199c8
```
