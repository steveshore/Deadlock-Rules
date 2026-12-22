# 0x429ad6 BuildingBarKindsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429ad6 |
| Name | BuildingBarKindsSet |
| Range | 0x429ad6-0x429c1e 328 sha256:0e6814934a4f81759d30e6e32d35b073e4feb7fc83540d124eaa9d339ee2681a |
| System | 2 |
| File | 02_turn_flow/0x429ad6_BuildingBarKindsSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 939 |
| Rules | F23.1; F28.4; B4 |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (the owner's player record); building:ptr@[ebp+0xc] (building record) |
| Returns | none |
| Reads | 0x4979bc:i8 building table bar codes (table 0x4979a4 + 0x18, 40-byte records, 5 bytes); 0x498e3c:i16 Endurium Mining known-by bits; 0x498c5c:i16 Electronics known-by bits; 0x498c84:i16 Metallurgy known-by bits; 0x498f2c:i16 Triidium Processing known-by bits; 0x498dec:i16 Anti-Matter Containment known-by bits; building + 0x14 (u16 labor left), + 4 (i8 type), + 0x19 (5 x i8 bar shares); player + 0 (u8 player number) |
| Writes | building + 0x1e (5 x u8 bar kinds), + 0x19 (5 x i8 bar shares) |
| Random | none |
| Calls | 0x4285cf BuildingCanUpgrade |
| Called by | 0x4290eb NewBuildingRecordFill; 0x42a312 TerritoryProductionBarsApply; 0x43ff3c AllBuildingsBarKindsRebuild; 0x45d955 GlobalProductionDialogInitialize |
| Data | buildings.csv |
| Tests | T3-0x429ad6-01 |

## What it does

Sets the kinds and shares of one building's five production bars (spec F23.1 .185889, B3 .162508, B4 .162898, F28.4 .189130). The building record holds the five bar kinds as bytes at + 0x1e and their shares (percent, signed bytes) at + 0x19.

- **Labor still to do** (16-bit number at building + 0x14 not 0: a construction site or a damaged building): bar 0 becomes a construction bar (kind 2) at 100%, and bars 1 to 4 get kind 0 and share 0. Nothing else is looked at.
- **Otherwise:**
  - Bar 0 becomes the Upgrade bar (kind 0x11, 17) when the building can upgrade (0x4285cf: the next building type is in the same family and its technology, if any, is known by the owner, P4). Its share is kept, and it is the first bar shown. If the building cannot upgrade, bar 0 gets kind 0 and share 0.
  - Bars 1 to 4 take their kinds from the building table (0x4979a4, 40-byte records; bar codes at + 0x18, one byte per bar). Five kinds need a technology the owner knows (bit `1 << owner number` of the technology record's 16-bit "known by" field): 4 endurium needs Endurium Mining (technology 15), 6 electronic parts needs Electronics (3), 9 steel needs Metallurgy (4), 10 triidium needs Triidium Processing (21) and 16 anti-matter pods needs Anti-Matter Containment (13). A bar whose technology is not known gets kind 0.
  - A bar with kind 0 gets share 0. The shares of the bars that are kept are added up, together with bar 0's share. The first bar that is shown then gets 100 minus that sum added to its share, so the shares add up to 100. The first bar shown is the Upgrade bar if there is one, or else the first of bars 1 to 4 with a kind. When no bar is shown, bar 0 gets the rest. This last addition is 8-bit and wraps.

## How it is used

It is called by AllBuildingsBarKindsRebuild 0x43ff3c (every bar refresh, F23.1), when a building record is set up for an owned territory (0x4291e6 in 0x4290eb), when a building's production is applied (0x42a65c in 0x42a312), and by the Building Production screen (0x45d99d in 0x45d955).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (one local 32-bit number: sum); push ebx, esi, edi ; 0x429ad6-0x429adc
ptr building = u32[ebp + 0xc]     # second argument             ; 0x429add
ptr player = u32[ebp + 8]         # first argument: the owner's player record ; 0x429ae0
u32 owner_bit = 1 << (u8[player + 0] owner number, taken modulo 32)   # player record + 0: the player's slot number ; 0x429ae3-0x429aea
if u16[building + 0x14] labor_left != 0                         ; 0x429aec-0x429af1
    u8[building + 0x1e] = 2       # bar 0 kind: construction     ; 0x429af3
    u8[building + 0x19] = 100     # bar 0 share                  ; 0x429af7
    i32 bar = 1                                                 ; 0x429afb
    clear_loop: u8[building + 0x1e + bar] = 0                   ; 0x429b00
    u8[building + 0x19 + bar] = 0                               ; 0x429b05
    bar = bar + 1                                               ; 0x429b0a
    if bar < 5 (signed), go to clear_loop                       ; 0x429b0b-0x429b0e
    go to done                                                  ; 0x429b10
end
i32 first_shown = -1                                            ; 0x429b15
if 0x4285cf(building) != 0        # the building can upgrade (P4) ; 0x429b18-0x429b20
    u8[building + 0x1e] = 0x11    # bar 0 kind: upgrade; its share is kept ; 0x429b22
    first_shown = 0                                             ; 0x429b26
    go to bars                                                  ; 0x429b28
else
    u8[building + 0x1e] = 0                                     ; 0x429b2a
    u8[building + 0x19] = 0                                     ; 0x429b2e
end
bars: bar = 1                                                   ; 0x429b32
i32 sum = sx8(i8[building + 0x19])            # bar 0 share      ; 0x429b37-0x429b3b
bar_loop: i32 kind = sx8(i8[0x4979bc + sx8(i8[building + 4]) building_type * 40 + bar])   # building table 0x4979a4 + 0x18: bar codes ; 0x429b3e-0x429b4c
# switch on kind (0x429b50-0x429b5d; tables 0x429b64, 0x429b75); a kind above 16 or below 0 is kept
if kind == 4 and sx16(i16[0x498e3c]) & owner_bit == 0, kind = 0    # Endurium Mining (technology 15) not known; each known-by field is read sign-extended (movsx), so its bit 15 also answers for owner bits 16 to 31 (no effect for players 0 to 6) ; 0x429b50-0x429b5d, 0x429b8d-0x429b9a
if kind == 6 and sx16(i16[0x498c5c]) & owner_bit == 0, kind = 0    # Electronics (technology 3) not known ; 0x429b9c-0x429ba9
if kind == 9 and sx16(i16[0x498c84]) & owner_bit == 0, kind = 0    # Metallurgy (technology 4) not known ; 0x429bab-0x429bb8
if kind == 10 and sx16(i16[0x498f2c]) & owner_bit == 0, kind = 0   # Triidium Processing (technology 21) not known ; 0x429bba-0x429bc7
if kind == 16 and sx16(i16[0x498dec]) & owner_bit == 0, kind = 0   # Anti-Matter Containment (technology 13) not known ; 0x429bc9-0x429bd4
u8[building + 0x1e + bar] = trunc8(kind)                        ; 0x429bd6
if kind != 0                                                    ; 0x429bda-0x429bdc
    sum = sum + sx8(i8[building + 0x19 + bar])                  ; 0x429bde-0x429be3
    if first_shown == -1, first_shown = bar                     ; 0x429be6-0x429bed
else
    u8[building + 0x19 + bar] = 0                               ; 0x429bef
end
bar = bar + 1                                                   ; 0x429bf4
if bar < 5 (signed), go to bar_loop                             ; 0x429bf5-0x429bf8
if first_shown != -1                                            ; 0x429bfe-0x429c01
    u8[building + 0x19 + first_shown] = trunc8(u8[building + 0x19 + first_shown] + (100 - trunc8(sum)))  # 8-bit, wraps ; 0x429c03-0x429c0c
else
    u8[building + 0x19] = trunc8(u8[building + 0x19] + (100 - trunc8(sum)))  # 8-bit, wraps ; 0x429c0e-0x429c13
end
done: frame pop edi, esi, ebx, ecx; pop ebp; ret 8 (removes both arguments) ; 0x429c16-0x429c1b
```
