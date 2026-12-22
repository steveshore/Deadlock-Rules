"""Unit creation/movement and battles (systems 8, 9, 10)."""
import econ, rest, core
from rest import *
def T8(ty, o): return i8(0x498540 + ty * 24 + o)
def BR(): return u32(0x4d10c4)
def bt(u): return u32(u + 4)
def brace(u): return i8(0x4ed50e + u8(u + 0x18) * PLS)
def DEFP(): return i16(BR() + 6)
def ATTP(): return i16(BR() + 8)
def FC(c, r): return 0x4d10cc + r * 27 + c
def on_field(c, r):
    if not 0 <= r < 18: return 0
    if 0 <= c < 18: return 1
    if c < 0 or c >= 27: return 0
    return u8(0x478f4c + r * 9 + c - 18)
def bdraw():
    w32(0x4d1864, u32(0x4d1864) * 0x41c64e6d + 0x3039); return u32(0x4d1864) >> 16
REPLAY = lambda: u32(0x478f44)
DEATH, SPRITE_END, BOOM, SPRITE_SCRIPT, V_JUGHIT, V_JUGWALK, V_JUGEND, V_STEP = (noop(a, 'view 0x%x' % a) for a in (0x452b50, 0x421841, 0x45254c, 0x4218ad, 0x452a38, 0x45287b, 0x452995, 0x4521dc))

@F(0x424132)
def Juggernaut(u): return i16(0x4b8788 + brace(u) * 2) if u8(u + 9) == 2 and T8(bt(u), 11) == 1 else 0
@F(0x4240f3)
def Berserk(u): return i16(0x4b877a + brace(u) * 2) if u8(u + 9) == 1 and T8(bt(u), 11) == 1 else 0
@F(0x42402a)
def MindBlast(u):
    t = u32(u + 0x28)
    return i16(0x4b875e + brace(u) * 2) if bt(u) == 15 and t and T8(bt(t), 11) not in (9, 10) else 0
@F(0x42408a)
def MindControl(u):
    t = u32(u + 0x28)
    return i16(0x4b876c + brace(u) * 2) if bt(u) == 15 and t and T8(bt(t), 11) not in (9, 10) and bt(t) != 22 else 0
ATK = {1:0x4b8742,6:0x4b8742,7:0x4b8742,8:0x4b8742,2:0x4b8796,3:0x4b87b2,4:0x4b87ce,5:0x4b87ce,9:0x4b87ea,10:0x4b8806}
DFN = {1:0x4b8750,6:0x4b8750,7:0x4b8750,8:0x4b8750,2:0x4b87a4,3:0x4b87c0,4:0x4b87dc,5:0x4b87dc,9:0x4b87f8,10:0x4b8814}
def _stat(u, byte, tab):
    v = T8(bt(u), byte)
    if Berserk(u) or Juggernaut(u): v += v
    c = T8(bt(u), 11)
    if c in tab: v += i16(tab[c] + brace(u) * 2)
    if u8(u + 0x16): v >>= 1
    return max(1, v)
@F(0x423c2d)
def AttackOfBattleUnit(u): return _stat(u, 19, ATK)
@F(0x423d6c)
def DefenseOfBattleUnit(u): return _stat(u, 20, DFN)
@F(0x423eab)
def MoveDelayOfBattleUnit(u):
    v = T8(bt(u), 21) + i16(0x4b8830 + brace(u) * 2)
    if Juggernaut(u): v = q(v, 2)
    return max(0, v)
@F(0x423f19)
def FireDelayOfBattleUnit(u):
    v = T8(bt(u), 22)
    if MindControl(u) or MindBlast(u): v += v
    return max(0, v)
@F(0x423f6e)
def RangeSquaredOfBattleUnit(u):
    if Juggernaut(u): return 2
    r = MindControl(u) or T8(bt(u), 23)
    if MindBlast(u): r = s32(r * r)
    return max(2, r)
@F(0x423fdc)
def BaseHitChanceOfBattleUnit(u):
    if Juggernaut(u): return 100
    return UnitRankFromExperience(i16(u + 0xa)) * 15 + i16(0x4b8822 + brace(u) * 2) + 50
@F(0x423aa7)
def TemporaryBattleUnitFillFromMapUnit(m, r):
    fill(r, 0, 0x38); w32(r + 4, i8(m + 6)); w8(r + 0x18, u8(m + 8)); w16(r + 0xa, min(1000, i16(m + 0x28))); w8(r + 9, u8(m + 0x24))
    w8(r + 0x16, 0xff if u8(0x4ed515 + i8(m + 8) * PLS) & 1 else 0)
def _tmp(m, fn): r = SCR + 0x500; TemporaryBattleUnitFillFromMapUnit(m, r); return fn(r)
@F(0x423b25)
def AttackOfMapUnit(m): return _tmp(m, AttackOfBattleUnit)
@F(0x423b46)
def DefenseOfMapUnit(m): return _tmp(m, DefenseOfBattleUnit)
@F(0x423ba9)
def FireDelayOfMapUnit(m): return _tmp(m, FireDelayOfBattleUnit)
@F(0x423bca)
def BaseHitChanceOfMapUnit(m): return _tmp(m, BaseHitChanceOfBattleUnit)
@F(0x4239ff)
def StrengthOfMapUnit(m):
    s = s32(AttackOfMapUnit(m) * DefenseOfMapUnit(m)); s = s32(s * BaseHitChanceOfMapUnit(m)); s = q(s, max(1, FireDelayOfMapUnit(m)))
    return q(s, 10) if T8(i8(m + 6), 11) == 9 else s
econ.AttackOfMapUnit = AttackOfMapUnit

# ---- unit creation, cargo, movement ----
@F(0x4223ae)
def SeaTransportWithFreeSlotFind(u):
    while u:
        if i8(u + 6) == 12:
            m = u32(0x477928)
            if not (m and i8(0x4ed50d + i8(m + 8) * PLS) >= 3 and u16(m + 0x36) != u16(u + 0x36)):
                if any(u32(u + 0x48 + k * 4) == 0 for k in range(3)): return u
        u = u32(u + 0x54)
    return 0
@F(0x42240c)
def SeaTransportFreeCargoSlotFind(t):
    if i8(t + 6) == 12:
        for k in range(3):
            if u32(t + 0x48 + k * 4) == 0: return k
    else: dbg(0x477c85)
    return -1
@F(0x42243d)
def UnitBoardSeaTransport(u):
    t = SeaTransportWithFreeSlotFind(u)
    if t == 0: dbg(0x477cc7); return 0
    if u16(t + 0x36) != u16(u + 0x36): ComputerTaskForceBoardingUnitJoinOrDisband(t, u)
    k = SeaTransportFreeCargoSlotFind(t)
    if k == -1: dbg(0x477cad); return 0
    w32(u + 0x44, 0); w32(u + 0x48, t); w32(t + 0x48 + k * 4, u); return 1
@F(0x422521)
def TerritoryHasRoomForUnitType(t, ty):
    u = u32(t + 0x76)
    if T8(ty, 11) == 9 and FinishedBuildingOfFamilyFind(t, 10, 0) == -1: return 0
    if u8(t + 0x21) == 0 and T8(ty, 17) == 1: return SeaTransportWithFreeSlotFind(u)
    if u8(t + 0x21) != 0 and T8(ty, 17) == 2: return 0
    cat, lim = (SeaStackCategoryOfUnit, 0x498530) if u8(t + 0x21) == 0 else (LandStackCategoryOfUnit, 0x498520)
    m = SCR + 0x580; fill(m, 0, 0x5c); w8(m + 7, T8(ty, 11)); c = cat(m); n = 0
    while u: n += cat(u) == c; u = u32(u + 0x54)
    return 1 if n < i32(lim + c * 4) else 0
@F(0x422656)
def UnitCreateInTerritory(t, owner, ty):
    head = t + (0x76 if i8(t + 0x20) == owner else 0x7a)
    if not TerritoryHasRoomForUnitType(t, ty): return 0
    u = UnitListAddRecordFromFreeList(head)
    if u == 0: return 0
    c = 0x571da6 + i8(t + 0x20) * 2; w16(c, u16(c) + 1); w16(u, u16(c)); w16(u + 2, 0); w8(u + 6, ty); w8(u + 7, T8(ty, 11)); w8(u + 8, owner)
    w8(u + 0xa, u8(0x498550 + ty * 24)); w8(u + 0x24, 0); w16(u + 0x36, 0); w16(u + 0x28, 0); w16(u + 0x2a, 0); w8(u + 0x25, 0); w8(u + 0x26, 100)
    nm = sprintf(0x477d59, (u32(0x4a1068 + race_of(i8(u + 8)) * 4), u32(0x4a14ec + ty * 4), u16(u) & 0x3ff)).encode('latin-1')[:24]
    wr(u + 0xb, nm.ljust(24, b'\0'))
    for o in (0x38, 0x40, 0x3c): w32(u + o, t)
    return u
@F(0x4224ef)
def TransportCargoMoveWithTransport(s, t, a, b):
    for k in range(3):
        if u32(s + 0x48 + k * 4): UnitListMoveUnit(u32(s + 0x48 + k * 4), t, a, b)
@F(0x422f9c)
def RouteSearchToTarget(start, target, budget, mode, p, flag):
    FlagBitsOfAllTerritoriesClear(flag); RouteCostsOfPlayerSetAll(1000, p)
    w32(0x4bf66c, start); w32(0x477a28, target); w32(0x477a2c, 10000)
    if budget: RouteSearchStep(start, 0, budget, mode, p, flag)
@F(0x422886)
def UnitMoveToTerritory(u, d, came):
    ty = i8(u + 6); ow = i8(u + 8); mode = T8(ty, 17)
    if mode == 1: mode = 5
    RouteSearchToTarget(u32(u + 0x38), d, T8(ty, 16), mode, ow, (0x1000 << (ow & 31)) & 0xffffffff)
    cost = i16(d + 0x662 + ow * 2); cur = u32(u + 0x3c)
    a = cur + (0x76 if u8(cur + 0x20) == u8(u + 8) else 0x7a)
    if T8(ty, 16) < cost: return 0
    if u8(d + 0x20) == u8(u + 8):
        if not TerritoryHasRoomForUnitType(d, ty): return 0
        b = d + 0x76
    else:
        if (u8(d + 0x21) == 0 and mode == 5) or (u8(d + 0x21) and mode == 2): return 0
        b = d + 0x7a
    UnitListMoveUnit(u, d, a, b)
    if i8(u + 0x25) == 10 or (i8(u + 0x25) == 12 and u8(d + 0x20) != u8(u + 8)): w8(u + 0x25, 0)
    if i8(u + 6) == 12: TransportCargoMoveWithTransport(u, d, a, b)
    elif mode == 5:
        if u32(u + 0x48): UnitLeaveShip(u)
        if u8(d + 0x21) == 0: UnitBoardSeaTransport(u)
    w8(u + 0xa, u8(0x498550 + i8(u + 6) * 24) - (cost & 0xff)); w32(u + 0x40, came if came else u32(u + 0x3c)); return 1
NotEnoughStuffBoxShow = noop(0x4436ef, 'NotEnoughStuffBoxShow')
@F(0x429696)
def UnitQueueAddUnit(t, p, b, ty):
    c = T8(ty, 11); fam = 8 if c == 3 else 7 if c in (4, 5) else 9 if c in (6, 7, 8) else 10 if c == 9 else 4
    if i8(b + 5) != fam: return -1
    for z in range(4):
        if u8(b + 0x23 + z) == 0:
            paid = b + 0x5c + z * 0x2c; fill(paid, 0, 0x2c)
            if ty == 24 and i16(t + 0x30) < 101: return -1
            cost = SCR + 0x700; PriceOfUnitType(p, ty, cost); r = BuildingOrUnitPay(p, t, cost, paid)
            if not r & 0xf001:
                w16(b + 0x28 + z * 2, i32(cost) if r == 0 else 0xffff); w8(b + 0x23 + z, ty)
                if ty == 24: w16(t + 0x30, u16(t + 0x30) - 100); TerritoryWorkersAssignAutomatically(t)
            elif i8(t + 0x20) == i32(0x4dd920): NotEnoughStuffBoxShow(u32(0x498540 + ty * 24), r, cost)
            return r
    return -1
