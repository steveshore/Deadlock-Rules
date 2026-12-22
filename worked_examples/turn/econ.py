"""Economy step and its callees (systems 2, 4, 5, 6, 7), ported from pseudocode/. Addresses beside each routine."""
from core import *
import core
PL, PLS, BL, BLS, UN, UNS, TE, TES = 0x4ed50c, 0x25e, 0x521e3e, 0x114, 0x56545e, 0x5c, 0x4f241e, 0x6ce
def tcount(): return i16(0x47fb68)
def race_of(p): return i8(0x4ed50e + p * PLS)
def sq(t, s): return u32(t + 0x154 + s * 32)
def version_limit(key):   # u32[0x479338]: 0x42fdf4 full version (10 for key 3), 0x42fd99 limited (3)
    return 3 if u32(0x479338) == 0x42fd99 else 10

# ---- order lists ----
@F(0x442bbd)
def UnitSerialNumberCompare(a, b): return u16(UN + i32(a) * UNS) - u16(UN + i32(b) * UNS)
@F(0x442c11)
def BuildingNumberCompare(a, b): return u16(BL + i32(a) * BLS) - u16(BL + i32(b) * BLS)
COMPARE[0x442bbd] = UnitSerialNumberCompare; COMPARE[0x442c11] = BuildingNumberCompare
@F(0x442be2)
def UnitOrderListBuild():
    for s in range(560): w32(0x4de8e8 + s * 4, s)
    QuickSort(0x4de8e8, 560, 4, 0x442bbd)
@F(0x442c3c)
def BuildingOrderListBuild():
    for s in range(1000): w32(0x4dd948 + s * 4, s)
    QuickSort(0x4dd948, 1000, 4, 0x442c11)
@F(0x442c6b)
def UnitAndBuildingOrderListsBuild(): BuildingOrderListBuild(); UnitOrderListBuild()

# ---- finders, taxes ----
@F(0x43f2bc)
def WholeSquareRoot(n):
    neg = n < 0
    if neg: n = s32(-n)
    r = 0
    while n > r:
        if n < s32(r * r): r -= 1; break
        r += 1
    return -r if neg else r
@F(0x428d9a)
def FinishedBuildingOfFamilyFind(t, fam, s):
    while s < 36:
        b = sq(t, s)
        if b and i8(b + 5) == fam and u16(b + 0x14) == 0: return s
        s += 1
    return -1
@F(0x428d62)
def BuildingOfFamilyFind(t, fam, s):
    while s < 36:
        b = sq(t, s)
        if b and i8(b + 5) == fam: return s
        s += 1
    return -1
@F(0x43f579)
def TaxLevelOfTerritory(player, t):
    lv = i8(0x4ed517 + i8(t + 0x20) * PLS) + i8(t + 0x26)
    if 0 > lv: lv = 0
    if 5 < lv: lv = 5
    return lv
@F(0x43f5dc)
def TaxOfTerritory(player, t):
    tax = 0
    if player and t and u8(t + 0x20) == u8(player):
        lv = TaxLevelOfTerritory(player, t)
        root = WholeSquareRoot(i16(t + 0x30))
        tax = q(s32(root * i32(0x47f974 + lv * 4)), 100)
        tax = q(s32(i16(0x4b8718 + i8(player + 2) * 2) * tax), 100)
        if FinishedBuildingOfFamilyFind(t, 9, 0) != -1: tax = s32(tax + tax)
    if u32(0x47fb54): tax = s32(tax * 2)
    return tax
@F(0x440405)
def AllTerritoriesTaxesCollect():
    for n in range(1, tcount() + 1):
        t = TE + n * TES
        if i8(t + 0x20) != -1:
            p = PL + i8(t + 0x20) * PLS
            w32(p + 0xc, i32(p + 0xc) + s16(TaxOfTerritory(p, t)))

# ---- workers ----
@F(0x4280c8)
def WorkerLimitOfBuilding(b):
    if b == 0 or u8(b + 4) == 0: return 0
    if (not u8(b + 2) & 4 and i8(b + 5) != 13) or not u8(b + 2) & 2: return 0
    if u16(b + 0x14): return 4
    lim = i8(0x4979ac + i8(b + 4) * 40)
    if i8(b + 5) == 13:
        t = TE + i16(b + 8) * TES
        if i8(t + 0x20) != -1: lim = q(s32(i16(0x4b86fc + race_of(i8(t + 0x20)) * 2) * lim), 100)
    return lim
@F(0x440114)
def HappyAndUnhappyColonistIcons(t, ho, uo):
    r = q(i8(t + 0x27) + 9, 10) * 10
    rest = 100 - r
    if rest < 0: rest += 3
    hp = (rest >> 2) + r
    w32(ho, q(s32(i16(t + 0x30) * hp), 10000))
    if u16(t + 0x30): w32(ho, max(1, i32(ho)))
    w32(uo, max(0, q(i16(t + 0x30), 100) - i32(ho)))
@F(0x4281d3)
def TerritoryWorkersAssignAutomatically(t):
    if u16(t + 0x30) == 0: w8(t + 0x27, 100)
    HappyAndUnhappyColonistIcons(t, SCR, SCR + 4); happy = i32(SCR)
    for housing in (False, True):                       # passes 1 and 2
        for s in range(36):
            b = sq(t, s)
            if b and (i8(b + 5) == 13) == housing:
                w8(b + 0x18, min(happy, i8(b + 0x18)))
                kept = i8(b + 0x18)
                w8(b + 0x18, min(kept, WorkerLimitOfBuilding(b)))
                happy -= i8(b + 0x18)
    for allkinds in (False, True):                      # passes 3 and 4
        s = 0
        while happy != 0 and s < 36:
            b = sq(t, s)
            if b and (allkinds or i8(b + 5) != 13):
                add = min(WorkerLimitOfBuilding(b) - i8(b + 0x18), happy)
                w8(b + 0x18, u8(b + 0x18) + add); happy -= add
            s += 1
