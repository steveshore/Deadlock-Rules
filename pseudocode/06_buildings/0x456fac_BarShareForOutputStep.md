# 0x456fac BarShareForOutputStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456fac |
| Name | BarShareForOutputStep |
| Range | 0x456fac-0x457093 231 sha256:05ebc4b6627f77c70c39c9a014ba4ec56e9fea2fe63d38a832e83404bc132a40 |
| System | 6 |
| File | 06_buildings/0x456fac_BarShareForOutputStep.md |
| Status | written |
| Build order | 2 |
| Tracker | 1923 |
| Rules | B3 |
| Arguments | stdcall ret 8; bar:i32@[ebp+8] (bar 0 to 4); step:i32@[ebp+0xc] (-1 for the minus button, +1 for the plus button) |
| Returns | i32@eax the new share, 0 to 100 |
| Reads | 0x57eb40:ptr building record of the Building Production screen; 0x57eb3c:ptr territory record of that building; 0x47fa78:ptr local player record; building + 7 (i8 square), + 0x19 (5 x i8 bar shares) |
| Writes | 0x57eb44:i32 shares of bars 0 to 4 before the change (5 x i32, read by 0x45692e); building + 0x19 + bar (i8 share, changed while trying and put back at the end) |
| Random | none |
| Calls | 0x429d62 BarOutputsOfBuilding |
| Called by | 0x457318 BuildingProductionDialogCommand |
| Data | none |
| Tests |  |

## What it does

Finds the share for the + or - button of one bar (spec B3): it saves the 5 current shares at 0x57eb44, then sets the target output to the bar's output (0x429d62, actual output) at one share less for - when the share is above 0, else to the output now plus the step; it returns the lowest share from 0 to 99 whose output is at least the target (signed compare), or 100 when none is. The bar's share is put back before returning; the other bars keep their shares while it tries.

## How it is used

Called twice by the Building Production command handler 0x457318: the - buttons (0x35 to 0x39, share above 0) with step -1 and the + buttons (0x3f to 0x43, share below 100) with step +1; the result goes to 0x45692e, which sets the share and spreads the rest over the other unlocked bars.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x2c; push ebx; push esi; push edi ; 0x456fac-0x456fb4
i32 step = argument 2     # -1 for the minus button, +1 for the plus button ; 0x456fb5
i32 bar = argument 1     # bar 0 to 4                       ; 0x456fb8
# i32 now[5] at local_0x18 (ebp - 0x18), i32 lower[5] at local_0x2c (ebp - 0x2c)
i32 k = 0                                                    ; 0x456fbb
while k < 5 (signed)     # tested at the end of each pass; the first test would always pass ; 0x456fd0-0x456fd3
{
    i32[0x57eb44 + k * 4] old_shares = sx8(i8[u32[0x57eb40] building + 0x19 + k])     # shares before the change, for 0x45692e ; 0x456fbd-0x456fc8
    k = k + 1                                                ; 0x456fcf
}
i32 old_share = sx8(i8[u32[0x57eb40] + 0x19 + bar])     # local_0x4 ; 0x456fd5-0x456fdf
BarOutputsOfBuilding 0x429d62(u32[0x47fa78] local_player, u32[0x57eb3c] territory, sx8(i8[u32[0x57eb40] + 7]) square, address of now, 0)     # outputs at the current shares ; 0x456fe2-0x456ffe
if step < 0 (signed) and old_share > 0 (signed)              ; 0x457003-0x45700b
{
    u8[u32[0x57eb40] + 0x19 + bar] = trunc8(u8[u32[0x57eb40] + 0x19 + bar] - 1)     # one share less ; 0x45700d-0x457012
    BarOutputsOfBuilding 0x429d62(u32[0x47fa78], u32[0x57eb3c], sx8(i8[u32[0x57eb40] + 7]), address of lower, 0) ; 0x457016-0x457032
    i32 target = lower[bar]     # i32[ebp + bar * 4 - 0x2c]; then jumps over the else ; 0x457037-0x45703b
}
else
{
    target = now[bar] + step     # i32[ebp + bar * 4 - 0x18] ; 0x45703d-0x457041
}
i32 share = 0                                                ; 0x457043
while share < 100 (signed)     # none reaches it: share ends at 100; tested at the end of each pass; the first test would always pass ; 0x457076-0x457079
{
    u8[u32[0x57eb40] + 0x19 + bar] = trunc8(share)           ; 0x457045-0x45704a
    BarOutputsOfBuilding 0x429d62(u32[0x47fa78], u32[0x57eb3c], sx8(i8[u32[0x57eb40] + 7]), address of now, 0) ; 0x45704e-0x45706a
    if target <= now[bar] (signed), leave the loop     # this share reaches the target ; 0x45706f-0x457073
    share = share + 1                                        ; 0x457075
}
u8[u32[0x57eb40] + 0x19 + bar] = trunc8(old_share)     # the share is put back ; 0x45707b-0x457084
return share                                                 ; 0x457088
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x45708a-0x457090
```