@F(0x4298d5)
def UnitQueueBuildUnits(t, b, out):
    if u16(b + 0x14): return
    anyf = 0; fin = [0] * 4; ow = i8(t + 0x20)
    for z in range(4):
        ty = i8(b + 0x23 + z); lab = b + 0x28 + z * 2
        if ty and i16(lab) >= 0:
            while out != 0 and i16(lab) > 0: w16(lab, u16(lab) - 1); out -= 1
            if i16(lab) <= 0:
                if T8(ty, 11) in (4, 5):
                    if u16(b + 0x10): pt = TE + i16(b + 0x10) * TES
                    else: dbg(0x478512); raise Unported('ship in NULL territory')
                else: pt = t
                if UnitCreateInTerritory(pt, ow, ty):
                    w8(b + 0x23 + z, 0); w16(lab, 0); fill(b + 0x5c + z * 0x2c, 0, 0x2c)
                    EventMessagePost(ow, 55, u32(0x498540 + ty * 24), t, 0, 0); anyf = 1; fin[z] = ty
    UnitQueueCloseGaps(b)
    if u8(b + 2) & 8:
        for z in range(4):
            if fin[z]:
                r = UnitQueueAddUnit(t, PL + ow * PLS, b, fin[z]); nm = u32(0x498540 + fin[z] * 24)
                if not r & 0xf001: EventMessagePost(ow, 52, nm, t, 0, 0)
                else: EventMessagePost(ow, 57, nm, 0, 0, 0)
    if anyf and u16(b + 0x28) == 0: EventMessagePost(ow, 56, u32(0x4979a4 + i8(b + 4) * 40), t, 0, 0)
econ.UnitQueueBuildUnits = UnitQueueBuildUnits; rest.TerritoryHasRoomForUnitType = TerritoryHasRoomForUnitType

# ---- battle set-up ----
@F(0x42b768)
def BattleIsMissileOnly():
    allw = 1; d = 0; u = u32(BR() + 0x58)
    while u:
        if T8(bt(u), 11) != 9: allw = 0
        if u8(u + 0x18) == DEFP(): d = 1
        u = u32(u + 0x30)
    return 0 if not allw and d else 1
@F(0x42b7cd)
def BattleIsSkipped():
    if u32(0x4bfdd0): return 1 if u32(0x4bfdcc) == 0 else 0
    if u32(0x4bfdcc) == 0: return 1
    u = u32(BR() + 0x58)
    while u:
        if u8(u + 0x17) and T8(bt(u), 11) == 9: return 0
        u = u32(u + 0x30)
    return 1
@F(0x42b830)
def BattleFieldBuildingBlockMark(c, r, size):
    e = size * 3 - 1
    for y in range(r, r + e):
        for x in range(c, c + e): w8(FC(x, y), u8(FC(x, y)) | 3)
@F(0x42b876)
def BattleFortificationCoverLayerFill():
    fill(0x4d12b2, 0, 0x1e6); u = u32(BR() + 0x58)
    while u:
        if u8(u + 0x17) and T8(bt(u), 11) == 10:
            R = RangeSquaredOfBattleUnit(u); c0, r0 = i8(u + 0x19), i8(u + 0x1a)
            for y in range(max(0, r0 - R), min(18, r0 + R)):
                for x in range(max(0, c0 - R), min(27, c0 + R)):
                    if (c0 - x) ** 2 + (r0 - y) ** 2 < R: a = 0x4d12b2 + y * 27 + x; w8(a, u8(a) + 10)
        u = u32(u + 0x30)
@F(0x42dd0c)
def BattleCellMoveCost(c, r):
    m = u32(0x4d186c)
    if not on_field(c, r): return 0x8000
    v = u8(FC(c, r))
    if m == 1 and v & 2: return 0x8000
    if m != 3 and v & 1: return 50
    if m == 1:
        k = 1 if v & 4 else i32(0x478f0c + (v >> 4) * 4)
        return k + u8(0x4d12b2 + r * 27 + c) if u32(0x478f48) else k
    if m == 2: return 1 if v >> 4 == 6 else 50
    return 1 if m == 3 else 50
@F(0x42b985)
def BattleUnitStartCellChoose(u):
    ty = bt(u)
    if T8(ty, 11) == 9: w8(u + 0xc, 0x7f); w8(u + 0xd, 9); return
    att = u8(u + 0x18) == ATTP()
    if u8(BR() + 0xb): ct, rt, n = (0x47914c, 0x479182, 54) if att else (0x4791b8, 0x479200, 72)
    else: ct, rt, n = (0x479248 if att else 0x479290), 0x479200, 72
    w32(0x4d186c, T8(ty, 17))
    if u32(0x4d186c) == 3: w32(0x4d186c, 1)
    w32(0x478f48, 0); pl = i32(0x4bfdcc if att else 0x4bfdd0) + u16(u32(u)) % 4
    while n > pl:
        if (BattleCellMoveCost(u8(ct + pl), u8(rt + pl)) & 0xffffffff) < 19: break
        pl += 1
    if n <= pl: pl = u32(0x4bfdcc if att else 0x4bfdd0) % n
    w8(u + 0xc, u8(ct + pl)); w8(u + 0xd, u8(rt + pl))
    if T8(ty, 11) == 3 and u8(BR() + 0xb) and att: w8(u + 0xc, u8(u + 0xc) + 5)
@F(0x42bb67)
def BattleUnitRetreatTerritoryChoose(u):
    ty = bt(u)
    if ty == 22 or T8(ty, 11) in (10, 9) or Berserk(u): return -1
    bat = u32(BR() + 2); side = u8(u + 0x18)
    for w in range(7):
        bits = i16(bat + 0x5c0 + w * 2); b = 0
        while bits and b < 16:
            if bits & 1:
                t = TE + (w * 16 + b) * TES
                if i8(t + 0x20) == side and u8(t + 0x7e) and not u8(t + 0x1d) & 1 and TerritoryHasRoomForUnitType(t, ty) and (T8(ty, 11) != 3 or i8(t + 0x6d + side) <= s32(ty)):
                    v = u32(t + 0x7a); found = 0
                    while v and not found: found = 0 if UnitIsOnCovertMission(v) else 1; v = u32(v + 0x54)
                    if not found: return u16(t + 0x1a)
            b += 1; bits >>= 1
    return -1
@F(0x42bcbc)
def BattleUnitAddFromMapUnit(m):
    cl = T8(i8(m + 6), 11); R = BR()
    if UnitIsOnCovertMission(m) or (cl == 9 and i8(m + 8) == DEFP()): return 0
    if u32(0x4cb594) == u32(0x4cb598): return 0
    u = 0x4bfdd4 + u32(0x4cb594) * 0x38; w32(0x4cb594, (u32(0x4cb594) + 1) % 840)
    if u32(R + 0x5c): w32(u32(R + 0x5c) + 0x30, u)
    else: w32(R + 0x58, u)
    w32(R + 0x5c, u); w32(u + 0x30, 0); w32(u + 4, i8(m + 6))
    side = u8(R + 8) if T8(bt(u), 11) == 9 and i8(m + 8) not in (DEFP(), ATTP()) else u8(m + 8)
    w8(u + 0x18, side); w8(u + 8, side)
    s = u8(m + 8) & 31; w8(R + 0xa, u8(R + 0xa) | ((1 << s) & 0xff))
    o = i8(m + 0x24)
    w8(u + 9, 0 if (u8(u + 0x18) == ATTP() and o == 19) or (u8(u + 0x18) == DEFP() and o == 2) else o)
    w16(u + 0xa, u16(m + 0x28)); w16(u + 0x10, u16(m + 0x2c))
    w16(u + 0x12, q(DefenseOfBattleUnit(u) * i8(m + 0x26) + 50, 100))   # x87 0.01 + 0.5, truncated
    if i8(m + 0x26) > 0 and u16(u + 0x12) == 0: w16(u + 0x12, 1)
    w16(u + 0x14, BattleUnitRetreatTerritoryChoose(u)); w8(u + 0x16, 0xff if u8(0x4ed515 + i8(m + 8) * PLS) & 1 else 0)
    if cl != 10: w32(u, m)
    if bt(u) != 22 and cl != 10: BattleUnitStartCellChoose(u)
    w8(u + 0xe, 8 if u8(u + 0x18) == ATTP() else 2); w8(u + 0x17, 1); w8(u + 0x18, u8(u + 8))
    w8(u + 0x1b, u8(u + 0xc)); w8(u + 0x19, u8(u + 0xc)); w8(u + 0x1c, u8(u + 0xd)); w8(u + 0x1a, u8(u + 0xd)); w8(u + 0x1d, u8(u + 0xe))
    w16(u + 0x1e, u16(u + 0x10)); w32(u + 0x28, 0); w32(u + 0x2c, 0); w8(u + 0x20, MoveDelayOfBattleUnit(u)); w8(u + 0x21, FireDelayOfBattleUnit(u)); w8(u + 0x22, 0)
    if cl == 9:
        w16(u + 0x12, DefenseOfBattleUnit(u) & 0xff); w8(u + 9, 18)
        if u32(0x47fab0) == 0xffffffff and text(m + 0xb) == text(0x4792f7): w16(u + 0xa, 0x56ce)
    if bt(u) == 15:
        w8(R + (0xc if u8(u + 0x18) == DEFP() else 0xd), 1)
        if u32(0x47fab0) == 0xffffffff and text(m + 0xb) == text(0x4792d8): w16(u + 0xa, 0x56ce)
    if T8(bt(u), 17) != 3 and bt(u) != 22 and cl != 10: a = FC(i8(u + 0x19), i8(u + 0x1a)); w8(a, u8(a) | 1)
    k = 0x4bfdcc if u8(u + 0x18) == ATTP() else 0x4bfdd0; w32(k, u32(k) + 1); return u
@F(0x449ed5)
def ConstructionSitePictureGroup(b):
    t = u32(0x577f7c); pr = SCR + 0x740; PriceOfBuildingType(PL + i8(t + 0x20) * PLS, i8(b + 4), i8(t + 0x21), pr)
    pc = q(s32((i32(pr) - i16(b + 0x14)) * 100), i32(pr)); two = i8(0x4979ad + i8(b + 4) * 40) == 2
    if not u8(b + 2) & 2: return 100 if two else 99
    return (93 if pc < 30 else 94 if pc < 60 else 95) + (3 if two else 0)
def place(u, c, r):
    for o in (0x1b, 0xc, 0x19): w8(u + o, c)
    for o in (0x1c, 0xd, 0x1a): w8(u + o, r)
@F(0x42c024)
def BattleBuildingOrFortificationAddFromBuilding(b):
    R = BR(); c = rem(i8(b + 7), 6) * 3 + 1; r = q(i8(b + 7), 6) * 3 + 1; size = i8(0x4979ad + i8(b + 4) * 40); r -= ((size - 1) * 3) & 0xff
    BattleFieldBuildingBlockMark(c, r, size); T_ = u32(R + 2); P = PL + DEFP() * PLS; pr = SCR + 0x780
    if i8(b + 5) == 14 and u16(b + 0x14) == 0 and u8(b + 2) & 4:
        m = SCR + 0x7c0; fill(m, 0, 0x5c); w8(m + 8, u8(R + 6)); w8(m + 6, u8(b + 4) + 0xf7); w8(m + 0x24, 19); w8(m + 0x26, 100)
        PriceOfBuildingType(P, i8(b + 4), i8(T_ + 0x21), pr)
        w16(m + 0x2c, 0 if i32(pr) == 0 else q(T8(i8(m + 6), 20) * i16(b + 0x14), i32(pr)))
        u = BattleUnitAddFromMapUnit(m)
        if u: w32(u, b); place(u, c, r)
    elif u32(0x4d03bc) != u32(0x4d03c0):
        e = 0x4cb59c + u32(0x4d03bc) * 20; w32(0x4d03bc, (u32(0x4d03bc) + 1) % 1000)
        if u32(R + 0x64): w32(u32(R + 0x64) + 0x10, e)
        else: w32(R + 0x60, e)
        w32(R + 0x64, e); w32(e + 0x10, 0); w32(e, b); w16(e + 4, i8(b + 4)); w8(e + 6, c); w8(e + 7, r); w16(e + 8, 0)
        if u16(b + 0x14): sv = u32(0x577f7c); w32(0x577f7c, T_); w16(e + 0xa, 2 * ConstructionSitePictureGroup(b)); w32(0x577f7c, sv)
        else: w16(e + 0xa, 0xfffe if i8(b + 5) == 14 else 0)
        w8(e + 0xc, u8(b + 6)); PriceOfBuildingType(P, i8(b + 4), i8(T_ + 0x21), pr); hp = 0x4979ca + i16(e + 4) * 40
        w16(e + 0xe, u8(hp) if i32(pr) == 0 else q(s32((i32(pr) - i16(b + 0x14)) * i8(hp)), i32(pr)) & 0xff)