@F(0x42868d)
def IdleWorkersInTerritory(t):
    n = 0
    for s in range(36):
        b = sq(t, s)
        if b and i8(b + 5) == 13 and u16(b + 0x14) == 0: n += i8(b + 0x18)
    return n
@F(0x4286cd)
def MoveIdleWorkerToBuilding(t, g):
    if g == 0: return 0
    if i8(g + 5) == 13 and (i8(g + 4) == 1 or u16(g + 0x14) == 0): return 0
    if WorkerLimitOfBuilding(g) > i8(g + 0x18):
        for s in range(36):
            b = sq(t, s)
            if b and b != g and i8(b + 5) == 13 and u8(b + 0x18):
                w8(g + 0x18, u8(g + 0x18) + 1); w8(b + 0x18, u8(b + 0x18) - 1); return 1
    return 0
@F(0x42879b)
def IdleColonistsPutToWork(t, count, chosen, fill_passes, marked_pass):
    TerritoryWorkersAssignAutomatically(t)
    idle = IdleWorkersInTerritory(t)
    if count == -1 or idle < count: count = idle
    if chosen:
        if u16(chosen + 0x14):
            count = min(count, i16(chosen + 0x14)); count = min(count, WorkerLimitOfBuilding(chosen))
        elif i8(chosen + 5) >= 13: count = 0
        for _ in range(count): MoveIdleWorkerToBuilding(t, chosen)
        return
    s = 0
    while s < 36 and count != 0:
        b = sq(t, s)
        if b and i8(b + 0x18) < i16(b + 0x14):
            need = min(i16(b + 0x14) - i8(b + 0x18), count)
            need = min(need, WorkerLimitOfBuilding(b))
            for _ in range(need): MoveIdleWorkerToBuilding(t, b)
            count -= need
        s += 1
    def rounds(test, count):
        while True:
            before = count; s = 0
            while s < 36 and count != 0:
                b = sq(t, s)
                if b and u8(b + 5) and test(b): MoveIdleWorkerToBuilding(t, b); count -= 1
                s += 1
            if not (count != before and count > 0): return count
    if fill_passes and marked_pass and count > 0:
        count = rounds(lambda b: i8(b + 5) != 13 and WorkerLimitOfBuilding(b) > i8(b + 0x18) and u16(b + 0x12) != 0, count)
    if fill_passes and count > 0:
        count = rounds(lambda b: i8(b + 5) < 13 and WorkerLimitOfBuilding(b) > i8(b + 0x18), count)

# ---- bars ----
@F(0x4285cf)
def BuildingCanUpgrade(b):
    ty = i8(b + 4); nx = ty + 1; ow = i8(0x4f243e + i16(b + 8) * TES)
    if ow == -1 or ty >= 34 or i8(b + 5) == 14: return 0
    if u8(0x4979ab + ty * 40) != u8(0x4979ab + nx * 40): return 0
    tech = i8(0x4979c9 + nx * 40)
    if tech and not (1 << (ow & 31)) & i16(0x498be4 + tech * 40): return 0
    return 1
@F(0x42864f)
def UpgradeLaborOfBuilding(b):
    if BuildingCanUpgrade(b): return (i16(0x4979d6 + i8(b + 4) * 40) - i16(0x4979ae + i8(b + 4) * 40)) * 3
    return -1
@F(0x428559)
def BuildingBarSharesReset(b):
    if b == 0: return
    if u16(b + 0x14):
        for k in range(1, 5): w8(b + 0x19 + k, 0)
        w8(b + 0x19, 100); return
    use = total = last = 0
    for k in range(4):
        if u8(b + 0x1e + k): use += 1; last = k
    if use:
        sh = q(100, use)
        for k in range(4):
            if u8(b + 0x1e + k): w8(b + 0x19 + k, sh); total += sh
    w8(b + 0x19 + last, u8(b + 0x19 + last) + 100 - total)
BAR_TECH = {4: 0x498e3c, 6: 0x498c5c, 9: 0x498c84, 10: 0x498f2c, 16: 0x498dec}
@F(0x429ad6)
def BuildingBarKindsSet(p, b):
    bit = 1 << (u8(p) & 31)
    if u16(b + 0x14):
        w8(b + 0x1e, 2); w8(b + 0x19, 100)
        for k in range(1, 5): w8(b + 0x1e + k, 0); w8(b + 0x19 + k, 0)
        return
    first = -1
    if BuildingCanUpgrade(b): w8(b + 0x1e, 0x11); first = 0
    else: w8(b + 0x1e, 0); w8(b + 0x19, 0)
    tot = i8(b + 0x19)
    for k in range(1, 5):
        kind = i8(0x4979bc + i8(b + 4) * 40 + k)
        if kind in BAR_TECH and not i16(BAR_TECH[kind]) & bit: kind = 0
        w8(b + 0x1e + k, kind)
        if kind:
            tot += i8(b + 0x19 + k)
            if first == -1: first = k
        else: w8(b + 0x19 + k, 0)
    k = 0 if first == -1 else first
    w8(b + 0x19 + k, u8(b + 0x19 + k) + 100 - tot)
@F(0x43ff3c)
def AllBuildingsBarKindsRebuild():
    for n in range(tcount() + 1):
        t = TE + n * TES
        if i8(t + 0x20) != -1:
            for s in range(36):
                if sq(t, s): BuildingBarKindsSet(PL + i8(t + 0x20) * PLS, sq(t, s))
@F(0x440456)
def AllTerritoriesBarsRefresh():
    for n in range(1, tcount() + 1):
        t = TE + n * TES
        TerritoryWorkersAssignAutomatically(t)
        for r in range(1, 11):
            if i32(t + 0x3a + r * 4) > 10000: w32(t + 0x3a + r * 4, 10000)
    AllBuildingsBarKindsRebuild()
