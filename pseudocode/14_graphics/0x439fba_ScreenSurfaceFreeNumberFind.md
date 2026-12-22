# 0x439fba ScreenSurfaceFreeNumberFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x439fba |
| Name | ScreenSurfaceFreeNumberFind |
| Range | 0x439fba-0x439fda 32 sha256:744cdc888b9d6d443ec24997a2574d2729fe6e87e48e42ee7e1148cc4ad093cb |
| System | 14 |
| File | 14_graphics/0x439fba_ScreenSurfaceFreeNumberFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1243 |
| Rules | UI U10.1 |
| Arguments | cdecl; none |
| Returns | i32@eax the first surface number from 1 to 9 whose record has no device context (+0x18 is 0); -1 when all 9 are in use |
| Reads | 0x4dcd9c:u32 surface record +0x18 device context (surface records of 28 bytes from 0x4dcd84, indexed by surface number) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x421070 OffScreenPictureWindowSurfaceMake; 0x43a8e2 ScreenPictureCopyToDeviceContext |
| Data | none |
| Tests |  |

## What it does

Returns the lowest surface number from 1 to 9 whose surface record has no device context (0x4dcd84 + 28 x n + 0x18 is 0), or -1 when every one of them is in use; surface 0 is never offered.

## Pseudocode

```
i32 surface = 1                                                 ; 0x439fba
while surface < 10 (signed)     # tested at the end of each pass; the first pass always runs ; 0x439fd1-0x439fd4
{
    if u32[0x4dcd9c + surface * 28] == 0, return surface     # 0x4dcd9c surface record +0x18 device context (surface * 28 as (surface << 3) - surface, times 4): no device context, the surface is free ; 0x439fbf-0x439fce
    surface = surface + 1                                       ; 0x439fd0
}
return -1     # surfaces 1 to 9 all in use                      ; 0x439fd6
frame ret                                                       ; 0x439fd9
```
