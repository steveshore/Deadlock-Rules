# 0x4527fe BattleViewMindControlHitEffectShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4527fe |
| Name | BattleViewMindControlHitEffectShow |
| Range | 0x4527fe-0x452815 23 sha256:165ab772cb686edfbc86d563bf2c3041fb65a3252195da13463259611dcd1451 |
| System | 14 |
| File | 14_graphics/0x4527fe_BattleViewMindControlHitEffectShow.md |
| Status | written |
| Build order | 5 |
| Tracker | 1824 |
| Rules | Assets: Effects; UI U10.1 |
| Arguments | stdcall ret 8; target:ptr@[ebp+8] (battle unit record of the unit hit); shooter:ptr@[ebp+0xc] (battle unit record of the Mind Control caster) |
| Returns | none (eax holds what SoundEffectBattleUnitHit 0x4525df left) |
| Reads | none |
| Writes | through SoundEffectBattleUnitHit 0x4525df: a new sprite of group 281 at the target (attached to its sprite while it is alive) and sound 35 mindconh |
| Random | none |
| Calls | 0x4525df SoundEffectBattleUnitHit |
| Called by | 0x42eaec BattleUnitFireStep |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Shows the Mind Control hit on a watched battle's target: SoundEffectBattleUnitHit 0x4525df(target, shooter, 281), which makes the group 281 effect sprite at the target and plays sound 35 mindconh.

## How it is used

Called by the fire step 0x42eaec at 0x42ecfd in a watched battle. Draw order: this routine draws nothing itself; its callee 0x4525df makes one first-generator draw for the pitch (0x44edc2 in 0x44edba) when a sprite is made.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4527fe-0x4527ff
SoundEffectBattleUnitHit 0x4525df(argument 1, argument 2, 0x119)     # target and shooter battle unit records; group 281, the Mind Control hit effect, with sound 35 mindconh ; 0x452801-0x45280c
frame pop ebp; ret 8                                         ; 0x452811-0x452812
```