@F(0x43f788)
def HousingRoomOfTerritory(t):
    fin = unf = 0
    for s in range(36):
        b = sq(t, s)
        if b:
            if u8(b + 2) & 2 and u16(b + 0x14) == 0: fin += {1: 500, 2: 1000, 3: 1500}.get(u8(b + 4), 0)
            elif i8(b + 5) == 13: unf += 400
    if i8(t + 0x20) != -1: fin = q(s32(i16(0x4b86fc + race_of(i8(t + 0x20)) * 2) * fin), 100)
    return min(5000, unf + fin)
YIELD = {3: (0xc, 4), 4: (0xe, 6), 12: (8, 1), 13: (0xa, 3), 15: (6, 2)}
@F(0x429c1e)
def YieldOfBuildingSquares(t, anchor, bar, output, size):
    tot, cnt = 0, 2
    y = i8(anchor + 1)
    while y > i8(anchor + 1) - size:
        x = i8(anchor)
        while x < i8(anchor) + size:
            s = t + 0x140 + (y * 6 + x) * 32
            if bar in YIELD:
                o, bonus = YIELD[bar]; tot += i16(s + o)
                if i8(s + 4) == bonus: cnt += 1
            else: tot = 100; cnt += 1
            x += 1
        y -= 1
    if u32(0x47fb54): output = s32(output * 2)
    return q(s32(s32(output * cnt) * tot), s32(size * size * 20000))
@F(0x429d62)
def BarOutputsOfBuilding(p, t, square, out, potential):
    a = t + 0x140 + square * 32; b = u32(a + 0x14)
    if b == 0: return
    if not u8(b + 2) & 4 and potential == 0:
        for k in range(5): w32(out + 4 * k, 0)
        return
    race, ty = i8(p + 2), i8(b + 4)
    for bar in range(5):
        output = 0
        code = i8(0x4979bc + ty * 40 + bar) if potential else i8(b + 0x1e + bar)
        if code:
            if potential:
                workers = min(i8(0x4979ac + ty * 40), HousingRoomOfTerritory(t)); share = 100
            else:
                workers = i8(b + 0x18); share = i8(b + 0x19 + bar)
                if u8(0x4979b0 + ty * 40) and u16(b + 0x14) == 0: share = q(s32(i8(t + 0x35) * share), 100)
            row = min(10, WorkerLimitOfBuilding(b)); col = min(10, workers)
            output = s32(i32(0x4977ac + row * 44 + col * 4) * share)
            output = s32(output * i16(0x4b8600 + code * 14 + race * 2))
            output = s32(output * i16(0x4979b2 + ty * 40 + bar * 2))
            output = q(output, 1000000)
        if code in YIELD:
            w32(out + 4 * bar, YieldOfBuildingSquares(t, a, code, output, i8(0x4979ad + ty * 40)))
        else: w32(out + 4 * bar, (2 if u32(0x47fb54) else 1) * output)
@F(0x43fb03)
def FoodNeedOfTerritory(t): return q(i16(t + 0x30), 100)
@F(0x43fa9a)
def EnergyNeedOfTerritory(t):
    n = 0
    for s in range(36):
        b = sq(t, s)
        if b and u16(b + 0x14) == 0 and u8(b + 2) & 4: n += i8(0x4979b0 + i8(b + 4) * 40)
    return n
@F(0x43fb19)
def FoodAndEnergyNeedsRecord():
    for n in range(tcount() + 1):
        t = TE + n * TES
        w32(t + 0x674, s16(FoodNeedOfTerritory(t))); w32(t + 0x678, s16(EnergyNeedOfTerritory(t)))

# ---- shipping ----
@F(0x443516)
def ShipmentLogClear(): fill(0x5720ec, 0, 0x7d0); w32(0x47ff74, 0)
@F(0x4435c5)
def WantedLevelsOfAllTerritoriesClear():
    for n in range(1, tcount() + 1): fill(0x4f2a8e + n * TES, 0, 0x2c)
@F(0x443f61)
def ShipmentSupplierChoicesClear():
    for n in range(1, tcount() + 1): w32(TE + n * TES + 0x6c8, 0); w16(TE + n * TES + 0x6cc, 0)
@F(0x4350f5)
def FlagBitsOfAllTerritoriesClear(mask):
    for n in range(112): w32(TE + n * TES + 0x1c, u32(TE + n * TES + 0x1c) & ~mask)
@F(0x422f15)
def RouteCostsOfPlayerSetAll(cost, p):
    for n in range(0, tcount() + 1): w16(TE + n * TES + 0x662 + p * 2, cost)
@F(0x443d36)
def ShippingRouteSearch(t, dest, step, p, tier):
    w32(t + 0x1c, u32(t + 0x1c) | (0x1000 << (p & 31))); w16(t + p * 2 + 0x662, step); step += 1
    if t == dest or u32(0x5728bc): w32(0x5728bc, 1); return
    for g in range(7):
        bits = i16(t + g * 2 + 0x5c0); bit = 0
        while bits and bit < 16:
            if bits & 1:
                n = TE + (g * 16 + bit) * TES
                if u16(n + p * 2 + 0x662) == 0 and not u8(n + 0x1d) & 1 and (u8(n + 0x21) or tier >= 2):
                    if i8(n + 0x20) == p: go = True
                    elif i8(n + 0x20) == -1 or n == dest: go = tier >= 1
                    else: go = tier >= 3
                    if go: ShippingRouteSearch(n, dest, step, p, tier)
            bit += 1; bits >>= 1
@F(0x443e91)
def ShippingPricePerUnit(tier, p):
    if (1 << (p & 31)) & i16(0x499134): return 0
    near = 1 if (1 << (p & 31)) & i16(0x498dc4) else 2
    price = {0: near, 1: 3, 2: 4, 3: 5}[tier] + i16(0x4b8892 + race_of(p) * 2)
    return max(0, price)
