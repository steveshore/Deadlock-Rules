# 0x4636e0 SecondGeneratorNextShort
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4636e0 |
| Name | SecondGeneratorNextShort |
| Range | 0x4636e0-0x4636f9 25 sha256:7c8d843f3f71dfc978d1237787fed13d925f6ca237f479b88abf50a386d913cf |
| System | 2 |
| File | 02_turn_flow/0x4636e0_SecondGeneratorNextShort.md |
| Status | written |
| Build order | 0 |
| Tracker | 2226 |
| Rules | Formulas 30 |
| Arguments | none |
| Returns | u32@eax random number 0 to 32,767 |
| Reads | 0x4b3e44:u32 second generator seed, lower 32 bits |
| Writes | 0x4b3e44:u32 second generator seed, lower 32 bits |
| Random | none |
| Calls | none |
| Called by | 0x439737 WorldBuild; 0x44066c RandomShort; 0x441680 NewGamePlayersAndWorldSetup |
| Data | none |
| Tests | T3-0x4636e0-01 |

## What it does

Draws a short random number, from 0 to 32,767, from the second random-number generator's seed (spec F30 .428165). It uses only the lower 32-bit half of the 64-bit seed (0x4b3e44), with its own rule: lower half = lower half × 22,695,477 (0x15A4E35) + 1, keeping the lower 32 bits of the product. The result is bits 16 to 30 of the new lower half. The upper half (0x4b3e48) is neither read nor changed. This is the runtime library's 32-bit `rand`.

## How it is used

It draws:
- directly, the two world seeds at a new game (0x4416ed and 0x4416f7 in 0x441680, stored at 0x47fb60 and 0x47fb64) and the fresh world seed 1 when the world build starts (0x439769 in 0x439737);
- through RandomShort (0x44066c), the game seed when the game records are reset (0x441965, stored at 0x4ed504), the 32 battle record seeds every turn (0x42fbf7) and, in a network game, the synchronization numbers (0x44243a on the host, 0x4466a6 on the other machines).

Because it shares the lower half with SecondGeneratorNext, the two are not independent. A draw here changes what SecondGeneratorNext gives next.

## Pseudocode

```
u32 lower = u32[0x4b3e44] second_generator_seed_lower           ; 0x4636e0
lower = lower * 22695477 + 1      # keep the lower 32 bits (wraps) ; 0x4636e0-0x4636ea
u32[0x4b3e44] second_generator_seed_lower = lower               ; 0x4636eb
u32 result = (lower >> 16) & 0x7fff    # bits 16 to 30: 0..32767 ; 0x4636f0-0x4636f3
return result                                                    ; 0x4636f8
frame ret, returns result                                       ; 0x4636f8
```
