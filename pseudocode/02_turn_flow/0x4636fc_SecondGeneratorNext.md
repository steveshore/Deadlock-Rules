# 0x4636fc SecondGeneratorNext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4636fc |
| Name | SecondGeneratorNext |
| Range | 0x4636fc-0x463746 74 sha256:839880f921e386579d835ff5e88ac38724bffcc6e2fb76d60c1581ed7b37bfeb |
| System | 2 |
| File | 02_turn_flow/0x4636fc_SecondGeneratorNext.md |
| Status | written |
| Build order | 0 |
| Tracker | 2227 |
| Rules | Formulas 30 |
| Arguments | none |
| Returns | u32@eax random number 0 to 2,147,483,647 |
| Reads | 0x4b3e44:u32 second generator seed, lower 32 bits; 0x4b3e48:u32 second generator seed, upper 32 bits |
| Writes | 0x4b3e44:u32 second generator seed, lower 32 bits; 0x4b3e48:u32 second generator seed, upper 32 bits |
| Random | none |
| Calls | none |
| Called by | 0x438ca2 WorldTerritorySeedRectanglePlace; 0x438dbe WorldGrowthNeighborTerritory; 0x438ed2 WorldTerritoriesGrowOverFreeBlocks; 0x439194; 0x439469 WorldTerrainAndOceansRoll; 0x43dfe8 WorldPictureRoundPatchMake; 0x43e0b1 WorldPictureGroundPatchesMake; 0x43e296 WorldPictureHeightMapMake; 0x43e5b1 WorldPictureRiversMake; 0x43e88c WorldPicturePixelShadeAndShadow; 0x43ea14 WorldPictureShadesMake; 0x43eba3 WorldCellGroundKindsSet; 0x440678 RandomBelowLimit; 0x44253e; 0x44e07e WorldTerritoryNameChoose |
| Data | none |
| Tests | T3-0x4636fc-01 |

## What it does

Draws the next number from the second random-number generator and returns it, from 0 to 2,147,483,647 (spec F30 .428165). This is the runtime library's 64-bit `rand`. Its seed is a 64-bit number kept in two 32-bit halves: the lower half at 0x4b3e44 and the upper half at 0x4b3e48. One draw sets seed = seed × 0x15A4_00004E35 + 1, keeping the lower 64 bits of the product. The result is the new upper half with its top bit (bit 31) cleared.

The code multiplies in 32-bit pieces. The multiplier's upper half is 0x15A4 and its lower half is 0x4E35. The new seed is made of:
- the 64-bit product lower × 0x4E35;
- plus, added to its upper half, the sum of upper × 0x4E35 and lower × 0x15A4, each kept to its lower 32 bits;
- plus 1, whose carry goes into the upper half.

The term upper × 0x15A4 lies wholly above bit 63, so it is left out. When the upper half is 0, the code skips the upper × 0x4E35 multiply, which gives 0 either way.

## How it is used

Its main caller is RandomBelowLimit (0x440678), through which most game rules draw. It is also called directly at 32 call sites in 12 world creation and setup routines (0x438ca2 to 0x43eba3; 31 sites in 11 routines are reached, since 0x439194 is never called), from 0x44e07e (0x44e0a5, the world territory names) and from 0x44253e (0x442551, debug code that nothing calls). SecondGeneratorSetSeed (0x4636cc) sets its seed. SecondGeneratorNextShort (0x4636e0) draws from the lower half of the same seed by another rule.

## Pseudocode

```
frame push ebx; push esi                                        ; 0x4636fc-0x4636fd
u32 upper = u32[0x4b3e48] second_generator_seed_upper           ; 0x4636fe
u32 lower = u32[0x4b3e44] second_generator_seed_lower           ; 0x463704
# middle term, part 1: upper x 0x4E35, lower 32 bits (0 when upper is 0: the multiply is skipped)
u32 middle = upper                                              ; 0x46370a-0x46370c
if upper != 0: middle = lower32(upper * 0x4e35)                 ; 0x463711-0x46371a
# middle term, part 2: + lower x 0x15A4, lower 32 bits; the sum wraps
middle = middle + lower32(0x15a4 * lower)                       ; 0x46371c-0x46371f
u64 product = u64(lower) * 0x4e35        # unsigned, all 64 bits kept ; 0x463721-0x463722
u32 new_upper = upper32(product) + middle      # wraps          ; 0x463724
u32 new_lower = lower32(product) + 1                            ; 0x463726
new_upper = new_upper + carry   # carry is 1 when lower32(product) was 0xFFFFFFFF, else 0 ; 0x463729
u32[0x4b3e44] second_generator_seed_lower = new_lower           ; 0x46372c, 0x463730
u32[0x4b3e48] second_generator_seed_upper = new_upper           ; 0x46372e, 0x463736
u32 result = new_upper & 0x7fffffff    # 0..2147483647          ; 0x46373c-0x46373e
return result                                                    ; 0x463745
frame pop esi; pop ebx; ret, returns result                     ; 0x463743-0x463745
```
