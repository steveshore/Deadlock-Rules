# 0x4527e7 BattleViewMindBlastHitEffectShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4527e7 |
| Name | BattleViewMindBlastHitEffectShow |
| Range | 0x4527e7-0x4527fe 23 sha256:8062839348f79f95098754158a9498f030048a69eb04b3bd1fa66b68d185d342 |
| System | 14 |
| File | 14_graphics/0x4527e7_BattleViewMindBlastHitEffectShow.md |
| Status | written |
| Build order | 5 |
| Tracker | 1823 |
| Rules | Assets: Effects; UI U10.1 |
| Arguments | stdcall ret 8; target:ptr@[ebp+8] (battle unit record of the unit hit); shooter:ptr@[ebp+0xc] (battle unit record of the Mind Blast caster) |
| Returns | none (eax holds what SoundEffectBattleUnitHit 0x4525df left) |
| Reads | none |
| Writes | through SoundEffectBattleUnitHit 0x4525df: a new sprite of group 279 at the target (attached to its sprite while it is alive) and sound 34 mindblah |
| Random | none |
| Calls | 0x4525df SoundEffectBattleUnitHit |
| Called by | 0x42eaec BattleUnitFireStep |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Shows the Mind Blast hit on a watched battle's target: SoundEffectBattleUnitHit 0x4525df(target, shooter, 279), which makes the group 279 effect sprite at the target and plays sound 34 mindblah.

## How it is used

Called by the fire step 0x42eaec at 0x42ec4a in a watched battle. Draw order: this routine draws nothing itself; its callee 0x4525df makes one first-generator draw for the pitch (0x44edc2 in 0x44edba) when a sprite is made.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4527e7-0x4527e8
SoundEffectBattleUnitHit 0x4525df(argument 1, argument 2, 0x117)     # target and shooter battle unit records; group 279, the Mind Blast hit effect, with sound 34 mindblah ; 0x4527ea-0x4527f5
frame pop ebp; ret 8                                         ; 0x4527fa-0x4527fb
```