@F(0x443f96)
def ShipmentSupplierFind(dest, r):
    owner = i8(dest + 0x20); best = 3; sup = 0
    for n in range(1, tcount() + 1):
        c = TE + n * TES
        if c != dest and u8(dest + 0x20) == u8(c + 0x20) and i32(c + 0x3a + r * 4) > i32(c + 0x670 + r * 4):
            tier = 0; w32(0x5728bc, 0)
            while u32(0x5728bc) == 0 and best > tier:
                FlagBitsOfAllTerritoriesClear((0x1000 << (u8(c + 0x20) & 31)) & 0xffffffff)
                RouteCostsOfPlayerSetAll(0, i8(c + 0x20))
                ShippingRouteSearch(c, dest, 1, i8(c + 0x20), tier)
                if u32(0x5728bc):
                    best = tier; sup = c
                    if best == 0: break
                tier += 1
        if sup:
            pr = ShippingPricePerUnit(best, owner)
            if pr <= i32(0x4ed518 + owner * PLS): w32(dest + 0x6c8, sup); w16(dest + 0x6cc, pr); return 1
    return 0
@F(0x44346c)
def ShipmentLogAdd(dest, src, r, amount, fee):
    n = i32(0x47ff74); i = 0
    while i < n:
        e = 0x5720ec + i * 20
        if i16(src + 0x1a) == i32(e) and i16(dest + 0x1a) == i32(e + 4) and i32(e + 8) == r:
            w32(e + 12, i32(e + 12) + amount); w32(e + 16, i32(e + 16) + fee); return
        i += 1
    if n < 100:
        e = 0x5720ec + i * 20
        for k, v in enumerate((i16(src + 0x1a), i16(dest + 0x1a), r, amount, fee)): w32(e + 4 * k, v)
        w32(0x47ff74, n + 1); return
    EventMessagePost(u32(0x4dd920), 97, u32(0x4a1760), 0, 0, 0)
@F(0x4440a0)
def MaterialCollectByShipping(t, r, amount, move):
    total = 0; p = PL + i8(t + 0x20) * PLS; R4 = r * 4
    saved = u32(t + 0x6c8)
    while amount > 0:
        s = u32(t + 0x6c8)
        if s == 0 or i32(s + 0x3a + R4) <= i32(s + 0x670 + R4):
            if ShipmentSupplierFind(t, r) == 0: break
        s = u32(t + 0x6c8); price = i16(t + 0x6cc)
        if s and price <= i32(p + 0xc):
            batch = min(amount, s32(i32(s + 0x3a + R4) - i32(s + 0x670 + R4)))
            if u16(t + 0x6cc): batch = min(batch, q(i32(p + 0xc), price))
            else: batch = min(batch, i32(p + 0xc))
            batch = min(batch, 10000 - i32(t + 0x3a + R4)); batch = max(0, batch)
            if batch == 0: break
            fee = s32(price * batch); total = s32(total + fee); amount -= batch
            if move:
                w32(t + 0x3a + R4, i32(t + 0x3a + R4) + batch); w32(s + 0x3a + R4, i32(s + 0x3a + R4) - batch)
                w32(p + 0xc, i32(p + 0xc) - fee); ShipmentLogAdd(t, s, r, batch, fee)
            else: w32(s + 0x670 + R4, i32(s + 0x670 + R4) + batch)
        else: w32(t + 0x6c8, 0)
    if move == 0: w32(t + 0x6c8, saved)
    return total if amount == 0 else -1
@F(0x44427c)
def AllTerritoriesMaterialCollect():
    for r in range(1, 11):
        ShipmentSupplierChoicesClear()
        while True:
            moved = 0
            for n in range(1, tcount() + 1):
                t = TE + n * TES
                if i8(t + 0x20) != -1 and i32(t + 0x670 + r * 4) > i32(t + 0x3a + r * 4):
                    miss = s32(i32(t + 0x670 + r * 4) - i32(t + 0x3a + r * 4))
                    if MaterialCollectByShipping(t, r, min(10, miss), 1) != -1: moved = 1
            if not moved: break
@F(0x43fb62)
def EatFoodInAllTerritories():
    for n in range(tcount() + 1):
        t = TE + n * TES
        need = FoodNeedOfTerritory(t); eaten = min(i32(t + 0x3e), need)
        w32(t + 0x3e, i32(t + 0x3e) - s16(eaten))
        if eaten < need:
            w8(t + 0x29, min(7, i8(t + 0x29) + 1))
            if i8(t + 0x29) == 1: EventMessagePostWithLogValues(i8(t + 0x20), 43, t, 0, 0, 0, i16(t + 0x1a), 0)
        else: w8(t + 0x29, max(0, i8(t + 0x29) - 1))
@F(0x43fc2b)
def UseEnergyInAllTerritories():
    for n in range(tcount() + 1):
        t = TE + n * TES
        need = EnergyNeedOfTerritory(t); used = min(i32(t + 0x42), need)
        w32(t + 0x42, i32(t + 0x42) - s16(used))
        if used < need:
            w8(t + 0x35, max(50, q(s32(used * 100), need)))
            EventMessagePostWithLogValues(i8(t + 0x20), 44, t, 100 - i8(t + 0x35), 0, 0, i16(t + 0x1a), 0)
        else: w8(t + 0x35, 100)

# ---- paying for materials ----
@F(0x443684)
def MetalValueOfResourceAmounts(a): return s32(i32(a + 0x1c) * 10 + i32(a + 0x14) * 5 + i32(a + 0x18) * 5 + i32(a + 0x10))
@F(0x443896)
def MetalValueOfTerritoryStock(t): return s32(i32(t + 0x56) * 10 + i32(t + 0x4e) * 5 + i32(t + 0x52) * 5 + i32(t + 0x4a))
@F(0x4438bd)
def MetalShipInForPayment(t, owed):
    k = 0
    while k < 4 and owed > 0:
        m, v = i32(0x47ff78 + k * 4), i32(0x47ff88 + k * 4)
        want = q(s32(v + owed - 1), v)
        if want > 0: MaterialCollectByShipping(t, m, want, 1)
        owed = s32(owed - v * min(want, i32(t + 0x3a + m * 4))); k += 1
