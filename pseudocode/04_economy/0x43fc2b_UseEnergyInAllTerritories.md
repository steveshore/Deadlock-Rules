# 0x43fc2b UseEnergyInAllTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fc2b |
| Name | UseEnergyInAllTerritories |
| Range | 0x43fc2b-0x43fcd5 170 sha256:20612318a046474f49e03291545cf045294c66141219dbc004c744347e215974 |
| System | 4 |
| File | 04_economy/0x43fc2b_UseEnergyInAllTerritories.md |
| Status | written |
| Build order | 8 |
| Tracker | 1358;229 |
| Rules | Formulas 5; F23.5 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x47fb68:i16 territory count; territory + 0x1a (i16 territory number), + 0x20 (i8 owner), + 0x35 (i8 energy supply %), + 0x42 (i32 energy stock) |
| Writes | territory + 0x42 (i32 energy stock), + 0x35 (i8 energy supply %, 50 to 100), for territory records 0 to the count |
| Random | none |
| Calls | 0x43fa9a EnergyNeedOfTerritory; 0x437118 EventMessagePostWithLogValues |
| Called by | 0x4404a9 EconomyStepOfTurn |
| Data | none |
| Tests |  |

## What it does

Economy call 9 "L-8" (spec Formulas 5, F23.5, B6): for every territory record from record 0 through the territory count, the territory uses the smaller of its energy stock (+ 0x42) and its energy need (0x43fa9a); only the low 16 bits of that amount, sign-extended, are taken from the stock. With enough energy the supply % (+ 0x35) is 100; when short it is used x 100 / need (signed product, low 32 bits; signed division rounding toward zero), at least 50, and the owner gets message 44 with the shortage 100 - supply % (0x437118).

## How it is used

Its only caller is the economy step 0x4404a9, at 0x440593 (call 9). The supply % it writes is read by bar output 0x429d62 in production pass 2 (L-9) and in the next turn's pass 1 (F23.5).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx, esi      ; 0x43fc2b-0x43fc32
ptr need_slot = address of local_0x4     # holds the energy need ; 0x43fc33
ptr territory = 0x4f241e     # territory record 0                ; 0x43fc36
go to test                                                       ; 0x43fc3b
loop: i32 energy_need = EnergyNeedOfTerritory 0x43fa9a(territory)     # kept in local_0x4 ; 0x43fc3d-0x43fc43
i32 used = i32[territory + 0x42]     # energy stock; the smaller of stock and need: ; 0x43fc45
if used >= energy_need (signed), used = energy_need              ; 0x43fc48-0x43fc53
i32[territory + 0x42] = i32[territory + 0x42] - sx16(trunc16(used))     # only the low 16 bits of used, sign-extended ; 0x43fc55-0x43fc58
if used < energy_need (signed)     # energy short                ; 0x43fc5b-0x43fc5d
    i32 percent = (used * 100) / energy_need     # product signed, low 32 bits kept; division signed, rounds toward zero, quotient kept (local_0x8) ; 0x43fc5f-0x43fc65
    if percent < 50 (signed), percent = 50     # 50 kept in local_0xc ; 0x43fc68-0x43fc7f
    i8[territory + 0x35] = trunc8(percent)     # energy supply % ; 0x43fc81
    EventMessagePostWithLogValues 0x437118(sx8(i8[territory + 0x20]), 44, territory, 100 - sx8(i8[territory + 0x35]), 0, 0, sx16(i16[territory + 0x1a]), 0)     # post message 44 to the owner with the shortage %; log fields +8 = territory number, +0xc = 0 ; 0x43fc84-0x43fca8
else
    u8[territory + 0x35] = 100     # full supply                 ; 0x43fcaa
end
territory = territory + 0x6ce                                    ; 0x43fcae
test: if territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to loop     # through the last territory ; 0x43fcb4-0x43fcc9
frame pop esi, ebx; mov esp, ebp; pop ebp; ret                   ; 0x43fccf-0x43fcd4
```