@F(0x42c2bd)
def BattleFieldFillFromSettlementSquares(sqs):
    fill(0x4d10cc, 0, 0x1e6); fill(0x4d12b2, 0, 0x1e6)
    def o(c, r, v): w8(FC(c, r), u8(FC(c, r)) | v & 0xff)
    for n in range(36):
        c, r = 3 * (n % 6), 3 * (n // 6); ty = i16(sqs + n * 32 + 2); ty = 6 if ty == 0xfff else ty & 15
        for y in range(3):
            for x in range(3): o(c + x, r + y, ty << 4)
        a = BR() + 0x10 + n * 2
        if u32(0x478f44) == 0: w16(a, i8(sqs + n * 32 + 0x10))
        L_ = u16(a)
        if L_ not in (0, 2, 4): o(c, r, 4)
        if L_ & 4: o(c, r + 1, 4); o(c, r + 2, 4)
        if L_ == 1: o(c, r + 1, 4)
        if L_ & 2: o(c + 1, r, 4); o(c + 2, r, 4)
        if L_ == 8: o(c + 1, r, 4)
@F(0x42c62a)
def BattleMilitiaPlaceAroundBuilding(e):
    m = SCR + 0x840; fill(m, 0, 0x5c); w8(m + 8, u8(BR() + 6)); w8(m + 6, 22); w8(m + 0x24, 3); w8(m + 0x26, 100)
    if e == 0: return
    c, r, left = u8(e + 6), u8(e + 7), i8(u32(e) + 0x18)
    if left == 0: return
    def put(c, r):
        u = BattleUnitAddFromMapUnit(m)
        if u: place(u, c, r); w8(FC(c, r), u8(FC(c, r)) | 1)
    free = lambda c, r: not u8(FC(c, r)) & 1
    if free(c, r):
        put(c, r); left -= 1
        if left == 0: return
    for run in range(1, 36):
        st = 1 if run % 2 == 0 else -1
        if c < 0 or c >= 18: r += run * st
        else:
            for _ in range(run):
                r += st
                if 0 <= r < 18 and free(c, r):
                    put(c, r); left -= 1
                    if left == 0: return
        if r < 0 or r >= 18: c += run * st
        else:
            for _ in range(run):
                c += st
                if 0 <= c < 18 and free(c, r):
                    put(c, r); left -= 1
                    if left == 0: return
    if c >= 18: return
    for _ in range(36):
        r -= 1
        if 0 <= r < 18 and free(c, r):
            put(c, r); left -= 1
            if left == 0: return
@F(0x42cefa)
def BuildingFootprintNearestCell(e, c, r, pc, pr):
    sp = i8(0x4979ad + i16(e + 4) * 40) * 3 - 2; a, b = u8(e + 6), u8(e + 7)
    w32(pc, (a + sp if c > a + sp else c) if c > a else a); w32(pr, (b + sp if r > b + sp else r) if r > b else b)
def nearest(e, u): BuildingFootprintNearestCell(e, i8(u + 0x19), i8(u + 0x1a), SCR + 0x600, SCR + 0x604); return i32(SCR + 0x600), i32(SCR + 0x604)

# ---- damage ----
@F(0x428b39)
def BuildingRecordFree(b):
    H = 0x4bf914; r = u32(0x4bf918)
    while r:
        if r == b:
            if u32(b + 0x110): w32(u32(b + 0x110) + 0x10c, u32(b + 0x10c))
            if u32(b + 0x10c): w32(u32(b + 0x10c) + 0x110, u32(b + 0x110))
            if b == u32(0x4bf918): w32(0x4bf918, u32(b + 0x10c))
            fill(b, 0, 0x114); w32(b + 0x10c, u32(H)); w32(b + 0x110, 0); w32(u32(H) + 0x110, b); w32(H, b); return
        r = u32(r + 0x10c)
    dbg(0x4784b8)
@F(0x428c4a)
def BuildingOnSquareRemove(t, s):
    b = sq(t, s)
    if b == 0: return 0
    BuildingFootprintClear(t, rem(s, 6), q(s, 6), i8(0x4979ad + i8(b + 4) * 40)); BuildingRecordFree(b); return 1
@F(0x451067)
def UnitExperienceGain(u):
    if i16(u + 0x28) < 500:
        w16(u + 0x28, u16(u + 0x28) + RandomBelowLimit(70, 0x4a72a4) + 30); r = UnitRankFromExperience(i16(u + 0x28))
        if r != i16(u + 0x2a):
            w16(u + 0x2a, r)
            if r in (1, 2): EventMessagePost(i8(u + 8), r + 1, u + 0xb, 0, 0, 0)
@F(0x42cf85)
def BattleUnitDamageAddAndDestroy(u, amount, nosprite):
    if u8(u + 0x17) == 0: return
    if u16(u + 0xa) != 0x56ce or amount == 42: w16(u + 0x1e, u16(u + 0x1e) + amount)
    if DefenseOfBattleUnit(u) > i16(u + 0x1e): return
    k = 0x4bfdd0 if u8(u + 0x18) == DEFP() else 0x4bfdcc; w32(k, u32(k) - 1); w8(u + 0x17, 0); mt = T8(bt(u), 17)
    def clr(c, r): w8(FC(c, r), u8(FC(c, r)) & 0xfe)
    if mt != 3:
        clr(i8(u + 0x1b), i8(u + 0x1c))
        if mt == 2: clr(i8(u + 0x19), i8(u + 0x1a))
    cl = T8(bt(u), 11)
    if u32(0x478f44): DEATH(u, nosprite); return   # replay only: sprites and sounds
    if cl == 10: BattleFortificationCoverLayerFill(); BuildingOnSquareRemove(u32(BR() + 2), i8(u32(u) + 7))
@F(0x42d137)
def BattleBuildingHitDamageAdd(e, dmg):
    w16(e + 8, u16(e + 8) + dmg)
    if i16(e + 8) < i16(e + 0xe): return
    fam = i8(0x4979ab + i16(e + 4) * 40)
    if fam == 3:
        u = u32(BR() + 0x58); a, b = u8(e + 6), u8(e + 7)
        while u:   # upper bounds are unsigned tests (a negative cell fails)
            if a - 1 <= i8(u + 0x19) and (i8(u + 0x19) & 0xffffffff) <= a + 3 and b - 1 <= i8(u + 0x1a) and (i8(u + 0x1a) & 0xffffffff) <= b + 3: BattleUnitDamageAddAndDestroy(u, 3, 0)
            u = u32(u + 0x30)
    if u32(0x478f44) == 0:
        if fam != 13: BuildingOnSquareRemove(u32(BR() + 2), i8(u32(e) + 7))
        return
    # replay: explosions 0x45254c(c, r, 1) over the footprint (family 3: two more each side), row by row

# ---- target choice ----
def _picked(test):
    n = 0; u = u32(BR() + 0x58)
    while u:
        if test(u) and T8(bt(u), 11) == 9:
            if n == u32(0x4bfdc8): return 1
            n += 1
        u = u32(u + 0x30)
    return 0
@F(0x42d26d)
def BattleUnitPickedByEnoughWarheads(t): return _picked(lambda u: u32(u + 0x28) == t)
@F(0x42d2c0)
def BattleBuildingPickedByEnoughWarheads(e): return _picked(lambda u: u32(u + 0x2c) == e and u32(u + 0x28) == 0)
@F(0x42d319)
def BattleUnitTargetNearestEnemyFortification(c, inr):
    wh = T8(bt(c), 11) == 9; best = 0; bd = bl = 0xffffffff; f = u32(BR() + 0x58)
    while f:
        if T8(bt(f), 11) == 10 and u8(f + 0x17) and u8(f + 0x18) != u8(c + 0x18) and not (wh and BattleUnitPickedByEnoughWarheads(f)):
            d = (i8(c + 0x19) - i8(f + 0x19)) ** 2 + (i8(c + 0x1a) - i8(f + 0x1a)) ** 2
            if inr == 0 or d <= RangeSquaredOfBattleUnit(c):
                if d < bd: bd = d; best = f
                elif d == bd:
                    l = (DefenseOfBattleUnit(f) - i16(f + 0x1e)) & 0xffffffff
                    if l < bl: bl = l; best = f
        f = u32(f + 0x30)
    w32(c + 0x28, best); w32(0x4d1868, bd); return bd
@F(0x42d423)
def BattleUnitBuildingTargetChoose(u, inr):
    wh = T8(bt(u), 11) == 9; best = 0; bd = 0xffffffff; bh = 0 if wh else 0xffffffff; o = u8(u + 9); want = o - 4 if o > 4 else 0
    if o == 18:
        if BattleUnitTargetNearestEnemyFortification(u, inr) != 0xffffffff: return u32(0x4d1868)
        want = 0
    e = u32(BR() + 0x60)
    while e:
        fam = i8(0x4979ab + i16(e + 4) * 40)
        if i16(e + 8) < i16(e + 0xe) and (want == 0 or fam == want):
            c, r = nearest(e, u); d = (i8(u + 0x19) - c) ** 2 + (i8(u + 0x1a) - r) ** 2; h = (i16(e + 0xe) - i16(e + 8)) & 0xffffffff
            if wh:
                if not BattleBuildingPickedByEnoughWarheads(e):
                    if fam == 10: h += 50
                    if h > bh: bh, bd, best = h, d, e
            elif inr == 0 or d <= RangeSquaredOfBattleUnit(u):
                if d < bd: bd, best = d, e
                elif d == bd and h < bh: bh, best = h, e
        e = u32(e + 0x10)
    if best == 0 and want:
        w8(u + 9, 4); bd = BattleUnitBuildingTargetChoose(u, inr); w8(u + 9, o)
    w32(u + 0x2c, best); w32(0x4d1868, bd); return bd
@F(0x42d5e0)
def BattleBuildingPickedByJuggernaut(e):
    u = u32(BR() + 0x58)
    while u:
        if u32(u + 0x2c) == e and Juggernaut(u): return 1
        u = u32(u + 0x30)
    return 0
@F(0x42d619)
def JuggernautBuildingTargetChooseAndHit(u, firing):
    w32(u + 0x28, 0); w32(0x4d1868, 9999); e = u32(u + 0x2c)
    if e:
        c, r = nearest(e, u)
        if (i8(u + 0x19) - c) ** 2 + (i8(u + 0x1a) - r) ** 2 <= 2:
            w32(0x4d1868, 0)
            if firing:
                BattleBuildingHitDamageAdd(e, AttackOfBattleUnit(u) & 0xffff); BattleUnitDamageAddAndDestroy(u, 2, 0)
                if REPLAY(): V_JUGHIT(u)
                return
            if i16(e + 8) < i16(e + 0xe): return
            w32(u + 0x2c, 0); JuggernautBuildingTargetChooseAndHit(u, firing); return
        if REPLAY(): V_JUGWALK(u)
        return
    bd = 0xffffffff; e = u32(BR() + 0x60)
    while e:
        if i8(0x4979ab + i16(e + 4) * 40) != 1 and i16(e + 8) < i16(e + 0xe) and not BattleBuildingPickedByJuggernaut(e):
            c, r = nearest(e, u); d = (i8(u + 0x19) - c) ** 2 + (i8(u + 0x1a) - r) ** 2
            if d < bd: w32(u + 0x2c, e); bd = d
        e = u32(e + 0x10)
    if u32(u + 0x2c) == 0: w8(u + 9, 4); BattleUnitTargetChooseOnMoveOrFire(u, firing); w8(u + 9, 2)
@F(0x42d7ae)
def BattleWarheadTargetChoiceAndDetonation(w):
    if u32(w + 0x28) or u32(w + 0x2c) or i8(w + 0x19) != 127:
        t, e = u32(w + 0x28), u32(w + 0x2c)
        if t: tc, tr = i8(t + 0x19), i8(t + 0x1a)
        elif e: tc, tr = nearest(e, w)
        else: tc, tr = 9, i8(w + 0x1a)
        if i8(w + 0x19) == 127: w8(w + 0x19, 32); w8(w + 0x1a, tr)
        if i8(w + 0x19) <= tc:
            BattleUnitDamageAddAndDestroy(w, 127, 0); at = AttackOfBattleUnit(w)
            if u32(w + 0x28): BattleUnitDamageAddAndDestroy(u32(w + 0x28), at, 0)
            elif u32(w + 0x2c): BattleBuildingHitDamageAdd(u32(w + 0x2c), at & 0xffff)
            sp = q(at, 2); u = u32(BR() + 0x58)
            while u:
                if u16(w + 0xa) == 0x56ce: BattleUnitDamageAddAndDestroy(u, 42, 0)
                elif u != w and u != u32(w + 0x28) and abs(i8(u + 0x19) - tc) <= 1 and abs(i8(u + 0x1a) - tr) <= 1 and T8(bt(u), 17) != 3: BattleUnitDamageAddAndDestroy(u, sp, 0)
                u = u32(u + 0x30)
            # replay: 3x3 explosions 0x45254c(c, r, kind) kind = (row==tr)+(col==tc)
            return
        # replay: 0x4218ad(u32(w+0x24),1,1) when dist^2 <= 16, sprite not 0 and u16(sprite+0x2c)==0
        w32(0x4d1868, 9999); return
    if u16(w + 0xa) == 0x56ce: w32(0x4d1868, 9999); w8(w + 0x19, 32); return
    n = 0; u = u32(BR() + 0x58)
    while u: n += T8(bt(u), 11) == 9; u = u32(u + 0x30)
    w32(0x4bfdc8, 0)
    while u32(0x4bfdc8) < n:
        if u8(w + 9) != 3 and BattleUnitBuildingTargetChoose(w, 0) != 0xffffffff: w32(0x4d1868, 9999); return
        bl = 0; c = u32(BR() + 0x58)
        while c:
            if u8(c + 0x17) and u8(c + 0x18) != u8(w + 0x18) and not BattleUnitPickedByEnoughWarheads(c):
                l = DefenseOfBattleUnit(c) - i16(c + 0x1e)
                if bl < l: w32(w + 0x28, c); bl = l
            c = u32(c + 0x30)
        if u32(w + 0x28): w32(0x4d1868, 9999); return
        w32(0x4bfdc8, u32(0x4bfdc8) + 1)
    w8(w + 0x19, 32); w32(0x4d1868, 9999)
@F(0x42da92)
def BattleUnitTargetChooseOnMoveOrFire(u, inr):
    if T8(bt(u), 11) == 9: BattleWarheadTargetChoiceAndDetonation(u); return
    if Juggernaut(u): JuggernautBuildingTargetChooseAndHit(u, inr); return
    best = 0; bd = 0xffffffff; be = bs = last = 0
    if u8(u + 0x18) == DEFP() or u8(u + 9) == 3: w32(u + 0x2c, 0)
    else:
        w32(u + 0x28, 0); bd = BattleUnitBuildingTargetChoose(u, inr)
        if u8(u + 9) == 18 and u32(u + 0x28): w32(0x4d1868, bd); return
        if u8(u + 9) >= 4 and u32(u + 0x2c): w32(u + 0x28, 0); w32(0x4d1868, bd); return
    c = u32(BR() + 0x58)
    while c:
        s = 0
        if u8(c + 0x17) and u8(c + 0x18) != u8(u + 0x18):
            w32(u + 0x28, c); d = (i8(u + 0x19) - i8(c + 0x19)) ** 2 + (i8(u + 0x1a) - i8(c + 0x1a)) ** 2
            if inr == 0 or RangeSquaredOfBattleUnit(u) >= d:
                if d <= 2: s += 256
                if u32(c + 0x28) == u: s += 128
                if d <= bd:
                    s += 64
                    if d < bd: bd = d; bs &= 0xffffffbf
                if DefenseOfBattleUnit(c) - i16(c + 0x1e) <= AttackOfBattleUnit(u): s += 32
                if u32(c + 0x2c): s += 16
                if i16(c + 0x1e) > 0: s += 8
                if bt(c) == 6: s += 4
                x = i16(c + 0xa) & 0xffffffff
                if x >= be:
                    s += 2
                    if x > be: be = x; bs &= 0xfffffffd
                # the random tie-break (score == best and distance < best) never runs
                if s > bs: best, bs, bd, be = c, s, d, x
        c = u32(c + 0x30)
    w32(u + 0x28, best); w32(0x4d1868, bd)

# ---- movement on the field ----
@F(0x42de4b)
def BattlePathQueueAddCell(c, r): n = i32(0x4d1c74); w8(0x4d1870 + n * 2, c); w8(0x4d1871 + n * 2, r); w32(0x4d1c74, rem(n + 1, 512))
@F(0x42de83)
def BattlePathQueueTakeCell(pc, pr):
    h = i32(0x4d1c70)
    if h == i32(0x4d1c74): return 0
    w32(pc, u8(0x4d1870 + h * 2)); w32(pr, u8(0x4d1871 + h * 2)); w32(0x4d1c70, rem(h + 1, 512)); return 1
@F(0x42ded8)
def BattlePathCostMapFloodFromTarget(tc, tr, mc, mr):
    bm = 0x8000; M = lambda c, r: 0x4d1498 + r * 54 + c * 2
    wr(0x4d1498, b'\x00\x80' * (18 * 27)); w32(0x4d1c74, 0); w32(0x4d1c70, 0)
    if on_field(tc, tr): w16(M(tc, tr), 0)
    BattlePathQueueAddCell(tc, tr)
    while BattlePathQueueTakeCell(SCR + 0x610, SCR + 0x614):
        c0, r0 = u32(SCR + 0x610), u32(SCR + 0x614); own = u16(M(c0, r0))
        for k in range(4):
            c, r = i32(0x478ff0 + k * 4) + c0, i32(0x479000 + k * 4) + r0
            if on_field(c, r):
                cost = BattleCellMoveCost(c, r) + own
                if cost < bm:
                    if c == mc and r == mr: bm = cost
                    elif cost < u16(M(c, r)): w16(M(c, r), cost); BattlePathQueueAddCell(c, r)
@F(0x42e049)
def AircraftFlightStepTowardCell(u, tc, tr):
    if (tc & 0xffffffff) > 0x15: tc = 9
    if (tr & 0xffffffff) > 0x12: tr = 9
    dc, dr = tc - i8(u + 0x19), tr - i8(u + 0x1a); wh = T8(bt(u), 11) == 9
    if wh: dr = 0
    d = (2 if dc > 0 else 8 if dc < 0 else 0) | (1 if dr < 0 else 4 if dr > 0 else 0)
    if abs(dc) + abs(dr) - 1 > 0: w8(u + 0x1d, u8(0x47901d + u8(u + 0x1d) * 13 + d))
    if u32(0x4d186c) == 3:
        o = u32(BR() + 0x58)
        while o and o != u:
            if u8(o + 0x17) and bt(o) == bt(u) and u8(o + 0x1b) == u8(u + 0x19) and u8(o + 0x1c) == u8(u + 0x1a) and u8(o + 0x1d) == u8(u + 0x1d): w8(u + 0x1d, u8(0x479010 + u8(u + 0x1d))); break
            o = u32(o + 0x30)
    h = u8(u + 0x1d)
    if h & 2: w8(u + 0x19, u8(u + 0x19) + 1)
    elif h & 8: w8(u + 0x19, u8(u + 0x19) - 1)
    if h & 1: w8(u + 0x1a, u8(u + 0x1a) - 1)
    elif h & 4: w8(u + 0x1a, u8(u + 0x1a) + 1)
    if wh: w8(u + 0x1a, max(0, min(18, i8(u + 0x1a))))
@F(0x42e1b5)
def BattleWarheadFlightStep(w, a, b):
    w8(w + 0x19, u8(w + 0x19) - 1); o = u32(BR() + 0x58)
    while o:
        if o == w: return
        if u8(o + 0x17) and T8(bt(o), 11) == 9 and u8(o + 0x19) == u8(w + 0x19) and u8(o + 0x1a) == u8(w + 0x1a):
            if q(w - 0x4bfdd4, 0x38) & 1:
                if i8(w + 0x1a) > 0: w8(w + 0x1a, u8(w + 0x1a) - 1)
            elif i8(w + 0x1a) < 18: w8(w + 0x1a, u8(w + 0x1a) + 1)
            return
        o = u32(o + 0x30)
@F(0x42e239)
def BattleGroundOrShipStepToLowestPathCost(u):
    bc = 0x8000; c0, r0 = i8(u + 0x19), i8(u + 0x1a)
    if u32(0x4d186c) == 2: cand = [(i8(0x4790c6 + u8(u + 0x1d) * 6 + k * 2) + c0, i8(0x4790c7 + u8(u + 0x1d) * 6 + k * 2) + r0) for k in range(3)]
    else: cand = [(c, r) for r in range(r0 - 1, r0 + 2) for c in range(c0 - 1, c0 + 2) if (c, r) != (c0, r0)]
    for c, r in cand:
        if on_field(c, r):
            k = u16(0x4d1498 + r * 54 + c * 2)
            if k < bc: bc, b = k, (c, r)
    if bc >= 0x8000:
        if u32(0x4d186c) == 2: AircraftFlightStepTowardCell(u, 9, 9)
        return
    c, r = b; w8(u + 0x1d, (1 if r0 > r else 4 if r0 < r else 0) | (8 if c0 > c else 2 if c0 < c else 0)); w8(u + 0x19, c); w8(u + 0x1a, r)
@F(0x42e3da)
def BattleUnitLeaveFieldAndMoveToRetreatTerritory(u):
    w8(u + 0x17, 0); w8(u + 0x19, 0x7f); w8(u + 0x1a, 0x7f); k = 0x4bfdcc if u8(u + 0x18) == ATTP() else 0x4bfdd0; w32(k, u32(k) - 1)
    a = FC(i8(u + 0x1b), i8(u + 0x1c)); w8(a, u8(a) & 0xfe)
    if T8(bt(u), 17) == 2: a = FC(127, 127); w8(a, u8(a) & 0xfe)
    if u32(0x478f44): SPRITE_END(u32(u + 0x24)); return
    m = u32(u)
    if u16(u + 0x14) == 0xffff or m == 0: return
    w8(m + 0xa, 0x7f); w32(m + 0x44, 0)
    if UnitMoveToTerritory(m, TE + i16(u + 0x14) * TES, 0) == 0: w8(u + 0x19, 0x7e)
@F(0x42e4ba)
def BattleUnitDestinationCell(u, pc, pr):
    t, e = u32(u + 0x28), u32(u + 0x2c)
    if t: w32(pc, i8(t + 0x19)); w32(pr, i8(t + 0x1a))
    elif e: BuildingFootprintNearestCell(e, i8(u + 0x19), i8(u + 0x1a), pc, pr)
    elif i32(0x4bfdc4) == -1: w32(pc, 9); w32(pr, 9)
    elif u32(0x4d186c) != 3: return 0
    else: w32(pc, 0 if u8(u + 0x18) == DEFP() else 27); w32(pr, 9)
    return 1
@F(0x42e55a)
def BattleUnitFaceTargetCell(u, c, r):
    h = (2 if c > i8(u + 0x19) else 8 if c < i8(u + 0x19) else 0) | (4 if r > i8(u + 0x1a) else 1 if r < i8(u + 0x1a) else 0)
    if h: w8(u + 0x1d, h)
@F(0x42e5ab)
def BattleUnitMoveStep(u):
    if u == 0: return
    fort = T8(bt(u), 11) == 10; mt = T8(bt(u), 17); w32(0x4d186c, mt)
    if i16(u + 0x1e) >= i16(u + 0x12) and i16(u + 0x14) != -1 and u8(u + 0x18) == u8(u + 8):
        tr = i8(u + 0x1a)
        if u8(u + 0x18) == DEFP(): tc = 0
        else:
            tc = 26
            while not on_field(tc, tr) and tc > 17: tc -= 1
        w32(0x4d1868, (i8(u + 0x19) - tc) ** 2 + (i8(u + 0x1a) - tr) ** 2)
        if u32(0x4d1868) <= 2: BattleUnitLeaveFieldAndMoveToRetreatTerritory(u); return
    else:
        BattleUnitTargetChooseOnMoveOrFire(u, 0)
        if u8(u + 0x17) == 0 or i8(u + 0x19) == 127: return
        if BattleUnitDestinationCell(u, SCR + 0x620, SCR + 0x624) == 0: return   # replay: 0x4521dc(u,0)
        tc, tr = i32(SCR + 0x620), i32(SCR + 0x624)
        if mt not in (3, 2) and (u32(0x4d1868) <= 2 or RangeSquaredOfBattleUnit(u) > u32(0x4d1868)) and not Juggernaut(u):
            if u32(0x478f44): BattleUnitFaceTargetCell(u, tc, tr)   # + 0x4521dc(u,0)
            return
    if fort or (u8(u + 9) == 19 and u32(u + 0x28) and RangeSquaredOfBattleUnit(u32(u + 0x28)) < u32(0x4d1868)):
        BattleUnitFaceTargetCell(u, tc, tr); w8(u + 0x20, MoveDelayOfBattleUnit(u)); return
    oc, orow = u8(u + 0x19), u8(u + 0x1a)
    if mt == 3: (BattleWarheadFlightStep if T8(bt(u), 11) == 9 else AircraftFlightStepTowardCell)(u, tc, tr)
    else:
        w32(0x478f48, 1 if u8(u + 0x18) == ATTP() else 0)
        BattlePathCostMapFloodFromTarget(tc, tr, i8(u + 0x19), i8(u + 0x1a)); BattleGroundOrShipStepToLowestPathCost(u)
    if oc == i8(u + 0x19) and orow == i8(u + 0x1a):
        w8(u + 0x20, 0); w8(u + 0x22, u8(u + 0x22) + 1)
        if u8(u + 0x22) > 100: BattleUnitLeaveFieldAndMoveToRetreatTerritory(u); w8(u + 0x22, 0)
        return
    if mt != 3:
        a = FC(i8(u + 0x1b), i8(u + 0x1c)); w8(a, u8(a) & 0xfe)
    w8(u + 0x1b, oc); w8(u + 0x1c, orow)
    if mt != 3:
        for a in (FC(i8(u + 0x1b), i8(u + 0x1c)), FC(i8(u + 0x19), i8(u + 0x1a))): w8(a, u8(a) | 1)
    w8(u + 0x20, MoveDelayOfBattleUnit(u))
    if mt == 1:
        v = u8(FC(oc, orow)); w8(u + 0x20, u8(u + 0x20) - 1 if v & 4 else u8(u + 0x20) + u8(0x478f28 + 4 * (v >> 4)))
    w8(u + 0x22, 0)   # replay: 0x4521dc(u, countdown+1) placed from the old cell

# ---- firing, ticks ----
@F(0x42e982)
def BattleShotHitRoll(s, c, r):
    ch = BaseHitChanceOfBattleUnit(s); R = RangeSquaredOfBattleUnit(s); d = u32(0x4d1868)
    if d == 0: ch += 25
    elif d <= 5 and R > 5: ch += 10
    elif d > R: return 0
    if u8(BR() + (0xd if u8(s + 0x18) == ATTP() else 0xc)): ch += 20
    if MindBlast(s): ch -= 20
    v = u8(FC(c, r))
    if v & 4: ch += 25
    elif v >> 4: ch -= 25
    t = u32(s + 0x28)
    if t and T8(bt(t), 17) == 3 and bt(s) != 2 and T8(bt(s), 11) != 3:
        ch -= 20
        if bt(s) in (1, 22, 23, 24): ch -= 15
    if ch <= 0: return 0
    if ch >= 100: return 1
    return 1 if bdraw() % 100 < ch else 0
@F(0x42eaec)
def BattleUnitFireStep(s):
    if s == 0 or u8(s + 0x21) > 0: return
    BattleUnitTargetChooseOnMoveOrFire(s, 1)
    if u8(s + 0x17) == 0: return
    if RangeSquaredOfBattleUnit(s) < u32(0x4d1868): w8(s + 0x21, 0); return
    fd = FireDelayOfBattleUnit(s); w8(s + 0x21, fd + bdraw() % 3)
    if u16(s + 0xa) == 0x56ce: w8(s + 0x21, 1)
    t = u32(s + 0x28)
    if t == 0:
        e = u32(s + 0x2c)
        if e == 0: w8(s + 0x21, 0); return
        c, r = nearest(e, s)
        if BattleShotHitRoll(s, c, r): BattleBuildingHitDamageAdd(e, AttackOfBattleUnit(s) & 0xffff)
        return
    if not BattleShotHitRoll(s, i8(t + 0x19), i8(t + 0x1a)): return
    if MindBlast(s): BattleUnitDamageAddAndDestroy(t, MindBlast(s), 1); return
    if MindControl(s):
        # if Juggernaut(s): 0x452995(s)
        d, a = u32(0x4bfdd0), u32(0x4bfdcc)
        if u8(t + 0x18) == DEFP(): w8(t + 0x18, u8(BR() + 8)); w32(0x4bfdd0, d - 1); w32(0x4bfdcc, a + 1)
        else: w8(t + 0x18, u8(BR() + 6)); w32(0x4bfdd0, d + 1); w32(0x4bfdcc, a - 1)
        w8(t + 0x21, u8(t + 0x21) + max(0, FireDelayOfBattleUnit(s) - 2)); BattleUnitDamageAddAndDestroy(t, 2, 1); return
    BattleUnitDamageAddAndDestroy(t, 42 if u16(s + 0xa) == 0x56ce else AttackOfBattleUnit(s), 0)
@F(0x42ed4e)
def BattleWaitingListTakeNextActingUnit():
    ch = pv = 0; cp = u32(0x4d10c8); bs = he = lf = 0; ld = 0x4000; u = u32(0x4d10c8)
    while u:
        s = 0; x = i16(u + 0xa) & 0xffffffff; dm = i16(u + 0x1e) & 0xffffffff
        if he < x: s += 32; he = x
        if dm < ld: s += 16; ld = dm
        if u8(u + 0x18) == DEFP(): s += 8
        f = FireDelayOfBattleUnit(u)
        if f > lf: s += 4; lf = f
        if s > bs: bs, ch, cp = s, u, pv
        pv = u; u = u32(u + 0x34)
    if ch:
        if ch == u32(0x4d10c8): w32(0x4d10c8, u32(ch + 0x34))
        else: w32(cp + 0x34, u32(ch + 0x34))
    return ch
@F(0x42ee56)
def BattleRecordOpenAndPrepareField(t, d, a, sf):
    w32(0x4bfdc0, 0); w32(0x4bfdc4, -1); w32(0x4bfdd0, 0); w32(0x4bfdcc, 0)
    R = 0x4d03c4 + u32(0x4bfdb8) * 0x68; w32(0x4d10c4, R); w32(0x4bfdb8, u32(0x4bfdb8) + 1)
    w32(BR() + 2, t); w16(BR() + 6, d); w16(BR() + 8, a); w8(BR() + 0xb, sf)
    for o in (0x5c, 0x58, 0x64, 0x60): w32(BR() + o, 0)
    w8(BR() + 0xa, 0); w32(0x4d1864, i16(BR()))
    if sf: BattleFieldFillFromSettlementSquares(t + 0x140)
    else: fill(0x4d10cc, 0x60 if u8(t + 0x21) == 0 else 0, 0x1e6); fill(0x4d12b2, 0, 0x1e6)
@F(0x42f9eb)
def BattleEndCheckWithTickLimit():
    k = u32(0x4bfdc0)
    if k > 750: return 1
    if k == 750:
        if BattleIsSkipped() == 0:
            u = u32(BR() + 0x58)
            while u:
                if u8(u + 0x18) == ATTP(): BattleUnitLeaveFieldAndMoveToRetreatTerritory(u)
                u = u32(u + 0x30)
            w32(0x4bfdcc, 0)
        w32(0x4bfdc0, u32(0x4bfdc0) + 1); return 1
    if BattleIsSkipped() == 0: return 0
    if u32(0x4bfdc4) == 0xffffffff: w32(0x4bfdc4, u32(0x4bfdc0) + 20)
    return 1 if u32(0x4bfdc0) >= u32(0x4bfdc4) else 0
@F(0x42fa99)
def BattleTickMoveAndFirePhases():
    def build(o):
        w32(0x4d10c8, 0); last = 0; u = u32(BR() + 0x58)
        while u:
            if u8(u + 0x17) and u8(u + o) != 0xff:
                if u8(u + o) > 0: w8(u + o, u8(u + o) - 1)
                else:
                    if u32(0x4d10c8) == 0: w32(0x4d10c8, u)
                    else: w32(last + 0x34, u)
                    last = u; w32(u + 0x34, 0)
            u = u32(u + 0x30)
    build(0x20)
    while u32(0x4d10c8): BattleUnitMoveStep(BattleWaitingListTakeNextActingUnit())
    build(0x21)
    while u32(0x4d10c8) and BattleIsSkipped() == 0: BattleUnitFireStep(BattleWaitingListTakeNextActingUnit())
    w32(0x4bfdc0, u32(0x4bfdc0) + 1); return 1 if BattleEndCheckWithTickLimit() == 0 else 0
@F(0x42c88a)
def BattleTicksRunAndAfterEffectsApply():
    if BattleIsSkipped(): w32(0x4bfdb8, u32(0x4bfdb8) - 1); return
    while BattleEndCheckWithTickLimit() == 0: BattleTickMoveAndFirePhases()
    if u32(0x478f44): return
    B = BR(); t = u32(B + 2); D, A = i16(B + 6), i16(B + 8); num = i16(t + 0x1a); col = (D & 0xffffffff) < u32(0x47fb48)
    rn = lambda p: u32(0x4a1068 + race_of(p) * 4); E, EL = EventMessagePost, EventMessagePostWithLogValues
    if BattleIsMissileOnly():
        if col: EL(D, 38, rn(A), t, 0, 0, A, num)
        E(A, 39, t, 0, 0, 0)
    elif u32(0x4bfdcc) == 0: EL(D, 32, t, rn(A), 0, 0, A, num); EL(A, 34, rn(D), t, 0, 0, D, num)
    else: EL(D, 33, rn(A), t, 0, 0, A, num); EL(A, 31, rn(D), t, 0, 0, D, num)
    for p in range(i32(0x47fb48)):
        if (1 << p) & u8(B + 0xa) and p not in (D, A): E(p, 39, t, 0, 0, 0)
    td = ta = 0; u = u32(B + 0x58); pr = SCR + 0x8c0
    while u:
        ty = bt(u); m = u32(u)
        if ty == 22:
            if u32(0x4bfdd0) == 0:
                if u8(u + 0x17): w16(t + 0x30, u16(t + 0x30) + 100)
            elif u8(u + 0x17) == 0: w16(t + 0x30, max(0, i16(t + 0x30) - 100))
        elif 19 <= ty <= 21:
            if i16(u + 0x1e) > 0 and i16(u + 0x1e) < i16(u + 0x12):
                PriceOfBuildingType(PL + u8(u + 8) * PLS, i8(m + 4), i8(t + 0x21), pr)
                w16(m + 0x14, u16(m + 0x14) + q(s32(i16(u + 0x1e) * i32(pr)), DefenseOfBattleUnit(u)))
        else:
            if 16 <= ty <= 18: w8(u + 0x17, 0)
            left = i8(u + 0x19) == 127 and i8(u + 0x1a) == 127
            if (u8(u + 0x17) and u8(u + 9) != 1) or left:
                w16(m + 0x2c, min(T8(ty, 20) - 1, i16(u + 0x1e)))
                if (i16(u + 0x1e) != i16(u + 0x10) or not left) and col: UnitExperienceGain(m)
                if u8(u + 0x18) != u8(u + 8):
                    if u8(u + 0x18) == D: td += 1
                    else: ta += 1
                    w8(m + 8, u8(u + 0x18))
                    if u8(B + 0xb):
                        if u8(u + 0x18) == A: UnitListMoveUnit(m, t, t + 0x76, t + 0x7a)
                        else: UnitListMoveUnit(m, t, t + 0x7a, t + 0x76)
            else:
                rm = 1
                if ty in (1, 5) and text(m + 0xb) == text(0x4792e7) and i8(u32(m + 0x40) + 0x20) == u8(u + 0x18):
                    w8(m + 0xa, 0x7f); w32(m + 0x44, 0)
                    if UnitMoveToTerritory(m, u32(m + 0x40), 0): w8(m + 6, u8(m + 6) + 3); rm = 0
                if rm: UnitRemoveWithCargo(m)
        u = u32(u + 0x30)
    if u32(0x4bfdd0) == 0 and u8(B + 0xb) and i8(t + 0x20) == D: w16(t + 0x30, 0)
    w1, w2 = (0x479311, 0x47931c) if td == 1 else (0x479316, 0x479324)
    if td: E(D, 40, td, w1, 0, 0); E(A, 41, rn(D), td, w2, 0)
    if ta: E(A, 40, ta, w1, 0, 0); E(D, 41, rn(A), ta, w2, 0)
    e = u32(B + 0x60)
    while e:
        ty = i16(e + 4)
        if i16(e + 8) > 0 and (i16(e + 8) < i16(e + 0xe) or i8(0x4979ab + ty * 40) == 13):
            PriceOfBuildingType(PL + D * PLS, ty, i8(t + 0x21), pr); hp = i8(0x4979ca + ty * 40)
            if hp > 0: b = u32(e); w16(b + 0x14, u16(b + 0x14) + q(s32(min(i16(e + 8), i16(e + 0xe)) * i32(pr)), hp))
        e = u32(e + 0x10)
    if u32(0x4bfdb8) >= 32: w32(0x4bfdb8, 0)
def by_number(head):
    u = UnitListNextByUnitNumber(u32(head), -1)
    while u: yield u; u = UnitListNextByUnitNumber(u32(head), u16(u))
@F(0x42ef7e)
def BorderBattleOfCrossingArmiesFight(t, n):
    sea = u8(t + 0x21) == 0; ok = lambda u: T8(i8(u + 6), 11) != 9 and not (sea and T8(i8(u + 6), 17) == 1)
    d = next((i8(u + 8) for u in by_number(n + 0x7a) if u32(u + 0x40) == t and ok(u)), -1)
    a = next((i8(u + 8) for u in by_number(t + 0x7a) if u32(u + 0x40) == n and ok(u)), -1)
    if a == -1 or d == -1: return
    BattleRecordOpenAndPrepareField(t, d, a, 0)
    for h, f in ((n, t), (t, n)):
        for u in by_number(h + 0x7a):
            if u32(u + 0x40) == f and ok(u): BattleUnitAddFromMapUnit(u)
    BattleTicksRunAndAfterEffectsApply()
@F(0x42f142)
def InvaderColoniesPairBattleFight(t, first, second):
    BattleRecordOpenAndPrepareField(t, second, first, 0); sea = u8(t + 0x21) == 0
    for who in (second, first):
        for u in by_number(t + 0x7a):
            if i8(u + 8) == who and T8(i8(u + 6), 11) != 9 and not (sea and T8(i8(u + 6), 17) == 1): BattleUnitAddFromMapUnit(u)
    BattleTicksRunAndAfterEffectsApply(); return first if u32(0x4bfdcc) else second
@F(0x42f24a)
def InvadingColoniesKnockoutBattlesInRandomOrder(t):
    present = [0] * 7; u = u32(t + 0x7a); n = 0
    while u:
        if not present[i8(u + 8)] and not UnitIsOnCovertMission(u) and T8(i8(u + 6), 11) != 9: present[i8(u + 8)] = 1; n += 1
        u = u32(u + 0x54)
    if n < 2: return
    used = [0] * 7; lst = []; w32(0x4d1864, u32(0x4bfdbc)); cnt = i32(0x47fb48)
    for _ in range(cnt):
        p = bdraw() % cnt
        while used[p]: p = (p + 1) % cnt
        used[p] = 1
        if present[p]: lst.append(p)
    i = 0
    if not lst: return
    while i != len(lst):
        earlier, later = lst[i], lst[i + 1]; i += 2
        w = InvaderColoniesPairBattleFight(t, later, earlier)
        if len(lst) != i: lst.append(w)
@F(0x42f3cd)
def TerritoryMainBattleSetUpAndRun(t):
    air, wh, at = 1, -1, -1; u = u32(t + 0x7a)
    while u:
        if not UnitIsOnCovertMission(u):
            if CLS(u) == 9: wh = i8(u + 8)
            else:
                if MOVE(u) != 3: air = 0
                at = i8(u + 8)
        u = u32(u + 0x54)
    if at == -1:
        if wh == -1: return
        at = wh
    if i8(t + 0x20) == -1 and wh == -1:
        if air: return
        EventMessagePost(at, 42, t, 0, 0, 0); return
    sea = u8(t + 0x21) == 0
    if not sea: TerritorySquaresBuildingTypeAndRaceRefresh(t)
    BattleRecordOpenAndPrepareField(t, i8(t + 0x20), at, 0 if sea else 1)
    if not sea:
        for s in range(36):
            if sq(t, s): BattleBuildingOrFortificationAddFromBuilding(sq(t, s))
    for u in by_number(t + 0x76):
        if not sea or MOVE(u) != 1: BattleUnitAddFromMapUnit(u)
    for u in by_number(t + 0x7a):
        if (i8(u + 8) == at or CLS(u) == 9) and (not sea or MOVE(u) != 1): BattleUnitAddFromMapUnit(u)
    if not sea:
        e = u32(BR() + 0x60)
        while e: BattleMilitiaPlaceAroundBuilding(e); e = u32(e + 0x10)
    if u32(0x4bfdd0) == 0 and u32(0x4bfdcc) > 0 and wh == -1:
        EventMessagePost(ATTP(), 42, t, 0, 0, 0); w32(0x4bfdb8, u32(0x4bfdb8) - 1); return
    if not sea: BattleFortificationCoverLayerFill()
    BattleTicksRunAndAfterEffectsApply()
@F(0x42f5ee)
def TerritoryBorderBattlesThenMainBattle(t):
    armed = lambda u: not UnitIsOnCovertMission(u) and CLS(u) != 9
    def scan():
        for inv in by_number(t + 0x7a):
            n = u32(inv + 0x40)
            if n and n != t and armed(inv):
                for o in by_number(n + 0x7a):
                    if u8(inv + 8) != u8(o + 8) and armed(o) and u32(o + 0x40) == t: BorderBattleOfCrossingArmiesFight(t, n); return True
    tries = 0
    while scan():
        tries += 1
        if tries > 600: raise RecursionError('endless border battle scan')
    InvadingColoniesKnockoutBattlesInRandomOrder(t); TerritoryMainBattleSetUpAndRun(t)

# ---- missions ----
@F(0x450f50)
def SpyCaughtChanceBeforeRiskAndExperience(spy, t):
    ch = i16(0x4b884c + race_of(i8(spy + 8)) * 2) + i16(0x4b885a + race_of(i8(t + 0x20)) * 2); has = 0; d = u32(t + 0x76)
    while d:
        if i8(d + 7) != 9:
            has = 1
            if i8(d + 0x25) == 9: ch += 10
        d = u32(d + 0x54)
    return ch + 10 if has else ch
def race_name(p): return u32(0x4a1068 + race_of(p) * 4)
@F(0x4511dc)
def SpyCaughtRollAndRemove(t, u, risk):
    ch = s32(SpyCaughtChanceBeforeRiskAndExperience(u, t) * risk) >> (u16(u + 0x2a) & 31)
    if RandomBelowLimit(100, 0x4a72bc) >= (ch & 0xffffffff): return 0
    EventMessagePost(i8(u + 8), 6 if i8(u + 7) in (1, 7, 6) else 7, race_name(i8(t + 0x20)), u + 0xb, t, 0)
    EventMessagePost(i8(t + 0x20), 8, race_name(i8(u + 8)), t, 0, 0); UnitRemoveWithCargo(u); return 1
@F(0x4510df)
def UncloakEnemyCovertUnitsInTerritory(p, t):
    for h in (0x7a, 0x76):
        u = u32(t + h)
        while u:
            if p != i8(u + 8) and UnitIsOnCovertMission(u) and RandomBelowLimit(2, 0) == 0: w8(u + 0x25, 0)
            u = u32(u + 0x54)
@F(0x45115a)
def StolenResourcesDestinationTerritory(p, target):
    best, bc = -1, 1000; bit = (0x1000 << (p & 31)) & 0xffffffff
    ReachableTerritoriesSearch(target, 100, 3, p, bit)
    for n in range(1, tcount() + 1):
        t = TE + n * TES
        if bit & u32(t + 0x1c) and p == i8(t + 0x20) and bc > i16(t + 0x662 + p * 2): bc = i16(t + 0x662 + p * 2); best = i16(t + 0x1a)
    return best
@F(0x4512c9)
def SabotageTargetUnitOldest(t):
    b, lo = 0, 0x7fffffff; u = u32(t + 0x76)
    while u:
        if u8(u + 7) in (2, 3, 9) and u16(u) < lo: b, lo = u, u16(u)
        u = u32(u + 0x54)
    return b
@F(0x45130a)
def SabotageTargetBuildingOldest(t):
    r, lo = 0, 0x7fffffff
    for s in range(36):
        b = sq(t, s)
        if b and u8(b + 5) in (2, 3, 4, 10) and u16(b) < lo and u16(b + 0x14) == 0: r, lo = b, u16(b)
    return r
@F(0x43c4a4)
def ResourceBonusSquareAdd(t, r):
    s = st = RandomBelowLimit(36, 0); need = i32(0x47f2ec + r * 4)
    while True:
        if i16(t + 0x142 + s * 32) & 0xfff == need and u8(t + 0x144 + s * 32) == 0: w8(t + 0x144 + s * 32, r); return 1
        s = (s + 1) % 36
        if s == st: return 0
@F(0x43c515)
def ResourceBonusSquareRemove(t, r):
    s = st = RandomBelowLimit(36, 0)
    while True:
        if i8(t + 0x144 + s * 32) == r: w8(t + 0x144 + s * 32, 0); return 1
        s = (s + 1) % 36
        if s == st: return 0
def _event(ty, length, t):
    for k in range(50):
        e = 0x5749a0 + k * 0x1c
        if u32(e) == 0:
            w32(e, ty); w32(e + 8, length)
            if t is not None: w32(e + 4, t)
            return 1
    return 0
@F(0x447e60)
def EventRecordCreateInTerritory(ty, t, length): return _event(ty, length, t)
@F(0x447eb7)
def EventRecordCreateOfType(ty): return _event(ty, 0, None)
LABEL = noop(0x4512c2, 'MissionResultDebugLabelIgnore'); NAME = lambda p: u32(0x4a1068 + p * 4)
@F(0x451365)
def MissionPassResultsApply(pas):
    E, EL = EventMessagePost, EventMessagePostWithLogValues
    for k in range(560):
        u = UN + i32(0x4de8e8 + k * 4) * UNS
        if u8(u + 6) == 0: continue
        t = u32(u + 0x3c); m = i8(u + 0x25); race = race_of(i8(u + 8)); me = lambda: i8(u + 8); to = lambda: i8(t + 0x20); num = lambda: i16(t + 0x1a)
        foreign = lambda: not (u8(t + 0x20) == u8(u + 8) or to() == -1)
        if pas == 1:
            if m == 10:
                if u16(u + 0x2c): w16(u + 0x2c, 0); E(me(), 24, u + 0xb, 0, 0, 0)
                w8(u + 0x25, 0)
            elif m == 11: UncloakEnemyCovertUnitsInTerritory(me(), t)
            elif 13 <= m <= 19:
                rr = m - 13; rc = next((p for p in range(7) if u8(0x4ed50d + p * PLS) and race_of(p) == rr), -1)
                if rc == -1: continue
                if to() in (-1, rc) and not (MOVE(u) == 1 and u8(t + 0x21) == 0):
                    for s in range(3):
                        c = u32(u + 0x48 + s * 4)
                        if c and i8(u + 7) == 4: w8(c + 8, rc); E(me(), 25, c + 0xb, NAME(rr), 0, 0); E(rc, 27, NAME(rr), c + 0xb, 0, 0)
                    E(me(), 25, u + 0xb, NAME(rr), 0, 0); E(rc, 27, NAME(rr), u + 0xb, 0, 0); w8(u + 8, rc); w8(u + 0x25, 0)
                    if to() == rc: UnitListMoveUnit(u, t, t + 0x7a, t + 0x76)
                    if i8(u + 6) != 12: continue
                    for s in range(3):
                        c = u32(u + 0x48 + s * 4)
                        if c: w8(c + 8, rc); w8(c + 0x25, 0); E(i8(c + 8), 25, c + 0xb, NAME(rr), 0, 0); E(rc, 27, NAME(rr), c + 0xb, 0, 0)
                else: E(me(), 26, u + 0xb, NAME(rr), NAME(rr), 0)
            elif m == 6:
                if not foreign() or SpyCaughtRollAndRemove(t, u, 4): continue
                x = SabotageTargetUnitOldest(t)
                if x:
                    E(me(), 20, u + 0xb, x + 0xb, t, 0); EL(to(), 21, t, x + 0xb, 0, 0, me(), num())
                    if i8(x + 7) == 9: w8(x + 8, u8(u + 8)); UnitListMoveUnit(x, t, t + 0x76, t + 0x7a)
                    else: UnitRemoveWithCargo(x)
                else:
                    b = SabotageTargetBuildingOldest(t)
                    if b:
                        nm = u32(0x4979a4 + i8(b + 4) * 40); pr = SCR + 0x900
                        E(me(), 20, u + 0xb, nm, t, 0); EL(to(), 21, t, nm, 0, 0, me(), num()); PriceOfBuildingType(PL + to() * PLS, i8(b + 4), i8(t + 0x21), pr)
                        while True:
                            w16(b + 0x14, min(i32(pr), i16(b + 0x14) + 50))
                            if i16(b + 0x14) >= i32(pr) or RandomBelowLimit(100, 0x4a72c6) >= 25: break
                LABEL(u, 0x4a72cf)
            continue
        if m == 7:
            if RandomBelowLimit(100, 0x4a72d9) >= (i16(0x4b88ca + race * 2) & 0xffffffff): continue
            c = i32(0x4808a0 + RandomBelowLimit(5, 0x4a72d9) * 4)
            if ResourceBonusSquareAdd(t, c): E(me(), 15, u + 0xb, u32(0x4a10c4 + c * 4), t, 0)
        elif m == 1:
            if not foreign() or SpyCaughtRollAndRemove(t, u, 1): continue
            E(me(), 5, u + 0xb, t, 0, 0); UnitExperienceGain(u); LABEL(u, 0x4a72e0)
        elif m == 4:
            if not foreign() or SpyCaughtRollAndRemove(t, u, 2): continue
            if RandomBelowLimit(100, 0x4a72e6) < (i16(0x4b8868 + race * 2) & 0xffffffff):
                k2 = TechnologyToStealPick(me(), to())
                if k2: TechnologyLearn(me(), 0x498be4 + k2 * 40); E(me(), 9, u + 0xb, u32(0x498bf8 + k2 * 40), race_name(to()), t)
                else: E(me(), 10, u + 0xb, t, race_name(to()), 0)
                LABEL(u, 0x4a72f1)
            UnitExperienceGain(u)
        elif m == 2:
            if not foreign() or SpyCaughtRollAndRemove(t, u, 2): continue
            E(me(), 13, u + 0xb, race_name(to()), t, 0); EL(to(), 14, race_name(me()), t, 0, 0, me(), num())
            w8(t + 0x27, max(0, i8(t + 0x27) - 20)); UnitExperienceGain(u); LABEL(u, 0x4a72fc)
        elif m == 3:
            if not foreign() or SpyCaughtRollAndRemove(t, u, 4): continue
            E(me(), 17, u + 0xb, t, 0, 0); EL(to(), 16, race_name(me()), t, 0, 0, me(), num())
            EventRecordCreateInTerritory(3, t, 2); UnitExperienceGain(u); LABEL(u, 0x4a7307)
        elif m == 5:
            if u8(t + 0x20) == u8(u + 8) or SpyCaughtRollAndRemove(t, u, 4): continue
            best = picked = 0; d = StolenResourcesDestinationTerritory(me(), t)
            if d == -1: continue
            for r in range(1, 11):
                v = i32(t + 0x3a + r * 4)
                if v > best: best = q(s32(v * 3), 4); picked = r
            if not picked: continue
            a, z = t + 0x3a + picked * 4, TE + d * TES + 0x3a + picked * 4; w32(a, i32(a) - s16(best)); w32(z, i32(z) + s16(best))
            E(me(), 18, u + 0xb, best, u32(0x4a111c + picked * 4), t); EL(to(), 19, best, u32(0x4a111c + picked * 4), t, 0, me(), num())
            UnitExperienceGain(u); LABEL(u, 0x4a7310)
        elif m == 8:
            if TerritoryBuildingSitesCount(t) == 0: continue
            if u8(t + 0x20) != u8(u + 8) and to() != -1: continue
            if u8(t + 0x20) != u8(u + 8): TerritoryOwnerChange(t, me())
            if BuildingOfFamilyFind(t, 13, 0) == -1: TerritoryShrineAndArtifactCheck(t); E(me(), 22, t, 0, 0, 0); AutomaticBuildingPlace(t, 1)
            else: E(me(), 23, t, 0, 0, 0)
            UnitDisband(u)

# ---- random events ----
@F(0x447efd)
def EventRecordClear(e): fill(e, 0, 0x1c); return e
@F(0x447f13)
def EventHandlerNoEvent(e): EventRecordClear(e)
def _pick(): return TE + (RandomBelowLimit(tcount(), 0) + 1) * TES
@F(0x447f22)
def EventHandlerPlague(e):
    if u32(e + 8) == 0:
        t = _pick(); w32(e + 4, t)
        if i8(t + 0x20) != -1 and u8(t + 0x21) and i16(t + 0x30) > 50: w32(e + 8, RandomBelowLimit(2, 0) + 2)
        else: EventRecordClear(e); return
    t = u32(e + 4)
    if i16(t + 0x30) >= 50:
        w32(e + 8, u32(e + 8) - 1)
        if i32(e + 8) > 0:
            d = i16(t + 0x30) >> 2; w32(t + 0x1c, u32(t + 0x1c) | 0x20); w16(t + 0x30, u16(t + 0x30) - d); TerritoryWorkersAssignAutomatically(t)
            EventMessagePostWithLogValues(i8(t + 0x20), 71, t, d, u32(e + 8), 0, i16(t + 0x1a), 0); return
    w32(t + 0x1c, u32(t + 0x1c) & 0xffffffdf); EventMessagePost(i8(t + 0x20), 72, t, 0, 0, 0); EventRecordClear(e)
@F(0x448271)
def EventHandlerEarthquake(e):
    t = u32(e + 4) or _pick()
    if u16(t + 0x30):
        dmg = built = w = 0; pr = SCR + 0x940
        for s in range(36):
            b = sq(t, s)
            if b:
                PriceOfBuildingType(PL + i8(t + 0x20) * PLS, i8(b + 4), i8(t + 0x21), pr); built += i32(pr) - i16(b + 0x14)
                while i16(b + 0x14) < i32(pr):
                    if RandomBelowLimit(100, 0x4809a9) >= 25: break
                    n = min(i32(pr), i16(b + 0x14) + 50); dmg += n - i16(b + 0x14); w16(b + 0x14, n)
        if built: w = q(q(s32(dmg * 100), built), 20)
        if dmg: w += 1
        TerritoryWorkersAssignAutomatically(t); EventMessagePost(i8(t + 0x20), 75, t, u32(0x4a1314 + w * 4), 0, 0)
    EventRecordClear(e)
@F(0x448417)
def EventHandlerCropPlague(e):
    t = u32(e + 4) or _pick()
    if i8(t + 0x20) != -1 and u8(t + 0x21) and u32(t + 0x3e):
        b = i32(t + 0x3e) >> 1; EventMessagePost(i8(t + 0x20), 74, t, b, 0, 0); w32(t + 0x3e, i32(t + 0x3e) - s16(b)); w32(t + 0x1c, u32(t + 0x1c) | 0x40); TerritoryWorkersAssignAutomatically(t)
    EventRecordClear(e)
@F(0x4483ab)
def EventHandlerNoSatellite(e):
    if u32(e + 8) == 0:
        if u8(0x571da0) & 1: EventRecordClear(e)
        else: w32(e + 8, 2)
    w32(e + 8, u32(e + 8) - 1)
    if i32(e + 8) > 0:
        w32(0x571da0, u32(0x571da0) | 1); SeenLevelsOfAllTerritoriesRefresh()
        for p in range(7): EventMessagePost(p, 76, 0, 0, 0, 0)
    else: w32(0x571da0, u32(0x571da0) & 0xfffffffe); SeenLevelsOfAllTerritoriesRefresh(); EventRecordClear(e)
@F(0x44813d)
def EventHandlerNoBonus(e):
    t = u32(e + 4) or _pick()
    if u16(t + 0x30):
        k = RandomBelowLimit(5, 0)
        if ResourceBonusSquareRemove(t, u32(0x4808a0 + k * 4)): EventMessagePost(i8(t + 0x20), 79, u32(0x4a1300 + k * 4), t, 0, 0)
    EventRecordClear(e)
@F(0x44800e)
def EventHandlerHappyColonists(e):
    t = u32(e + 4) or _pick()
    if i8(t + 0x20) != -1 and u16(t + 0x30) and i8(t + 0x27) >= 90:
        a = max(50, q(i16(t + 0x30), 10)); p = PL + i8(t + 0x20) * PLS + 0xc; w32(p, i32(p) + a); w8(t + 0x27, 100)
        TerritoryWorkersAssignAutomatically(t); EventMessagePost(i8(t + 0x20), 84, t, a, 0, 0)
    EventRecordClear(e)
@F(0x4480bf)
def EventHandlerNewBonus(e):
    t = u32(e + 4) or _pick()
    if u16(t + 0x30):
        k = RandomBelowLimit(5, 0)
        if ResourceBonusSquareAdd(t, u32(0x4808a0 + k * 4)): EventMessagePost(i8(t + 0x20), 85, u32(0x4a1300 + k * 4), t, 0, 0)
    EventRecordClear(e)
@F(0x4481bb)
def EventHandlerNativeJoin(e):
    t = u32(e + 4) or _pick()
    if u16(t + 0x30) and HousingRoomOfTerritory(t) > i16(t + 0x30) and i8(t + 0x27) > 80:
        a = (RandomBelowLimit(10, 0x4809a0) + 1) * i8(t + 0x27); j = min(HousingRoomOfTerritory(t) - i16(t + 0x30), a); w16(t + 0x30, u16(t + 0x30) + j)
        TerritoryWorkersAssignAutomatically(t); EventMessagePost(i8(t + 0x20), 86, j, t, 0, 0)
    EventRecordClear(e)
HANDLER = {0x447f13: EventHandlerNoEvent, 0x447f22: EventHandlerPlague, 0x448271: EventHandlerEarthquake, 0x448417: EventHandlerCropPlague, 0x4483ab: EventHandlerNoSatellite,
           0x44813d: EventHandlerNoBonus, 0x44800e: EventHandlerHappyColonists, 0x4480bf: EventHandlerNewBonus, 0x4481bb: EventHandlerNativeJoin}
@F(0x448774)
def RandomEventTurnStep():
    SkirineenScandalRoll()
    if i32(0x4ed500) > 8 and u32(0x47fb50) and u32(0x499c20) == 0:
        if RandomBelowLimit(100, 0) < 100: EventRecordCreateOfType(RandomBelowLimit(8, 0) + 1)
        for k in range(25):
            e = 0x5749a0 + k * 0x1c
            if u32(e): HANDLER[u32(0x4808e4 + u32(e) * 4)](e)

# ---- message log, war reactions ----
@F(0x436e83)
def EventLogHighestPriorityEntryDiscard(pr):
    if i32(0x5720d8) == 0: return 0
    EventLogSortByPriority(); r = EventMessageIndexFindByNumber(i32(0x571db8))
    if i16(0x47a8a0 + r * 18) > pr: return 0
    p = u32(0x571dbc); ln = len(text(p)) + 1; wr(p, rd(p + ln, u32(0x47a85c) - (p + ln))); w32(0x47a85c, u32(0x47a85c) - ln); fill(u32(0x47a85c), 0, ln)
    for e in range(1, i32(0x5720d8) + 1):
        a = 0x571dbc + e * 16
        if p < u32(a): w32(a, u32(a) - ln)
    n = i32(0x5720d8); wr(0x571db8, rd(0x571dc8, (n - 1) << 4)); fill(0x571da8 + (n << 4), 0, 16); w32(0x5720d8, n - 1); return 1
@F(0x41cf43)
def ComputerTaskForceEnd(f):
    for s in range(16):
        if u32(f + 0x44 + s * 4): w16(u32(f + 0x44 + s * 4) + 0x36, 0)
    fill(f, 0, 0x84)
@F(0x4143c0)
def ComputerPlayerEnemyDrop(p, en):
    a = 0x4b5330 + p * 4; bit = 1 << (en & 31)
    if not u32(a) & bit: return 0
    w32(a, u32(a) & ~bit); DiplomacyMessageQueueAdd(p, bit, -1, 1, 0, 0, 0)
    for k in range(8):
        f = 0x4b6904 + p * 0x420 + k * 0x84
        if en == i16(f + 8): ComputerTaskForceEnd(f)
    return 1
@F(0x41444c)
def ComputerPlayerEnemyDropAll(p):
    r = en = 0
    while u32(0x4b5330 + p * 4) and en < 7: r |= ComputerPlayerEnemyDrop(p, en); en += 1
    return r
@F(0x41447d)
def ComputerPlayerWarDeclare(p, en):
    bit = 1 << (en & 31); a = 0x4b5330 + p * 4
    if bit & u32(a): return 0
    if u8(0x47fb5c) & 0x40 and i8(0x4ed50d + en * PLS) >= 3: return 0
    ComputerPlayerEnemyDropAll(p); w32(a, u32(a) | bit)
    if FirstGeneratorNext() & 1 == 0: DiplomacyMessageQueueAdd(p, bit, -1, 0, en, 0, 0)
    w32(0x4b526c + p * 28 + en * 4, -1); w32(0x4b526c + en * 28 + p * 4, -1); return 1
@F(0x4153dd)
def ComputerPlayerEventMessageReaction(p, m, a1, a2, a3, a4, s, ter):
    fl, em = 0x4b53c8 + 4 * p, 0x4b5330 + 4 * p; bit = 1 << (s & 31)
    def attacked():
        if u32(fl): return
        if u32(em) and FirstGeneratorNext() & 7: return
        if not u32(em) & bit:
            if ComputerPlayerWarDeclare(p, s):
                for c in range(7):
                    if c != s and i8(0x4ed50d + PLS * c) != 0 and i8(0x4ed50d + PLS * c) < 3 and not u32(em) & (1 << c): w32(fl, 1); DiplomacyMessageQueueAdd(p, 1 << c, -1, 2, s, 0, 0)
            w32(0x4b526c + 28 * p + 4 * s, -1); return
        w32(fl, 1); DiplomacyMessageQueueAdd(p, bit, -1, 5 if m == 32 else 6, ter, 0, 0)
    if m in (14, 16, 19, 21, 32, 33, 38): attacked()
    elif m in (31, 34):
        if FirstGeneratorNext() & 3 == 0 and u32(fl) == 0: w32(fl, 1); ComputerPlayerEnemyDrop(p, s)
    PsychoPsusieMessageReaction(p, m, a1, a2, a3, a4, s, ter)

# ---- battle report message, elimination, victory ----
@F(0x42f6c7)
def BattleRecordOfTerritoryWatchableByPlayer(n, p):
    for k in range(u32(0x4bfdb8)):
        r = 0x4d03c4 + k * 0x68
        if n == i16(u32(r + 2) + 0x1a) and (p in (i16(r + 6), i16(r + 8)) or (1 << (p & 31)) & u8(r + 0xa)): return r
    return 0
@F(0x44269b)
def StartOfTurnMessagesPost():
    B = 0x4e11a8; s = sprintf(u32(0x4a16c4), ()); n = 0; me = i8(u32(0x47fa78))
    for t in range(1, tcount() + 1):
        if BattleRecordOfTerritoryWatchableByPlayer(t, me): s += text(TE + t * TES) + text(0x47fe53); n += 1
    wr(B, s.encode('cp1252') + b'\0')
    if n: EventMessagePost(u32(0x4dd920), 30, B, 0, 0, 0)
    if u32(0x47fb78) == 0 and EventMessageLogHasMessageToShow() == 0: EventMessagePost(u32(0x4dd920), 0x45, 0, 0, 0, 0)
@F(0x428caa)
def BuildingDemolishWithRefund(p, t, s, unused):
    b = sq(t, s); a = SCR + 0x980
    if b:
        if u8(b + 2) & 2:
            if i8(b + 4) == 33: PriceOfCityCenterByNumber(b, a)
            else: PriceOfBuildingType(p, i8(b + 4), i8(t + 0x21), a)
        else:
            for k in range(11): w32(a + 4 + k * 4, i32(b + 0x30 + k * 4))
        w32(p + 0xc, i32(p + 0xc) + s16(i32(a + 4) >> 1))
        for r in range(1, 11): w32(t + 0x3a + r * 4, i32(t + 0x3a + r * 4) + s16(i32(a + 4 + r * 4) >> 1))
        BuildingOnSquareRemove(t, s); TerritoryWorkersAssignAutomatically(t); SettlementRoadsRebuild(TE + i16(b + 8) * TES)
MapRedraw = noop(0x4253ce, 'MapAreaLayOutAgainAndRedraw')
@F(0x45318c)
def ColonyEliminationRemoveEverything(p):
    if u8(0x4ed50d + p * PLS):
        for k in range(560):
            u = UN + k * UNS
            if u8(u + 6) and p == i8(u + 8): UnitRemoveWithCargo(u)
        for n in range(1, tcount() + 1):
            t = TE + n * TES
            if p == i8(t + 0x20):
                w16(t + 0x30, 0); w8(t + 0x20, 0xff)
                for s in range(36):
                    if sq(t, s): BuildingDemolishWithRefund(PL + p * PLS, t, s, 0)
        if u32(0x47fab0) != 0xffffffff: raise Unported('network elimination')
        w8(0x4ed50d + p * PLS, 0)
    MapRedraw()
@F(0x4532b2)
def ColonyElimination(c):
    me = u32(0x4dd920)
    if u32(0x4d1d14) and c == me: w32(0x47fb5c, u32(0x47fb5c) & 0xffffffbf); return
    if u8(0x4ed50d + c * PLS) == 0: return
    if c == me: EventMessagePost(me, 92, 0, 0, 0, 0)
    else: EventMessagePostWithLogValues(me, 90, race_name(c), 0, 0, 0, c, 0)
    ColonyEliminationRemoveEverything(c)
@F(0x453338)
def VictoryCityCenterCheck():
    if u32(0x4dd918) or i32(0x47fb48) <= 1: return
    VictoryTerritoryAndCityCenterCount(); best = winners = alive = last = 0; winner = -1; names = ''; me = u32(0x4dd920); nb = SCR + 0xa00
    for c in range(7):
        n = i32(0x57e854 + c * 4)
        if n >= i32(0x57e870) and n >= best:
            if u16(0x57e874 + c * 2): names += (', ' if winners else '') + text(race_name(c)); winners += 1; w16(0x57e882 + c * 2, 1); winner = c
            else: w16(0x57e874 + c * 2, 1)
            best = n
        else: w16(0x57e874 + c * 2, 0)
        if u8(0x4ed50d + c * PLS) and u32(0x4a7590 + c * 4):
            if c == me and u32(0x479338) != 0x42fdf4 and (i32(0x4ed500) < 0 or i32(0x4ed500) >= 40) and u32(0x47fab0) == 0xffffffff: EventMessagePost(c, 96, 0, 0, 0, 0); ColonyElimination(c)
            else: alive += 1; last = c
        else: ColonyElimination(c)
    if alive == 1: winners = 1; w16(0x57e882 + last * 2, 1); winner = last
    if not winners: return
    wr(nb, names.encode('cp1252') + b'\0'); tgt = lambda: u32(0x57e870)
    if winners == 1:
        w32(0x57e850, 1)
        if winner == me: EventMessagePost(me, 94, 0, 0, 0, 0)
        elif u8(0x4ed50d + me * PLS): EventMessagePost(me, 93, nb, tgt(), 0, 0)
        return
    for c in range(7):
        if u8(0x4ed50d + c * PLS) and (best > i32(0x57e854 + c * 4) or u16(0x57e882 + c * 2) == 0):
            if c == me: EventMessagePost(me, 93, nb, tgt(), 0, 0)
            else: EventMessagePostWithLogValues(me, 90, race_name(c), 0, 0, 0, c, 0)
            ColonyEliminationRemoveEverything(c)
    w32(0x57e870, best + 1)
    if u8(0x4ed50d + me * PLS): EventMessagePost(me, 95, nb, tgt(), 0, 0)
# ---- task forces that change when a unit boards a ship, travelling units, custom chat ----
@F(0x41c00e)
def ComputerTaskForceMemberRemove(u):
    if u16(u + 0x36) == 0: return
    f = s32(i8(u + 8) * 0x420) + i16(u + 0x36) * 0x84 + 0x4b6880; s = 0
    while u32(f + 0x44 + s * 4) != u and s < 16: s += 1
    if s >= 16: dbg(0x47700c); return
    w32(f + 0x44 + s * 4, 0); w16(f + 0x24 + s * 2, -u16((u32(f) << 6) + 0x476b30 + s * 4)); w16(u + 0x36, 0)
    if i8(u + 6) == 12:
        for k in range(3):
            c = u32(u + 0x48 + k * 4) or u32(u + 0x48)
            if c: ComputerTaskForceMemberRemove(c)
@F(0x41c110)
def ComputerTaskForceUnitAdd(f, u):
    def put(s):
        if u16(u + 0x36): ComputerTaskForceMemberRemove(u)
        w16(f + s * 2 + 0x24, u16(u)); w32(f + s * 4 + 0x44, u); w16(u + 0x36, q(f - (0x4b6904 + i16(f + 0xa) * 0x420), 0x84) + 1)
    for s in range(16):
        c = -i16(f + s * 2 + 0x24)
        if c > 0 and any(i32(0x476ef0 + (c << 4) + e * 4) == i8(u + 7) for e in range(4)): put(s); return
    for s in range(16):
        if i16(f + s * 2 + 0x24) in (0, -i8(u + 7)): put(s); return
@F(0x455c5c)
def SpyMissionAllowedForPlayerAndUnitType(p, ty):
    cl = T8(ty, 11)
    if ty in (23, 11) or (u16(0x4b88a0 + race_of(p) * 2) and cl == 1): return 1
    if not (1 << (p & 31)) & i16(0x4990e4): return 0
    return 1 if ty == 12 or cl == 1 else 0
@F(0x455cc5)
def SpyMissionAllowedForUnit(u): return SpyMissionAllowedForPlayerAndUnitType(i8(u + 8), i8(u + 6))
@F(0x41d65e)
def ComputerTaskForceBoardingUnitJoinOrDisband(t, u):
    if u16(t + 0x36):
        f = 0x4b6880 + i8(t + 8) * 0x420 + i16(t + 0x36) * 0x84
        if (u32(f) in (3, 5, 8, 14) and i8(u + 7) in (1, 2, 6)) or (u32(f) == 9 and SpyMissionAllowedForUnit(u)):
            ComputerTaskForceMemberRemove(u); ComputerTaskForceUnitAdd(f, u); return
    ComputerTaskForceMemberRemove(u); UnitDisband(u)      # 0x44575c: command 20 (network only), then the disband
@F(0x41e1c4)
def UnitCanMoveToTerritory(u, d):
    ty, ow = i8(u + 6), i8(u + 8); m = T8(ty, 17); sv = u32(0x477928); w32(0x477928, u)
    RouteSearchToTarget(u32(u + 0x38), d, T8(ty, 16), 5 if m == 1 else m, ow, (0x1000 << (ow & 31)) & 0xffffffff); w32(0x477928, sv)
    return 1 if i16(d + 0x662 + ow * 2) <= T8(ty, 16) else 0
@F(0x422c72)
def RouteStepTowardDestination(d, start, p, rng, flag, ty, out):
    bit = (0x1000 << (p & 31)) & 0xffffffff; FlagBitsOfAllTerritoriesClear(bit); cur = d; n = 0; best = 0; borders = 0; cost_of = lambda t: i16(t + 0x662 + p * 2)
    direct = flag == 0 and cost_of(d) <= rng
    while True:
        w32(cur + 0x1c, u32(cur + 0x1c) | bit); cc = bc = cost_of(cur); bs = 0; best = 0
        for k in range(112):
            if u16(cur + 0x5c0 + (k >> 4) * 2) >> (k & 15) & 1 and k <= tcount():
                x = TE + k * TES
                if x == start and direct: borders = 1
                if x in (start, d) or u32(x + 0x1c) & bit or u8(x + 0x1d) & 1 or cost_of(x) > cc: continue
                c = cost_of(x); s = (1 if c == bc else 0) | (2 if c < bc else 0) | (4 if TerritoryHasRoomForUnitType(x, ty) else 0)
                if i8(x + 0x20) == -1 and (i8(0x4ed50d + p * PLS) < 3 or u32(x + 0x648) == 0): s |= 8
                if i8(x + 0x20) == p: s |= 0x10
                if ty != 3 and s < 8: s = 0
                if s > bs:
                    bc, bs, best = c, s, x
                    if out: w32(out + n * 4, x); n += 1
        if direct: break
        cur = best
        if best in (start, 0) or (bc <= rng and TerritoryHasRoomForUnitType(best, ty)): break
    if direct:
        if out: w32(out, d); w32(out + 4, start if borders else best); w32(out + 8, 0)
        return i16(d + 0x1a)
    if out: w32(out + (n * 4 if best else 0), 0)
    return i16(cur + 0x1a) if best else -1
@F(0x412293)
def UnitMoveTowardDestination(u, d, mode):
    ty, ow = i8(u + 6), i8(u + 8); m = T8(ty, 17); w32(0x477928, u); L_ = SCR + 0xb00
    if m == 1 and u8(d + 0x21) == 0 and UnitCanMoveToTerritory(u, d): m = 5
    ReachableTerritoriesSearch(u32(u + 0x38), 100, m, ow, (0x1000 << (ow & 31)) & 0xffffffff)
    n = RouteStepTowardDestination(d, u32(u + 0x38), ow, T8(ty, 16), mode, ty, L_); r = 0
    if n != -1:
        st = TE + n * TES
        if i8(u + 7) == 9 and d != st: return 0
        if i8(u + 7) == 3 and i8(st + 0x6d + ow) > ty:
            if i8(0x4ed50d + ow * PLS) >= 3 or n == i16(u32(u + 0x3c) + 0x1a): return 0
            if ow == i32(0x4dd920): raise Unported('plane-crash question')
        e = []
        while u32(L_ + len(e) * 4): e.append(u32(L_ + len(e) * 4))
        r = UnitMoveToTerritory(u, st, next((x for x in e if u8(x + 0x20) == u8(u + 8)), 0) or u32(u + 0x38))      # 0x4456e2
    w32(0x477928, 0); return r
rest.UnitMoveTowardDestination = UnitMoveTowardDestination
ChatAllocate = unported(0x41f1a0, 'MemoryAllocationTableAllocate'); ChatSend = noop(0x445617, 'SendCustomChatText')
@F(0x42b204)
def DiplomacyMessageQueueAdd(sender, mask, kind, v1, v2, v3, v4):
    w = u32(0x478eac); nx = w + 0x1c
    if nx >= 0x4bfdb4: nx = 0x4bf91c
    if nx == u32(0x478ea8): return
    for k, v in enumerate((sender, mask, kind, v1, v2, v3, v4)): w32(w + 4 * k, v)
    send = sender == i32(0x4dd920) or (u32(0x4dd920) == u32(0x47fab8) and i8(0x4ed50d + PLS * sender) >= 3)
    if send and kind == -1: rest.SendDiplomaticNotice(sender, mask, v1, v2, v3)
    elif kind == -2:
        tx = rd(v1, len(text(v1)) + 1); c = ChatAllocate(0x478ef3, len(tx))
        if c:
            wr(c, tx)
            if send: ChatSend(sender, mask, c)
        w32(w + 0xc, c)
    elif send: rest.SendDiplomacyClipMessage(sender, mask, kind, v1)
    w32(0x478eac, nx)
rest.DiplomacyMessageQueueAdd = DiplomacyMessageQueueAdd
# ---- bind into the earlier modules ----
for _n in ('MissionPassResultsApply', 'TerritoryBorderBattlesThenMainBattle', 'RandomEventTurnStep', 'StartOfTurnMessagesPost', 'VictoryCityCenterCheck', 'ColonyElimination',
           'EventLogHighestPriorityEntryDiscard', 'ComputerPlayerEventMessageReaction', 'TerritoryHasRoomForUnitType', 'UnitCreateInTerritory', 'UnitQueueBuildUnits',
           'TerritoryMainBattleSetUpAndRun', 'InvadingColoniesKnockoutBattlesInRandomOrder'): setattr(rest, _n, globals()[_n])