@F(0x443935)
def RequiredMaterialsCollectAndPay(t, cost, paid):
    short = 0
    WantedLevelsOfAllTerritoriesClear()
    for r in range(1, 11):
        if i32(cost + 4 + r * 4) > i32(paid + r * 4):
            if r in (1, 2, 3, 8, 9):
                held = i32(t + 0x3a + r * 4); miss = s32(i32(cost + 4 + r * 4) - i32(paid + r * 4))
                if s32(miss - held) > 0: MaterialCollectByShipping(t, r, miss, 1)
                take = min(miss, i32(t + 0x3a + r * 4))
                w32(t + 0x3a + r * 4, i32(t + 0x3a + r * 4) - take); w32(paid + r * 4, i32(paid + r * 4) + take)
                if s32(miss - take): short |= 1 << r
            elif r == 4:
                owed = s32(i32(cost + 0x14) - MetalValueOfResourceAmounts(paid))
                if owed > MetalValueOfTerritoryStock(t): MetalShipInForPayment(t, owed)
                left = MetalValueOfTerritoryStock(t)
                for k in range(4):
                    m, v = i32(0x47ff78 + k * 4), i32(0x47ff88 + k * 4); st = t + 0x3a + m * 4
                    while owed > 0 and left > 0 and i32(st) != 0:
                        others = s32(left - i32(st) * v)
                        if owed >= v or owed > others:
                            w32(st, i32(st) - 1); w32(paid + m * 4, i32(paid + m * 4) + 1); owed -= v; left -= v
                        else: left = others
                if owed > 0: short |= 0x10
    return short
@F(0x4437dc)
def BuildingOrUnitPaymentCheck(p, t, cost):
    res = 0; tech = i32(cost + 0x30)
    if tech and not i16(0x498be4 + tech * 40) & (1 << (u8(p) & 31)): res |= 0x1000
    if i32(cost + 4) > i32(p + 0xc): res |= 1
    return res
@F(0x443aec)
def BuildingOrUnitPay(p, t, cost, paid):
    res = BuildingOrUnitPaymentCheck(p, t, cost)
    if not res & 0xf001:
        if i32(p + 0xc) >= i32(cost + 4): w32(p + 0xc, i32(p + 0xc) - i32(cost + 4)); w32(paid, i32(cost + 4))
        res |= RequiredMaterialsCollectAndPay(t, cost, paid)
    return res
@F(0x42958a)
def CityCenterCountOfPlayer(p):
    c = 0
    for n in range(1000):
        b = BL + n * BLS
        if i8(b + 4) == 33 and i8(0x4f243e + i16(b + 8) * TES) == p: c += 1
    return c
@F(0x4295cd)
def PriceOfBuildingType(p, ty, terrain, price):
    w32(price, i16(0x4979ae + ty * 40))
    for k in range(11): w32(price + 4 + k * 4, i32(0x497f1c + ty * 44 + k * 4))
    if ty == 33:
        c = CityCenterCountOfPlayer(i8(p))
        if c:
            for k in range(11): w32(price + 4 + k * 4, c * i32(price + 4 + k * 4))
        else: w32(price + 4, i32(price + 4) >> 1)
    w32(price + 0x30, i8(0x4979c9 + ty * 40))
@F(0x429547)
def PriceOfUnitType(p, ty, price):
    w32(price, i16(0x49854c + ty * 24))
    for k in range(11): w32(price + 4 + k * 4, i32(0x498798 + ty * 44 + k * 4))
    w32(price + 0x30, i8(0x49854f + ty * 24))
@F(0x429641)
def PriceOfCityCenterByNumber(b, price):
    w32(price, i16(0x497ed6))
    for k in range(11): w32(price + 4 + k * 4, i32(0x4984c8 + k * 4))
    w32(price + 0x30, i8(0x497ef1)); n = i16(b + 0xc)
    if n > 0:
        for k in range(11): w32(price + 4 + k * 4, n * i32(price + 4 + k * 4))
    else: w32(price + 4, i32(price + 4) >> 1)
@F(0x42a07a)
def ConstructionSiteMaterialsGather():
    BuildingOrderListBuild(); pr = SCR + 0x100
    for k in range(1000):
        b = BL + i32(0x4dd948 + k * 4) * BLS
        if u8(b + 4) and not u8(b + 2) & 2 and u8(b + 2) & 4:
            t = TE + i16(b + 8) * TES
            if i8(t + 0x20) != -1:
                if i8(b + 4) == 33: PriceOfCityCenterByNumber(b, pr)
                else: PriceOfBuildingType(PL + i8(t + 0x20) * PLS, i8(b + 4), i8(t + 0x21), pr)
                if RequiredMaterialsCollectAndPay(t, pr, b + 0x30) == 0: w16(b + 2, u16(b + 2) | 2); fill(b + 0x30, 0, 0x2c)
@F(0x42a13c)
def QueuedUnitMaterialsGather():
    BuildingOrderListBuild(); pr = SCR + 0x100
    for k in range(1000):
        b = BL + i32(0x4dd948 + k * 4) * BLS
        if u8(b + 4) and u8(b + 2) & 2 and u8(b + 2) & 4:
            t = TE + i16(b + 8) * TES
            if i8(t + 0x20) != -1:
                for z in range(4):
                    if u8(b + 0x23 + z) and u16(b + 0x28 + z * 2) == 0xffff:
                        PriceOfUnitType(PL + i8(t + 0x20) * PLS, i8(b + 0x23 + z), pr)
                        if RequiredMaterialsCollectAndPay(t, pr, b + 0x5c + z * 0x2c) == 0:
                            w16(b + 0x28 + z * 2, i32(pr)); fill(b + 0x5c + z * 0x2c, 0, 0x2c)

# ---- colonists ----
@F(0x43f847)
def PopulationGrowthOfAllTerritories(apply):
    for n in range(1, tcount() + 1):
        t = TE + n * TES
        if i8(t + 0x20) != -1 and u16(t + 0x30):
            room = HousingRoomOfTerritory(t); old = i16(t + 0x30)
            if old > room: new = room
            else:
                tg = i32(0x47f94c + i8(t + 0x21) * 4)
                fl = q(q(s32(old * 100), HousingRoomOfTerritory(t)), 2)
                g = q(s32(s32(tg * (100 - fl)) * i16(0x4b870a + race_of(i8(t + 0x20)) * 2)), 10000)
                if u32(0x47fb54): g = s32(g + g)
                new = q(s32(old * g), 100) + old
                if g > 0 and new < 100: new += 20
                if old == new: new += 25
                if new >= room: new = room
            if apply:
                w16(t + 0x30, new); TerritoryWorkersAssignAutomatically(t)
                w = q(new, 100) - (old - 100)
                if w > 0: IdleColonistsPutToWork(t, w, 0, 0, 0)
                if old != new and HousingRoomOfTerritory(t) <= new:
                    EventMessagePostWithLogValues(i8(t + 0x20), 45, t, 0, 0, 0, i16(t + 0x1a), 0)
            w16(t + 0x32, q(s32((new - old) * 100), old))
@F(0x43fd06)
def PatrollingUnitCountOfTerritory(t):
    c = 0; u = u32(t + 0x76)
    while u: c += i8(u + 0x25) == 9; u = u32(u + 0x54)
    return c
AttackOfMapUnit = unported(0x423b25, 'AttackOfMapUnit')
@F(0x43fcd5)
def SuppressionMoraleOfTerritory(t):
    c = 0; u = u32(t + 0x76)
    while u:
        if i8(u + 0x25) == 12: c = s32(c + AttackOfMapUnit(u))
        u = u32(u + 0x54)
    return c
@F(0x43fd2c)
def MoraleForecastOfTerritory(t):
    C = 0x4dd898; fill(C, 0, 0x24)
    if i8(t + 0x20) == -1: w32(C, 100); w32(C + 0x20, 100); return 100
    r = race_of(i8(t + 0x20))
    if u16(0x4b8726 + r * 2) == 0: w32(C, 80)
    else:
        w32(C, i8(t + 0x27)); w32(C + 0x10, i32(0x47f934 + TaxLevelOfTerritory(PL + i8(t + 0x20) * PLS, t) * 4))
        lim = q(s32(i32(0x47f960 + i8(t + 0x21) * 4) * i16(0x4b86fc + r * 2)), 100); pop = i16(t + 0x30)
        w32(C + 4, max(q(s32((lim - pop) * 25), pop), -20) if lim < pop else 0)
        w32(C + 8, i32(0x47f98c + i8(t + 0x29) * 4))
        w32(C + 0xc, -PatrollingUnitCountOfTerritory(t)); w32(C + 0x14, SuppressionMoraleOfTerritory(t))
        w32(C + 0x18, min(i16(t + 0x2c), 25)); w32(C + 0x1c, min(s32(i32(t + 0x62) * 2), 10))
    for k in range(8): w32(C + 0x20, i32(C + 0x20) + i32(C + k * 4))
    m = s16(i32(C + 0x20))
    m = max(m, 0); m = min(m, 100)
    return min(m, s32(i32(C) + 10))
@F(0x43fef6)
def AllTerritoriesMoraleUpdate(store):
    for n in range(tcount() + 1):
        t = TE + n * TES
        if i8(t + 0x20) != -1:
            m = MoraleForecastOfTerritory(t)
            if store: w8(t + 0x27, m)

# ---- research ----
@F(0x44dd0e)
def PlayersWithTwoLevelTechnologyView():
    return sum(1 << p for p in range(7) if u16(0x4b88ae + race_of(p) * 2))
@F(0x44dd41)
def TechnologyResearchCost(p, tech): return i16(tech + 0x1e)
@F(0x44de3b)
def TechnologyLearn(p, rec):
    T = 0x498be4; bit = 1 << (p & 31)
    w16(rec, u16(rec) | bit); w16(rec + 2, u16(rec + 2) & ~bit)
    for s in range(4):
        c = T + i16(rec + 0x20 + s * 2) * 40
        if not i16(c) & bit and version_limit(3) > i16(c + 0x1c): w16(c + 2, u16(c + 2) | bit)
        if PlayersWithTwoLevelTechnologyView() & bit:
            for z in range(4):
                g = T + i16(c + 0x20 + z * 2) * 40
                if not i16(g) & bit and version_limit(3) > i16(g + 0x1c): w16(g + 2, u16(g + 2) | bit)
    if not i16(0x49915c) & bit:
        if all(i16(T + k * 40) & bit for k in range(1, 35)): w16(0x49915e, u16(0x49915e) | bit)
@F(0x44ddb9)
def ResearchAutomaticPick(p, unused):
    bit = 1 << (u8(p) & 31)
    for k in range(1, 36):
        if i16(0x498be6 + k * 40) & bit and (i8(p + 1) >= 3 or version_limit(3) > i16(0x498c00 + k * 40)): return k
    if version_limit(3) == 10 and not i16(0x49915c) & bit: return 35
    return 0
@F(0x44df27)
def ResearchProgressOfPlayerAdvance(p, points):
    k = i8(p + 0x3a); rec = 0x498be4 + k * 40; a = rec + 6 + i8(p) * 2
    w16(a, u16(a) + points)
    if points == 0 and u8(p + 0x3a) == 0: return
    if TechnologyResearchCost(p, rec) > i16(a): return
    if u8(p + 0x3a): EventMessagePostWithLogValues(i8(p), 46, u32(rec + 0x14), 0, 0, 0, i8(p + 0x3a), 0)
    elif ResearchAutomaticPick(p, 0): EventMessagePostWithLogValues(i8(p), 47, 0, 0, 0, 0, i8(p + 0x3a), 0)
    TechnologyLearn(i8(p), rec)

# ---- riots ----
@F(0x440045)
def RiotEffectsOnTerritory(t, killed):
    w16(t + 0x30, u16(t + 0x30) - (killed & 0xffff)); cost = SCR + 0x200
    for s in range(36):
        b = sq(t, s)
        if b:
            d = RandomBelowLimit(100)
            if d <= (q(100 - i8(t + 0x27), 4) & 0xffffffff):
                PriceOfBuildingType(PL + i8(t + 0x20) * PLS, i8(b + 4), i8(t + 0x21), cost)
                dm = i16(b + 0x14) + q(i32(cost), 2)
                w16(b + 0x14, min(i32(cost), dm))
                EventMessagePost(i8(t + 0x20), 61, t, u32(0x4979a4 + i8(b + 4) * 40), 0, 0)
DefectionTargetTerritory = unported(0x43ff99, 'DefectionTargetTerritory')
TechnologyToStealPick = unported(0x450fc8, 'TechnologyToStealPick')
@F(0x4401ae)
def RiotsAndDefectionsInTerritory(t):
    if u16(t + 0x30) == 0 or i8(t + 0x20) == -1: return
    HappyAndUnhappyColonistIcons(t, SCR + 8, SCR + 12); unhappy = i32(SCR + 12)
    roll = RandomBelowLimit(100)
    if roll < (SuppressionMoraleOfTerritory(t) & 0xffffffff):
        group = RandomBelowLimit(max(100, s32(unhappy * 100))) + 1
        group = min(group, i16(t + 0x30) - 50)
        rc = DefectionTargetTerritory(t)
        if group <= 0 or rc == 0: return
        lr = race_of(i8(t + 0x20)); tech = TechnologyToStealPick(i8(rc + 0x20), i8(t + 0x20))
        w16(t + 0x30, u16(t + 0x30) - group); w16(rc + 0x30, u16(rc + 0x30) + group)
        rr = race_of(i8(rc + 0x20))
        EventMessagePost(i8(t + 0x20), 63, group, t, u32(0x4a1068 + rr * 4), 0)
        EventMessagePost(i8(rc + 0x20), 65, group, u32(0x4a1068 + lr * 4), rc, 0)
        if tech: EventMessagePostWithLogValues(i8(rc + 0x20), 64, u32(0x4a1068 + lr * 4), u32(0x498bf8 + tech * 40), 0, 0, tech, 0)
        TechnologyLearn(i8(rc + 0x20), 0x498be4 + tech * 40); return
    MoraleForecastOfTerritory(t)
    if i32(0x4dd8b8) > i32(0x4dd898): return
    mor = i8(t + 0x27); th = i16(0x4b8726 + race_of(i8(t + 0x20)) * 2)
    if mor < th:
        if RandomBelowLimit(100) < ((th - mor) & 0xffffffff):
            k = s32(unhappy * 50); EventMessagePost(i8(t + 0x20), 62, t, k, 0, 0); RiotEffectsOnTerritory(t, k)
        else: EventMessagePost(i8(t + 0x20), 67, t, 0, 0, 0)
        return
    if mor < th * 2: EventMessagePost(i8(t + 0x20), 66, t, 0, 0, 0)

# ---- production ----
@F(0x42a21d)
def BestSquareForUpgradedBuilding(t, b):
    best, by = i8(b + 7), 0
    f, s2 = {1: (12, 13), 2: (3, 4), 3: (15, 0)}.get(u8(b + 5), (0, 0))
    if f:
        for row in range(2):
            for col in range(2):
                s = i8(b + 7) + col - row * 6
                y = YieldOfBuildingSquares(t, t + 0x140 + s * 32, f, 100, 1)
                if s2: y = s32(y + YieldOfBuildingSquares(t, t + 0x140 + s * 32, s2, 100, 1))
                if y > by: best, by = s, y
    return best
@F(0x428bea)
def BuildingFootprintClear(t, col, row, size):
    y = row
    while y > row - size:
        x = col
        while x < size + col: a = t + 0x142 + (y * 6 + x) * 32; w16(a, u16(a) & 0xfff); x += 1
        y -= 1
    w32(t + 0x154 + (row * 6 + col) * 32, 0)
@F(0x429057)
def BuildingFootprintMark(t, b, s, size):
    o = s * 32; w32(t + 0x154 + o, b)
    def orw(a, v): w16(a, u16(a) | v)
    if size == 2:
        orw(t + 0x142 + o, 0x1000); orw(t + 0x162 + o, 0x2000); orw(t + 0x82 + o, 0x4000); orw(t + 0xa2 + o, 0x8000)
        w8(t + 0x170 + o, 0); w8(t + 0xb0 + o, u8(t + 0xb0 + o) & 0xfb); w8(t + 0x150 + o, u8(t + 0x150 + o) & 0xfd)
    else: orw(t + 0x142 + o, 0x4000)
RES = {4: 6, 3: 4, 12: 1, 13: 3, 15: 2, 6: 8, 16: 9}
@F(0x42a312)
def TerritoryProductionBarsApply(t, apply, pas):
    p = PL + i8(t + 0x20) * PLS
    TerritoryWorkersAssignAutomatically(t)
    rs = [0] * 11; trade = culture = research = trii = steel = 0; out = SCR + 0x300
    for s in range(36):
        b = sq(t, s)
        if not (b and u8(b + 4) and u8(b + 2) & 4 and u8(b + 2) & 2): continue
        BarOutputsOfBuilding(p, t, s, out, 0)
        o = [i32(out + 4 * k) for k in range(5)]
        for bar in range(5):
            kind = i8(b + 0x1e + bar); v = o[bar]; owner = i8(t + 0x20)
            if pas == 1:
                if kind in RES: rs[RES[kind]] = s32(rs[RES[kind]] + s16(v))
                elif kind == 8 and apply:
                    if RandomBelowLimit(100, 0x478533) < (v & 0xffffffff):
                        rs[10] += 1; EventMessagePost(owner, 0x31, t, 0, 0, 0)
                elif kind == 17 and apply:
                    if UpgradeLaborOfBuilding(b) != -1:
                        w16(b + 0x16, u16(b + 0x16) + v)
                        if UpgradeLaborOfBuilding(b) <= i16(b + 0x16):
                            ty = i8(b + 4)
                            if i8(0x4979ad + ty * 40) == 2 and i8(0x4979d5 + ty * 40) == 1:
                                c, r = rem(i8(b + 7), 6), q(i8(b + 7), 6)
                                BuildingFootprintClear(t, c, r, 2)
                                w8(b + 7, BestSquareForUpgradedBuilding(t, b))
                                BuildingFootprintMark(t, b, i8(b + 7), 1)
                            EventMessagePost(owner, 0x3a, u32(0x4979a4 + ty * 40), t, u32(0x4979cc + ty * 40), 0)
                            w8(b + 4, u8(b + 4) + 1); w16(b + 0x16, 0); w8(b + 0x19, 0)
                            SettlementRoadsRebuild(t)
                elif kind == 2 and apply:
                    if u32(0x499c20) and u32(0x4ed500) == 1 and owner == i32(0x4dd920): w16(b + 0x14, 0)
                    else:
                        w16(b + 0x14, u16(b + 0x14) - v); w16(b + 0x14, max(0, i16(b + 0x14)))
                    if u16(b + 0x14) == 0:
                        BuildingBarKindsSet(p, b)
                        if i8(p + 1) >= 3:
                            fill(b + 0x19, 0, 5)
                            w8(b + (0x19 if u8(b + 0x1f) == 0 else 0x1a), 100)
                        else: BuildingBarSharesReset(b)
                        if i8(b + 4) == 0x21:
                            if owner == i32(0x4dd920): EventMessagePost(i32(0x4dd920), 0x36, t, 0, 0, 0)
                            else: EventMessagePost(i32(0x4dd920), 0x35, u32(0x4a1068 + race_of(owner) * 4), 0, 0, 0)
                        elif not u8(b + 2) & 0x40:
                            EventMessagePost(owner, 0x32, u32(0x4979a4 + i8(b + 4) * 40), t, 0, 0); w16(b + 2, u16(b + 2) | 0x40)
                        else: EventMessagePost(owner, 0x33, u32(0x4979a4 + i8(b + 4) * 40), t, 0, 0)
                elif kind == 11 and apply: UnitQueueBuildUnits(t, b, v)
                elif kind == 5: research = s32(research + s16(v))
                elif kind == 7: culture = s32(culture + s16(v))
                elif kind == 14: trade = s32(trade + s16(v))
            if pas == 2:
                if kind == 9: steel = s32(steel + v)
                elif kind == 10: trii = s32(trii + v)
    def addto(a, v): w32(t + a, i32(t + a) + v)
    if apply == 0:
        for r in range(1, 11): addto(0x69c + r * 4, s16(rs[r]))
        addto(0x6ac, -s16(steel)); addto(0x6b0, s16(steel)); addto(0x6b4, -s16(trii)); addto(0x6b8, s16(trii))
    else:
        w32(p + 0xc, i32(p + 0xc) + trade); w16(p + 0x3c, u16(p + 0x3c) + research)
        for r in range(1, 11): addto(0x3a + r * 4, s16(rs[r]))
        if pas == 2:
            if i32(t + 0x4a) < steel: MaterialCollectByShipping(t, 4, s32(steel - i32(t + 0x4a)), 1)
            if i32(t + 0x52) < trii: MaterialCollectByShipping(t, 6, s32(trii - i32(t + 0x52)), 1)
            steel = min(steel, i32(t + 0x4a)); trii = min(trii, i32(t + 0x52))
            addto(0x4a, -s16(steel)); addto(0x4e, s16(steel)); addto(0x52, -s16(trii)); addto(0x56, s16(trii))
    if pas == 1: w16(t + 0x2a, trade); w16(t + 0x2c, culture); w16(t + 0x2e, research)
@F(0x42a92f)
def ProductionPassOfAllTerritories(pas, apply):
    for n in range(1, tcount() + 1):
        if i8(TE + n * TES + 0x20) != -1: TerritoryProductionBarsApply(TE + n * TES, apply, pas)
@F(0x4404a9)
def EconomyStepOfTurn():
    ShipmentLogClear(); WantedLevelsOfAllTerritoriesClear()
    for p in range(i32(0x47fb48)): w16(PL + p * PLS + 0x3c, 0)
    for n in range(1, tcount() + 1): fill(TE + n * TES + 0x69c, 0, 0x2c); fill(TE + n * TES + 0x670, 0, 0x2c)
    AllTerritoriesTaxesCollect()
    ProductionPassOfAllTerritories(1, 1)
    FoodAndEnergyNeedsRecord(); AllTerritoriesMaterialCollect()
    EatFoodInAllTerritories(); UseEnergyInAllTerritories()
    ProductionPassOfAllTerritories(2, 1)
    ConstructionSiteMaterialsGather(); QueuedUnitMaterialsGather()
    PopulationGrowthOfAllTerritories(1); AllTerritoriesMoraleUpdate(1)
    for p in range(i32(0x47fb48)): ResearchProgressOfPlayerAdvance(PL + p * PLS, i16(PL + p * PLS + 0x3c))
    for n in range(1, tcount() + 1): RiotsAndDefectionsInTerritory(TE + n * TES)
    AllTerritoriesBarsRefresh()
# defined in other modules; bound by turn.py
def EventMessagePost(*a): raise Unported('not bound')
EventMessagePostWithLogValues = SettlementRoadsRebuild = UnitQueueBuildUnits = EventMessagePost
