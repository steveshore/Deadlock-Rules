"""Messages, units, missions, roads, seeing, territory refresh, battles step (no battle), victory, start-of-turn steps."""
import re
import econ
from econ import *
debug = []
@F(0x430287)
def dbg(a): debug.append(text(a))   # debug log line

# ---- event messages ----
def sprintf(fmt, args):
    args = list(args)
    def one(m):
        if m.group(0) == '%%': return '%'
        v = args.pop(0)
        return text(v) if m.group(1) == 's' else str(s32(v))
    return re.sub(r'%%|%([sd])', one, text(fmt))
@F(0x436440)
def EventMessageIndexFindByNumber(number):
    for k in range(98):
        if number == i16(0x47a8a6 + k * 18): return k
    return 0
@F(0x436463)
def EventLogEntryPriorityCompare(a, b):
    d = i16(0x47a8a0 + EventMessageIndexFindByNumber(i32(b)) * 18) - i16(0x47a8a0 + EventMessageIndexFindByNumber(i32(a)) * 18)
    return -1 if d == 0 else d
COMPARE[0x436463] = EventLogEntryPriorityCompare
@F(0x4364a1)
def EventLogSortByPriority(): QuickSort(0x571db8, u32(0x5720d8), 16, 0x436463)
@F(0x4371aa)
def MessageLogClear():
    fill(0x571db8, 0, 0x320); w32(0x5720d8, 0); w32(0x47a85c, 0x4d1ed4); fill(0x4d1ed4, 0, 0xc00)
EventLogHighestPriorityEntryDiscard = unported(0x436e83, 'EventLogHighestPriorityEntryDiscard')
@F(0x436f73)
def EventLogEntryAdd(tx, message, ln):
    pr = i16(0x47a8a0 + EventMessageIndexFindByNumber(message) * 18); ln += 1
    while u32(0x47a85c) + ln >= 0x4d2ad3:
        if EventLogHighestPriorityEntryDiscard(pr) == 0: return -1
    n = i32(0x5720d8); e = 0x571db8 + n * 16; p = u32(0x47a85c)
    w32(e + 4, p); w32(0x47a85c, p + ln); wr(p, rd(tx, ln)); w8(p + ln - 1, 0)
    w32(e, message); w32(0x5720d8, n + 1); return n
SendDiplomaticNotice = noop(0x446924, 'SendDiplomaticNotice'); SendDiplomacyClipMessage = noop(0x4455d8, 'SendDiplomacyClipMessage')
@F(0x42b204)
def DiplomacyMessageQueueAdd(sender, mask, kind, v1, v2, v3, v4):
    w = u32(0x478eac); nx = w + 0x1c
    if nx >= 0x4bfdb4: nx = 0x4bf91c
    if nx == u32(0x478ea8): return
    for k, v in enumerate((sender, mask, kind, v1, v2, v3, v4)): w32(w + 4 * k, v)
    send = sender == i32(0x4dd920) or (u32(0x4dd920) == u32(0x47fab8) and i8(0x4ed50d + PLS * sender) >= 3)
    if send and kind == -1: SendDiplomaticNotice(sender, mask, v1, v2, v3)
    elif kind == -2: raise Unported('custom chat')
    elif send: SendDiplomacyClipMessage(sender, mask, kind, v1)
    w32(0x478eac, nx)
REACT = {3: (5, 0), 8: (75, 2), 12: (75, 2), 14: (50, 3), 16: (50, 4), 21: (50, 5), 19: (50, 6), 22: (10, 7), 31: (25, 8),
         43: (10, 9), 44: (5, 10), 53: (50, 11), 54: (80, 12), 32: (20, 13), 33: (30, 14), 37: (70, 15), 61: (5, 16),
         63: (75, 17), 64: (50, 18), 84: (50, 19), 88: (50, 20)}
@F(0x415138)
def PsychoPsusieMessageReaction(p, m, a1, a2, a3, a4, s, ter):
    if u32(0x4dd918) or u32(0x4b53c8 + 4 * p): return
    if m == 14: w8(0x4b53c0 + p, 2)
    elif m in (16, 21, 19): w8(0x4b53c0 + p, 1)
    if m not in REACT: return
    chance, kind = REACT[m]
    if FirstGeneratorNext() % 100 >= chance: return
    e = 0x470f1e + race_of(p) * 0xaaa + kind * 0x82
    if u8(e + 4) == 0: return
    clip = i16(e + 6 + 2 * (FirstGeneratorNext() % u8(e + 4)))
    w32(0x4b53c8 + 4 * p, 1); DiplomacyMessageQueueAdd(p, 0x7f, kind, clip, a2, a3, a4)
@F(0x4153dd)
def ComputerPlayerEventMessageReaction(p, m, a1, a2, a3, a4, s, ter):
    if m in (14, 16, 19, 21, 32, 33, 38, 31, 34): raise Unported('reaction of a computer player to message %d (war, 0x41447d, 0x4143c0)' % m)
    PsychoPsusieMessageReaction(p, m, a1, a2, a3, a4, s, ter)
def react(p, *a):
    if u32(0x4dd920) == u32(0x47fab8):
        h = i8(0x4ed50d + p * PLS) - 3
        if h >= 0: {0x415138: PsychoPsusieMessageReaction, 0x4153dd: ComputerPlayerEventMessageReaction}[u32(0x470b24 + h * 24)](p, *a)
@F(0x437021)
def EventMessagePost(p, m, a1, a2, a3, a4):
    if p == i32(0x4dd920):
        r = EventMessageIndexFindByNumber(m); cat = i16(0x47a8a8 + r * 18)
        if cat != -1 and u32(0x47fafc + cat * 4) == 0: return -1
        if i32(0x5720d8) >= 50 and EventLogHighestPriorityEntryDiscard(i16(0x47a8a0 + r * 18)) == 0: return -1
        tx = sprintf(u32(0x47a8ae + r * 18), (a1, a2, a3, a4)).encode('cp1252'); b = SCR + 0x1000
        wr(b, tx + b'\0'); return EventLogEntryAdd(b, m, len(tx))
    react(p, m, a1, a2, a3, a4, 0, 0)
    return -1
@F(0x437118)
def EventMessagePostWithLogValues(p, m, a1, a2, a3, a4, v1, v2):
    if p == i32(0x4dd920):
        k = EventMessagePost(p, m, a1, a2, a3, a4)
        if k != -1: w32(0x571dc0 + k * 16, v1); w32(0x571dc4 + k * 16, v2)
    else: react(p, m, a1, a2, a3, a4, v1, v2)
@F(0x43722d)
def EventMessageLogHasMessageToShow():
    for e in range(i32(0x5720d8)):
        r = EventMessageIndexFindByNumber(i32(0x571db8 + e * 16)); cat = i16(0x47a8a8 + r * 18)
        if u32(0x47a8a2 + r * 18) and i32(0x47fafc + cat * 4) == 1: return 1
    return 0

# ---- settlement roads ----
STEP = lambda d: (i16(0x480a34 + d * 2), i16(0x480a3c + d * 2))
@F(0x448cc1)
def SettlementRoadCostSearchStep(s, cost):
    T = u32(0x5751dc); col, row = rem(s, 6), q(s, 6)
    w16(T + 0x140 + s * 32 + 0x12, cost)
    if s == i32(0x5751d8): w32(0x5751d4, cost); return
    for d in range(4):
        dx, dy = STEP(d); c, r = dx + col, dy + row
        if 0 <= c <= 5 and 0 <= r <= 5:
            ns = r * 6 + c; n = T + 0x140 + ns * 32
            kind = i16(n + 2) & 0xfff; marks = i16(n + 2) & 0xf000
            if marks != 0x2000:
                nc = cost + (1 if u8(n + 0x10) else 25 if kind == 0xfff else i32(0x480a44 + kind * 4))
                if nc < i16(n + 0x12) and nc < i32(0x5751d4): SettlementRoadCostSearchStep(ns, nc)
@F(0x448dbe)
def SettlementRoadCostSearchStart(t, start, target):
    for s in range(36): w16(t + 0x140 + s * 32 + 0x12, 0x7fff)
    w32(0x5751d4, 0x7fff); w32(0x5751d8, target); w32(0x5751dc, t)
    SettlementRoadCostSearchStep(start, 0)
@F(0x448e01)
def SettlementRoadPathLay(t, s):
    nxt = cur = t + 0x140 + s * 32; cost = i16(nxt + 0x12)
    while cost != 0:
        bd = -1
        for d in range(4):
            dx, dy = STEP(d); c, r = i8(cur) + dx, i8(cur + 1) + dy
            if c >= 0 and r >= 0 and c < 6 and r < 6:
                n = t + 0x140 + (r * 6 + c) * 32
                if i16(n + 0x12) < cost: cost = i16(n + 0x12); nxt = n; bd = d
        if bd == -1: return
        if u8(nxt + 0x10): cost = 0
        w8(cur + 0x10, u8(cur + 0x10) | u8(0x480a24 + bd * 2)); w8(nxt + 0x10, u8(nxt + 0x10) | u8(0x480a2c + bd * 2))
        cur = nxt
@F(0x448edc)
def SettlementRoadsRebuild(t):
    for s in range(36): w8(t + 0x140 + s * 32 + 0x10, 0)
    h = BuildingOfFamilyFind(t, 13, 0)
    if h == -1: return
    for s in range(36):
        b = sq(t, s)
        if b and u8(b + 4) and s != h: SettlementRoadCostSearchStart(t, h, s); SettlementRoadPathLay(t, s)

# ---- world map roads ----
@F(0x448c4e)
def WorldMapRoadLinksClear():
    for n in range(1, tcount() + 1):
        t = TE + n * TES
        for c in range(i8(t + 0x7e)): w8(u32(t + 0x80 + c * 4) + 6, 0)
@F(0x448901)
def WorldRoadSearchQueueAdd(x, y):
    k = i32(0x5751e4); w16(0x5751e8 + k * 4, x); w16(0x5751ea + k * 4, y); w32(0x5751e4, rem(k + 1, 160))
@F(0x44893e)
def WorldRoadSearchQueueTake(xo, yo):
    h = i32(0x5751e0)
    if h == i32(0x5751e4): return 0
    w32(xo, i16(0x5751e8 + h * 4)); w32(yo, i16(0x5751ea + h * 4)); w32(0x5751e0, rem(h + 1, 160)); return 1
@F(0x448993)
def WorldRoadCellIsPassable(x, y):
    if x < 0 or x >= i8(0x47fb6a) or y < 0 or y >= i8(0x47fb6b): return 0
    t = TE + i16(0x4ee5a0 + y * 400 + x * 10) * TES
    return 0 if u16(t + 0x30) == 0 or i8(t + 0x20) != i32(0x4dd920) else 1
@F(0x4489f7)
def WorldRoadCellStepCost(x, y): return i16(0x480a5c + i8(0x4ee5a3 + y * 400 + x * 10) * 2)
@F(0x448a1b)
def WorldRoadDistanceSearch(x, y, tx, ty):
    best = 0x7fff; D = lambda x, y: 0x4ee5a6 + y * 400 + x * 10
    for r in range(40):
        for c in range(40): w16(D(c, r), 0x7fff)
    w32(0x5751e4, 0); w32(0x5751e0, 0); w16(D(x, y), 0); WorldRoadSearchQueueAdd(x, y)
    while WorldRoadSearchQueueTake(SCR + 0x20, SCR + 0x24):
        x, y = i32(SCR + 0x20), i32(SCR + 0x24); dist = i16(D(x, y))
        for d in range(4):
            dx, dy = STEP(d); nx, ny = dx + x, dy + y
            if WorldRoadCellIsPassable(nx, ny):
                nd = WorldRoadCellStepCost(nx, ny) + dist
                if nd < best:
                    if nx == tx and ny == ty: best = nd
                    elif nd < i16(D(nx, ny)): w16(D(nx, ny), nd); WorldRoadSearchQueueAdd(nx, ny)
@F(0x4487e4)
def WorldRoadPathLayBack(sx, sy, fx, fy):
    cell = prev = 0x4ee59e + fy * 400 + fx * 10; bd = i16(cell + 8); di = 0
    if bd == 0: return
    while True:
        cur = cell
        for d in range(4):
            dx, dy = STEP(d); nx, ny = i8(cur) + dx, i8(cur + 1) + dy
            if nx < 0 or ny < 0 or nx >= i8(0x47fb6a) or ny >= i8(0x47fb6b): continue
            n = 0x4ee59e + ny * 400 + nx * 10
            if i8(0x4f243e + i16(n + 2) * TES) != i32(0x4dd920) or i16(n + 8) >= bd: continue
            bd = i16(n + 8); cell = n; di = d
        if u8(cell + 6): bd = 0
        w8(prev + 6, u8(prev + 6) | u8(0x480a24 + di * 2)); w8(cell + 6, u8(cell + 6) | u8(0x480a2c + di * 2))
        prev = cell
        if bd == 0: return
@F(0x448b32)
def WorldMapRoadsToNeighborTerritoriesBuild(t):
    if i8(t + 0x20) != i32(0x4dd920) or u16(t + 0x30) == 0 or u8(t + 0x7e) == 0 or u8(t + 0x21) == 0: return
    for w in range(7):
        for b in range(16):
            if i16(t + 0x5c0 + w * 2) & (1 << b):
                n = w * 16 + b
                if n <= tcount():
                    g = TE + n * TES
                    if u8(g + 0x20) == u8(t + 0x20) and u16(g + 0x30) and u8(g + 0x21):
                        a = u32(t + 0x80 + i8(t + 0x74) * 4); z = u32(g + 0x80 + i8(g + 0x74) * 4)
                        WorldRoadDistanceSearch(i8(a), i8(a + 1), i8(z), i8(z + 1)); WorldRoadPathLayBack(i8(a), i8(a + 1), i8(z), i8(z + 1))
@F(0x448c8b)
def WorldMapRoadsRebuild():
    WorldMapRoadLinksClear()
    for n in range(1, tcount() + 1): WorldMapRoadsToNeighborTerritoriesBuild(TE + n * TES)

# ---- unit lists ----
UnitListValidateAll = noop(0x422029, 'UnitListValidateAll')
@F(0x422ff1)
def UnitIsOnCovertMission(u): return 1 if i8(u + 0x25) in (1, 2, 3, 4, 5, 6) else 0
@F(0x42277d)
def UnitListContainsUnit(u, head):
    e = u32(head)
    while e:
        if e == u: return 1
        e = u32(e + 0x54)
    return 0
def unlink(u, head):
    if u32(u + 0x58): w32(u32(u + 0x58) + 0x54, u32(u + 0x54))
    if u32(u + 0x54): w32(u32(u + 0x54) + 0x58, u32(u + 0x58))
    if u == u32(head): w32(head, u32(u + 0x54))
@F(0x422204)
def UnitListAddRecordFromFreeList(head):
    H = 0x477944; UnitListValidateAll(2)
    if u32(H) == 0 or u32(u32(H) + 0x54) == 0: return 0
    if u32(u32(H) + 0x54) < 0x56545e or u32(u32(H) + 0x54) >= 0x571d9e: return 0
    r = u32(H); w32(H, u32(r + 0x54)); w32(u32(H) + 0x58, 0)
    if u32(head): w32(r + 0x54, u32(head)); w32(u32(head) + 0x58, r)
    else: w32(r + 0x54, 0)
    w32(head, r); UnitListValidateAll(3); return r
@F(0x42228d)
def UnitListRemoveRecordToFreeList(u, head):
    H = 0x477944; UnitListValidateAll(4)
    e = u32(head)
    while e:
        if e == u:
            unlink(u, head); fill(u, 0, 0x5c); w32(u + 0x54, u32(H)); w32(u32(H) + 0x58, u); w32(H, u); UnitListValidateAll(5); return
        e = u32(e + 0x54)
    dbg(0x477c50)
@F(0x422318)
def UnitListMoveUnit(u, t, a, b):
    if a == b: return 1
    UnitListValidateAll(6); e = u32(a)
    while e:
        if e == u:
            unlink(u, a)
            if u32(b): w32(u32(b) + 0x58, u)
            w32(u + 0x54, u32(b)); w32(u + 0x58, 0); w32(b, u); w32(u + 0x3c, t); UnitListValidateAll(7); return 1
        e = u32(e + 0x54)
    dbg(0x477c69); return 0
@F(0x4224a2)
def UnitLeaveShip(u):
    s = u32(u + 0x48)
    if s:
        for k in range(3):
            if u32(s + 0x48 + k * 4) == u: w32(s + 0x48 + k * 4, 0); w32(u + 0x48, 0); return 1
        dbg(0x477ce5)
    else: dbg(0x477d20)
    return 0
@F(0x4227fb)
def UnitRemoveWithCargo(u):
    if u8(u + 6) == 0: return
    t = u32(u + 0x3c)
    if i8(u + 7) in (4, 5):
        for k in range(3):
            if u32(u + 0x48 + k * 4): UnitRemoveWithCargo(u32(u + 0x48 + k * 4))
    elif u32(u + 0x48): UnitLeaveShip(u)
    for h in (t + 0x76, t + 0x7a):
        if UnitListContainsUnit(u, h): UnitListRemoveRecordToFreeList(u, h); return
    dbg(0x477d63)
@F(0x4227a4)
def UnitDisband(u):
    t = u32(u + 0x3c)
    if i8(u + 6) == 0x18 and u8(t + 0x21):
        w16(t + 0x30, u16(t + 0x30) + 100)
        if HousingRoomOfTerritory(t) < i16(t + 0x30): w16(t + 0x30, HousingRoomOfTerritory(t))
        TerritoryWorkersAssignAutomatically(t); IdleColonistsPutToWork(t, 1, 0, 0, 0)
    UnitRemoveWithCargo(u)
@F(0x430b7a)
def SeaStackCategoryOfUnit(u): return {4: 0, 5: 0, 0: 1, 1: 1, 2: 1, 6: 1, 7: 1, 8: 1, 10: 1, 3: 2, 9: 3}.get(i8(u + 7), 0)
@F(0x430dea)
def LandStackCategoryOfUnit(u): return {2: 1, 8: 1, 3: 2, 9: 3}.get(i8(u + 7), 0)
@F(0x4239d9)
def UnitRankFromExperience(e): return 0 if e < 100 else 1 if e <= 400 else 2
UnitCreateInTerritory = unported(0x422656, 'UnitCreateInTerritory')
@F(0x42984c)
def UnitQueueCloseGaps(b):
    for _ in range(4):
        for z in range(4):
            if u8(b + 0x23 + z) == 0:
                for k in range(z, 3):
                    w8(b + 0x23 + k, u8(b + 0x24 + k)); w16(b + 0x28 + k * 2, u16(b + 0x2a + k * 2))
                    wr(b + 0x5c + k * 0x2c, rd(b + 0x88 + k * 0x2c, 0x2c))
                w8(b + 0x26, 0); w16(b + 0x2e, 0); fill(b + 0xe0, 0, 0x2c)
@F(0x4298d5)
def UnitQueueBuildUnits(t, b, output):
    if u16(b + 0x14): return
    if any(u8(b + 0x23 + z) for z in range(4)): raise Unported('UnitQueueBuildUnits 0x4298d5 with units in the queue')
    UnitQueueCloseGaps(b)

# ---- artifact, owner, building placement ----
@F(0x441aea)
def ArtifactFind(t):
    T = 0x498be4; owner = i8(t + 0x20); bit = 1 << (owner & 31)
    left = RandomBelowLimit(6, 0x47fe0e) + 1; lvl = 0; gift = 0
    for k in range(1, 36):
        r = T + k * 40
        if i16(r) & bit: lvl = i16(r + 0x1c); continue
        left -= 1
        if left > 0: continue
        if i16(r + 0x1c) <= lvl + 2: gift = k
        else:
            while r > T:
                if not i16(r) & bit and i16(r + 0x1c) <= lvl + 2: gift = (r - T) // 40; break
                r -= 40
        break
    if gift == 0: return
    EventMessagePostWithLogValues(owner, 60, t, u32(0x498bf8 + gift * 40), 0, 0, gift, 0)
    TechnologyLearn(owner, T + gift * 40); w32(t + 0x1c, u32(t + 0x1c) & 0xffffffef)
@F(0x42306f)
def TerritoryShrineAndArtifactCheck(t):
    if BuildingOfFamilyFind(t, 11, 0) != -1: EventMessagePost(i8(t + 0x20), 59, t, 0, 0, 0)
    if u8(t + 0x1c) & 0x10: ArtifactFind(t)
@F(0x441f8e)
def TerritoryOwnerChange(t, owner):
    w8(t + 0x29, 0); w16(t + 0x30, 0); w8(t + 0x26, 0); w8(t + 0x20, owner)
    if owner == -1: return
    w8(t + 0x27, 100 if u16(0x4b8726 + i8(PL + owner * PLS + 2) * 2) else 80)
@F(0x41f3e0)
def TerritoryBuildingSitesCount(t): return sum(1 for s in range(36) if u16(t + 0x142 + s * 32) != 0xfff)
@F(0x428ddf)
def TerritoryBordersTerritoryOfTerrain(t, terrain):
    for w in range(7):
        bits = i16(t + w * 2 + 0x5c0); b = 0
        while bits and b < 16:
            if bits & 1:
                n = TE + (w * 16 + b) * TES
                if u8(n + 0x7e) and i8(n + 0x21) == terrain and not u8(n + 0x1d) & 1: return 1
            b += 1; bits >>= 1
    return 0
@F(0x428e44)
def BuildingFootprintCoversBonusSquare(t, ty, s):
    size = i8(0x4979ad + ty * 40); c0, r0 = rem(s, 6), q(s, 6); r = r0
    while r > r0 - size:
        for c in range(c0, size + c0):
            if u8(t + 0x140 + (r * 6 + c) * 32 + 4): return 1
        r -= 1
    return 0
@F(0x428f5b)
def BuildingPlacementCheck(t, ty, s):
    size = i8(0x4979ad + ty * 40); c0, r0 = rem(s, 6), q(s, 6); fam = i8(0x4979ab + ty * 40)
    if u8(t + 0x21) == 0: return 3
    if fam == 9 and BuildingOfFamilyFind(t, 9, 0) != -1: return 4
    if fam == 7 and TerritoryBordersTerritoryOfTerrain(t, 0) == 0: return 5
    r = r0
    while r > r0 - size:
        for c in range(c0, size + c0):
            if c < 0 or r < 0 or c > 5 or r > 5: return 1
            a = t + 0x140 + (r * 6 + c) * 32
            if u32(a + 0x14) or u8(a + 3) & 0xf0: return 2
            if u16(a + 2) == 0xfff: return 3
        r -= 1
    return 0
@F(0x428eba)
def AutomaticBuildingSiteFind(t, ty):
    fam = i8(0x4979ab + ty * 40)
    if u8(t + 0x21) == 0: return -1
    if fam == 7 and TerritoryBordersTerritoryOfTerrain(t, 0) == 0: return -1
    if fam == 9 and BuildingOfFamilyFind(t, 9, 0) != -1: return -1
    last = -1
    for k in range(36):
        s = i32(0x478418 + k * 4)
        if BuildingPlacementCheck(t, ty, s) == 0:
            if BuildingFootprintCoversBonusSquare(t, ty, s) == 0: return s
            last = s
    return last
@F(0x428ad8)
def BuildingRecordTake():
    FH, UH = 0x4bf914, 0x4bf918; r = u32(FH)
    if u32(r + 0x10c) == 0: return 0
    w32(FH, u32(r + 0x10c)); w32(u32(FH) + 0x110, 0)
    if u32(UH): w32(r + 0x10c, u32(UH)); w32(u32(UH) + 0x110, r)
    else: w32(r + 0x10c, 0)
    w32(UH, r); return r
@F(0x4290eb)
def NewBuildingRecordFill(t, b, ty, s, labor):
    w8(b + 4, ty); w8(b + 5, u8(0x4979ab + ty * 40)); w16(b + 2, 4); w8(b + 7, s); w16(b + 8, u16(t + 0x1a)); w16(b + 0xa, 0)
    w16(b + 0x14, labor); ow = i8(t + 0x20)
    w16(b + 0xc, s8(CityCenterCountOfPlayer(ow) - 1) if ty == 33 and ow != -1 else 0)
    for o in (0x10, 0x12, 0x16): w16(b + o, 0)
    w8(b + 0x18, 0); fill(b + 0x19, 0, 5); fill(b + 0x1e, 0, 5); fill(b + 0x23, 0, 4); fill(b + 0x28, 0, 8); fill(b + 0x30, 0, 0x2c); fill(b + 0x5c, 0, 0xb0)
    if ow != -1: BuildingBarKindsSet(PL + ow * PLS, b)
    BuildingBarSharesReset(b)
    w8(b + 6, u8(0x4ed50e + ow * PLS) if ty in (1, 2, 3, 33, 22) else 0)
@F(0x4294c2)
def AutomaticBuildingPlace(t, ty):
    s = AutomaticBuildingSiteFind(t, ty)
    if s == -1: return 0
    b = BuildingRecordTake()
    if b == 0: return 0
    NewBuildingRecordFill(t, b, ty, s, 0)
    c = 0x571da6 + i8(t + 0x20) * 2
    w16(c, u16(c) + 1); w16(b, u16(c)); w16(b + 2, u16(b + 2) | 2)
    BuildingFootprintMark(t, b, s, i8(0x4979ad + ty * 40))
    IdleColonistsPutToWork(t, -1, b, 0, 0); SettlementRoadsRebuild(t); return b

# ---- missions ----
@F(0x451365)
def MissionPassResultsApply(pas):
    for k in range(560):
        u = UN + i32(0x4de8e8 + k * 4) * UNS
        if u8(u + 6) == 0: continue
        t = u32(u + 0x3c); m = i8(u + 0x25)
        if pas == 1:
            if m == 10:
                if u16(u + 0x2c): w16(u + 0x2c, 0); EventMessagePost(i8(u + 8), 24, u + 0xb, 0, 0, 0)
                w8(u + 0x25, 0)
            elif m in (6, 11) or 13 <= m <= 19: raise Unported('mission %d, first pass' % m)
        elif m == 8:
            if TerritoryBuildingSitesCount(t) == 0: continue
            if u8(t + 0x20) != u8(u + 8) and i8(t + 0x20) != -1: continue
            if u8(t + 0x20) != u8(u + 8): TerritoryOwnerChange(t, i8(u + 8))
            if BuildingOfFamilyFind(t, 13, 0) == -1:
                TerritoryShrineAndArtifactCheck(t); EventMessagePost(i8(u + 8), 22, t, 0, 0, 0); AutomaticBuildingPlace(t, 1)
            else: EventMessagePost(i8(u + 8), 23, t, 0, 0, 0)
            UnitDisband(u)
        elif m in (1, 2, 3, 4, 5, 7): raise Unported('mission %d, second pass' % m)

# ---- battles step, upkeep ----
@F(0x42fb6c)
def BattleRecordsAndPoolsClear():
    w32(0x4bfdb8, 0); fill(0x4bfdd4, 0, 0xb7c0); fill(0x4cb59c, 0, 0x4e20); fill(0x4d03c4, 0, 0xd00)
    w32(0x4cb594, 0); w32(0x4cb598, 0x347); w32(0x4d03bc, 0); w32(0x4d03c0, 0x3e7)
@F(0x42ef3b)
def UnitListNextByUnitNumber(u, after):
    best, bn = 0, -1
    while u:
        if after < u16(u) and (bn == -1 or bn > u16(u)): bn = u16(u); best = u
        u = u32(u + 0x54)
    return best
CLS = lambda u: i8(0x49854b + i8(u + 6) * 24)
MOVE = lambda u: i8(0x498551 + i8(u + 6) * 24)
@F(0x42f24a)
def InvadingColoniesKnockoutBattlesInRandomOrder(t):
    present = set(); u = u32(t + 0x7a)
    while u:
        if not UnitIsOnCovertMission(u) and CLS(u) != 9: present.add(i8(u + 8))
        u = u32(u + 0x54)
    if len(present) >= 2: raise Unported('knockout battles 0x42f24a')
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
    raise Unported('battle in territory %d' % i16(t + 0x1a))
@F(0x42f5ee)
def TerritoryBorderBattlesThenMainBattle(t):
    inv = UnitListNextByUnitNumber(u32(t + 0x7a), -1)
    while inv:
        n = u32(inv + 0x40)
        if n and n != t and not UnitIsOnCovertMission(inv) and CLS(inv) != 9:
            o = UnitListNextByUnitNumber(u32(n + 0x7a), -1)
            while o:
                if u8(inv + 8) != u8(o + 8) and not UnitIsOnCovertMission(o) and CLS(o) != 9 and u32(o + 0x40) == t: raise Unported('border battle 0x42ef7e')
                o = UnitListNextByUnitNumber(u32(n + 0x7a), u16(o))
        inv = UnitListNextByUnitNumber(u32(t + 0x7a), u16(inv))
    InvadingColoniesKnockoutBattlesInRandomOrder(t); TerritoryMainBattleSetUpAndRun(t)
@F(0x42fbd6)
def EndOfTurnBattlesStep():
    w32(0x478f44, 0); BattleRecordsAndPoolsClear(); w32(0x4bfdbc, u32(0x4ed500))
    for r in range(32): w16(0x4d03c4 + r * 0x68, RandomShort(0x47932e))
    for n in range(1, tcount() + 1):
        if u32(TE + n * TES + 0x7a): TerritoryBorderBattlesThenMainBattle(TE + n * TES)
@F(0x43fa10)
def UnitUpkeepPay():
    for p in range(7): w8(PL + p * PLS + 9, 0)
    UnitOrderListBuild()
    for k in range(560):
        u = UN + i32(0x4de8e8 + k * 4) * UNS
        if u8(u + 6):
            p = PL + i8(u + 8) * PLS; w32(p + 0xc, i32(p + 0xc) - i8(0x49854e + i8(u + 6) * 24))
            if i32(p + 0xc) < 0:
                w32(p + 0xc, 0)
                if u8(p + 9) == 0: EventMessagePost(i8(u + 8), 1, 0, 0, 0, 0); w8(p + 9, u8(p + 9) | 1)

# ---- step 7: territory refresh ----
@F(0x422521)
def TerritoryHasRoomForUnitType(t, ty): raise Unported('0x422521')
@F(0x4229fb)
def RouteSearchStep(t, cost, budget, mode, p, flag):
    w32(0x477a30, u32(0x477a30) + 1)
    if i32(0x477a30) > i32(0x4bf670): w32(0x4bf670, u32(0x477a30))
    if cost <= budget: w32(t + 0x1c, u32(t + 0x1c) | flag); w16(t + 0x662 + p * 2, cost)
    if t == u32(0x477a28): w32(0x477a2c, min(i32(0x477a2c), cost)); w32(0x477a30, u32(0x477a30) - 1); return
    if cost < i32(0x477a2c) and cost < budget:
        for row in range(7):
            bits = i16(t + 0x5c0 + row * 2); col = 0
            while bits and col < 16:
                if bits & 1:
                    n = TE + (row * 16 + col) * TES; ok = 0
                    if not u8(n + 0x1d) & 1:
                        if u8(n + 0x21) == 0:
                            if mode in (2, 3): ok = 1
                            elif mode == 5 and u8(t + 0x21) and i8(n + 0x20) == p and TerritoryHasRoomForUnitType(n, 22): ok = 1
                        elif u8(t + 0x21) == 0: ok = mode in (1, 3, 4, 5)
                        else: ok = mode != 2
                        if ok:
                            ow = i8(n + 0x20)
                            if mode == 3 or (ow == p and i8(t + 0x20) == p and (mode == 2 or (u8(n + 0x21) and u8(t + 0x21)))): nc = cost + 1
                            elif i8(t + 0x20) == p or t == u32(0x4bf66c): nc = cost + 2
                            elif ow == -1: nc = cost + 5
                            else: nc = cost + 25
                            if ow == p and mode == 1 and FinishedBuildingOfFamilyFind(n, 12, 0) != -1: nc = max(nc - 1, 0)
                            if nc <= budget and nc < i32(0x477a2c) and nc < i16(n + 0x662 + p * 2): RouteSearchStep(n, nc, budget, mode, p, flag)
                bits >>= 1; col += 1
    w32(0x477a30, u32(0x477a30) - 1)
@F(0x422f48)
def ReachableTerritoriesSearch(start, budget, mode, p, flag):
    FlagBitsOfAllTerritoriesClear(flag); RouteCostsOfPlayerSetAll(1000, p)
    w32(0x4bf66c, start); w32(0x477a28, 0); w32(0x477a2c, 10000)
    if budget: RouteSearchStep(start, 0, budget, mode, p, flag)
@F(0x423152)
def RefuelCoverageOfOnePointMark(t, p):
    reach = 5 if (1 << (p & 31)) & i16(0x498e8c) else 4
    ReachableTerritoriesSearch(t, reach, 3, p, (0x1000 << (p & 31)) & 0xffffffff)
    for n in range(1, tcount() + 1):
        g = TE + n * TES; c = i16(g + 0x662 + p * 2)
        if reach >= c:
            mark = 11 if reach == c else 10 if reach - c == 1 else 9
            w8(g + 0x6d + p, min(i8(g + 0x6d + p), mark))
@F(0x423210)
def RefuelCoverageOfAllPlayersRefresh():
    for n in range(1, tcount() + 1): fill(TE + n * TES + 0x6d, 12, 7)
    for n in range(1, tcount() + 1):
        t = TE + n * TES
        if i8(t + 0x20) != -1:
            for s in range(36):
                b = sq(t, s)
                if b and u16(b + 0x14) == 0 and i8(b + 5) in (12, 8): RefuelCoverageOfOnePointMark(t, i8(t + 0x20))
    for k in range(560):
        u = UN + k * UNS
        if i8(u + 6) == 14: RefuelCoverageOfOnePointMark(u32(u + 0x3c), i8(u + 8))
@F(0x423038)
def InvadersHoldOpenUnitOfOtherColony(t):
    u = u32(t + 0x7a)
    while u:
        if u8(u + 8) != u8(t + 0x20) and not UnitIsOnCovertMission(u): return 1
        u = u32(u + 0x54)
    return 0
@F(0x4230a7)
def ColonyHasGroundOrSeaUnitInTerritory(t, c):
    for h in (0x7a, 0x76):
        u = u32(t + h)
        while u:
            if c == i8(u + 8) and not UnitIsOnCovertMission(u) and MOVE(u) in (1, 2): return 1
            u = u32(u + 0x54)
    return 0
def out_of_fuel(t, u):   # class 3 and not (refuel mark <= unit type)
    return i8(u + 7) == 3 and not i8(t + 0x6d + i8(u + 8)) <= i8(u + 6)
@F(0x4232da)
def TerritoryCleanUpAfterBattle(t):
    D, I = t + 0x76, t + 0x7a; changed = 0
    if InvadersHoldOpenUnitOfOtherColony(t):
        u = u32(D)
        while u:
            nx = u32(u + 0x54)
            if UnitIsOnCovertMission(u): UnitListMoveUnit(u, t, D, I)
            else: UnitRemoveWithCargo(u)
            u = nx
    u = u32(I)
    while u:
        nx = u32(u + 0x54)
        if not UnitIsOnCovertMission(u) and out_of_fuel(t, u):
            EventMessagePost(i8(u + 8), 28, u + 0xb, t, 0, 0); UnitRemoveWithCargo(u)
        elif ColonyHasGroundOrSeaUnitInTerritory(t, i8(u + 8)) or u8(t + 0x20) == u8(u + 8):
            UnitListMoveUnit(u, t, I, D)
            if u8(t + 0x20) != u8(u + 8):
                TerritoryOwnerChange(t, i8(u + 8))
                if not changed: TerritoryShrineAndArtifactCheck(t); changed = 1
        u = nx
    u = u32(D)
    while u:
        nx = u32(u + 0x54); gone = False
        if i8(u + 7) == 3:
            if out_of_fuel(t, u): EventMessagePost(i8(u + 8), 28, u + 0xb, t, 0, 0); UnitRemoveWithCargo(u); gone = True
            elif not ColonyHasGroundOrSeaUnitInTerritory(t, i8(u + 8)) and (u16(t + 0x30) == 0 or u8(t + 0x20) != u8(u + 8)): UnitListMoveUnit(u, t, D, I)
        if not gone and UnitIsOnCovertMission(u) and u8(t + 0x20) != u8(u + 8) and not ColonyHasGroundOrSeaUnitInTerritory(t, i8(u + 8)):
            UnitListMoveUnit(u, t, D, I)
        u = nx
    for k in range(560):
        u = UN + k * UNS
        if i16(u + 0x2c) >= 100: UnitRemoveWithCargo(u); continue
        w16(u + 2, 1 if UnitIsOnCovertMission(u) else 0)
        w8(u + 0xa, u8(0x498540 + i8(u + 6) * 24 + 0x10))
        w32(u + 0x40, u32(u + 0x3c)); w32(u + 0x38, u32(u + 0x3c))
        if u16(u + 0x2c) and not UnitIsOnCovertMission(u): w8(u + 0x25, 10)
def stack_limit(t, owner, cat_of, limits, head, only):
    cnt = [0] * 4; u = u32(t + head)
    while u:
        if not only or i8(u + 8) == owner: cnt[cat_of(u)] += 1
        u = u32(u + 0x54)
    for c in range(4):
        while cnt[c] > i32(limits + c * 4):
            UnitOrderListBuild(); ch, cr = 0, 0
            for k in range(560):
                u = UN + i32(0x4de8e8 + k * 4) * UNS
                if u8(u + 6) == 0 or cat_of(u) != c or u32(u + 0x3c) != t or i8(u + 8) != owner: continue
                r = UnitRankFromExperience(i16(u + 0x28))
                if ch == 0 or r < cr or (r == cr and (i8(u + 6) < i8(ch + 6) or (u8(u + 6) == u8(ch + 6) and i16(u + 0x28) < i16(ch + 0x28)))): ch, cr = u, r
            if ch == 0: raise Unported('overstacking not fixed: endless loop in the original')
            cnt[c] -= 1; EventMessagePost(i8(ch + 8), 29, ch + 0xb, t, 0, 0); UnitRemoveWithCargo(ch)
@F(0x42351d)
def TerritoryUnitPlacementCheck(t):
    D, I = t + 0x76, t + 0x7a
    u = u32(I)
    while u:
        nx = u32(u + 0x54)
        if i8(u + 7) != 3 and not UnitIsOnCovertMission(u): dbg(0x477dd5); UnitRemoveWithCargo(u)
        u = nx
    u = u32(D)
    while u:
        nx = u32(u + 0x54)
        if u8(u + 8) != u8(t + 0x20):
            if UnitIsOnCovertMission(u): UnitListMoveUnit(u, t, D, I)
            else: dbg(0x477e18); UnitRemoveWithCargo(u)
        u = nx
    if u8(t + 0x21) == 0:
        stack_limit(t, i8(t + 0x20), SeaStackCategoryOfUnit, 0x498530, 0x76, False)
        u = u32(D)
        while u:
            nx = u32(u + 0x54)
            if MOVE(u) == 1 and u32(u + 0x48) and not any(u32(u32(u + 0x48) + 0x48 + k * 4) == u for k in range(3)): UnitRemoveWithCargo(u)
            u = nx
    else: stack_limit(t, i8(t + 0x20), LandStackCategoryOfUnit, 0x498520, 0x76, False)
    for c in range(7): stack_limit(t, c, LandStackCategoryOfUnit, 0x498520, 0x7a, True)
@F(0x441be5)
def InvaderListHasPlayerUnit(t, p):
    u = u32(t + 0x7a)
    while u:
        if i8(u + 8) == p: return 1
        u = u32(u + 0x54)
    return 0
@F(0x441c11)
def SeenLevelOfTerritoryForPlayer(t, p):
    lv = 1 if FinishedBuildingOfFamilyFind(t, 9, 0) != -1 else 0
    if i8(t + 0x20) == p or (u32(0x4d1d14) and p == i32(0x4dd920)): return 4
    if i16(0x498f54) & (1 << p) and not u8(0x571da0) & 1: lv = 2
    if InvaderListHasPlayerUnit(t, p) or u16(0x4b8884 + race_of(p) * 2): return 3
    for w in range(7):
        bits = i16(t + 0x5c0 + w * 2); b = 0
        while bits and b < 16:
            if bits & 1:
                n = TE + (w * 16 + b) * TES
                if u8(n + 0x7e) and not u8(n + 0x1d) & 1 and (i8(n + 0x20) == p or InvaderListHasPlayerUnit(n, p)): lv = 3; break
            b += 1; bits >>= 1
    return lv
@F(0x441d36)
def SeenLevelsOfAllTerritoriesRefresh():
    for n in range(tcount() + 1):
        for p in range(7): w8(TE + n * TES + 0x66 + p, SeenLevelOfTerritoryForPlayer(TE + n * TES, p))
@F(0x44dc78)
def TimeDilationBonusPay():
    for s in range(7):
        if u8(0x4ed50d + s * PLS) and (1 << s) & i16(0x49915c):
            for n in range(1, tcount() + 1):
                t = TE + n * TES
                if u8(t + 0x7e) and u8(t + 0x21) and u16(t + 0x30) and not u8(t + 0x1d) & 1 and i8(t + 0x20) == s:
                    for r in range(1, 11): w32(t + r * 4 + 0x3a, i32(t + r * 4 + 0x3a) + 100)
                w32(0x4ed518 + s * PLS, i32(0x4ed518 + s * PLS) + 500)
@F(0x441fd2)
def TerritoriesRefreshAtEndOfTurn(loading):
    RefuelCoverageOfAllPlayersRefresh()
    t = TE + TES
    for c in range(tcount() + 1):
        for k in range(36):
            s = t + 0x140 + k * 32; b = u32(s + 0x14); cp = 0
            if b:
                if i8(0x4979a4 + i8(b + 4) * 40 + 9) == 1: cp = b
            elif u8(s + 3) & 0x80: cp = u32(s + 0xb4)
            else: w8(s + 0x1a, 0); w8(s + 0x1d, 0)
            if cp: w8(s + 0x1a, u8(cp + 4)); w8(s + 0x19, u8(cp + 6)); w8(s + 0x1b, u8(cp + 0x14)); w8(s + 0x1d, u8(cp + 0x18))
            w8(s + 0x1c, u8(s + 0x10)); w16(s + 0x1e, u16(s + 2))
        HappyAndUnhappyColonistIcons(t, SCR + 0x40, SCR + 0x44); w8(t + 0x36, u32(SCR + 0x44))
        w32(t + 0x1c, u32(t + 0x1c) & ~0x40); w16(t + 0x38, u16(t + 0x30))
        if loading == 0:
            TerritoryCleanUpAfterBattle(t); TerritoryUnitPlacementCheck(t)
            if u16(t + 0x30) == 0 and u32(t + 0x76) == 0: TerritoryOwnerChange(t, -1)
        t += TES
    SeenLevelsOfAllTerritoriesRefresh(); WorldMapRoadsRebuild(); AllTerritoriesBarsRefresh()
    if loading == 0 and i32(0x4ed500) > 1: TimeDilationBonusPay()

# ---- victory ----
ColonyElimination = unported(0x4532b2, 'ColonyEliminationWithMessage')
@F(0x453109)
def VictoryTerritoryAndCityCenterCount():
    fill(0x57e854, 0, 0x1c); fill(0x4a7590, 0, 0x1c)
    for n in range(tcount() + 1):
        t = TE + n * TES
        if u8(t + 0x7e) and not u8(t + 0x1d) & 1 and i8(t + 0x20) != -1:
            a = 0x4a7590 + i8(t + 0x20) * 4; w32(a, u32(a) + 1)
            if FinishedBuildingOfFamilyFind(t, 9, 0) != -1: a = 0x57e854 + i8(t + 0x20) * 4; w32(a, u32(a) + 1)
@F(0x453338)
def VictoryCityCenterCheck():
    if u32(0x4dd918) or i32(0x47fb48) <= 1: return
    VictoryTerritoryAndCityCenterCount(); best = winners = alive = 0
    for c in range(7):
        n = i32(0x57e854 + c * 4)
        if n >= i32(0x57e870) and n >= best:
            if u16(0x57e874 + c * 2): winners += 1
            else: w16(0x57e874 + c * 2, 1)
            best = n
        else: w16(0x57e874 + c * 2, 0)
        if u8(0x4ed50d + c * PLS):
            if u32(0x4a7590 + c * 4): alive += 1
            else: ColonyElimination(c)
    if winners or alive == 1: raise Unported('victory')

# ---- start-of-turn steps ----
@F(0x448525)
def SkirineenDealLogClear():
    fill(0x574c5c, 0, 0x578)
    for k in range(175): w16(0x574c5c + k * 8, 0xffff)
@F(0x448560)
def SkirineenScandalRoll():
    for colony in range(7):
        for k in range(25):
            e = 0x574c5c + colony * 200 + k * 8
            if u16(e) == 0xffff: continue
            p = PL + i16(e) * PLS; kind = i16(e + 4)
            ch = q(s32(i16(0x4808b4 + kind * 4) * i16(0x4b8876 + i8(p + 2) * 2)), 100) + q(i16(e + 6), 20)
            if not 0 < i16(e + 2) <= i16(0x47fb68): continue
            t = TE + i16(e + 2) * TES
            if RandomBelowLimit(100) >= (ch & 0xffffffff): continue
            sv = min(4, i8(p + 0xa) + i16(0x4808b6 + kind * 4))
            here, other_loss, riot = (i16(0x4808c4 + o + sv * 6) for o in (0, 2, 4))
            w8(t + 0x27, u8(t + 0x27) - (RandomBelowLimit(here) + here)); w8(t + 0x27, max(0, i8(t + 0x27)))
            EventMessagePost(i16(e), 70, t, 0, 0, 0)
            if RandomBelowLimit(100) < (riot & 0xffffffff):
                killed = (RandomBelowLimit(i16(t + 0x30) + 3) & 0xffffffff) >> 2
                EventMessagePost(i8(t + 0x20), 62, t, killed, 0, 0); RiotEffectsOnTerritory(t, killed)
            if other_loss:
                for n in range(i16(0x47fb68) + 1):
                    o = TE + n * TES
                    if o != t and i8(o + 0x20) == i16(e):
                        w8(o + 0x27, u8(o + 0x27) - (RandomBelowLimit(other_loss) + other_loss)); TerritoryWorkersAssignAutomatically(o)
            TerritoryWorkersAssignAutomatically(t)
    SkirineenDealLogClear()
@F(0x448774)
def RandomEventTurnStep():
    SkirineenScandalRoll()
    if i32(0x4ed500) > 8 and u32(0x47fb50) and u32(0x499c20) == 0: raise Unported('random events from turn 9')
@F(0x44269b)
def StartOfTurnMessagesPost():
    for r in range(u32(0x4bfdb8)): raise Unported('battle reports')
    if u32(0x47fb78) == 0 and EventMessageLogHasMessageToShow() == 0: EventMessagePost(u32(0x4dd920), 0x45, 0, 0, 0, 0)
@F(0x443536)
def ShipmentLogMessagesPost():
    for k in range(i32(0x47ff74)):
        e = 0x5720ec + k * 20; rc = TE + i32(e + 4) * TES; b = SCR + 0x2000
        wr(b, ('%d %s' % (i32(e + 12), text(u32(0x4a111c + i32(e + 8) * 4)))).encode('cp1252') + b'\0')
        EventMessagePostWithLogValues(i8(rc + 0x20), 48, b, TE + i32(e) * TES, rc, i32(e + 16), i16(rc + 0x1a), (i32(e + 16) << 8) | i32(e + 8))
@F(0x442b34)
def ResearchBuildingPaidAndSwitchedOnExists():
    return 1 if any(i8(BL + n * BLS + 5) == 5 and u16(BL + n * BLS + 2) & 6 == 6 for n in range(1000)) else 0
@F(0x442b65)
def ResearchAutomaticChoice():
    p = u32(0x47fa78)
    if u8(p + 0x3a) or ResearchBuildingPaidAndSwitchedOnExists():
        if (1 << (u32(0x4dd920) & 31)) & i16(0x498be4 + i8(p + 0x3a) * 40): w8(0x4ed546 + u32(0x4dd920) * PLS, ResearchAutomaticPick(p, 0))
@F(0x442929)
def HomeTerritoryLostSurrenderPrompt():
    p = u32(0x47fa78)
    if u8(p + 1) and u16(p + 6) != 0xffff and i8(0x4f243e + i16(p + 6) * TES) != i32(0x4dd920): raise Unported('surrender prompt')
@F(0x4428d6)
def HomeTerritoryForgetWhenOwnedByOthers():
    for p in range(7):
        a = PL + p * PLS
        if u8(a + 1) and u16(a + 6) != 0xffff and p != i8(0x4f243e + i16(a + 6) * TES): w16(a + 6, 0xffff)
@F(0x42f361)
def TerritorySquaresBuildingTypeAndRaceRefresh(t):
    for k in range(36):
        s = t + 0x140 + k * 32; b = u32(s + 0x14)
        if b:
            if i8(0x4979ad + i8(b + 4) * 40) == 1: w8(s + 0x18, u8(b + 4)); w8(s + 0x19, u8(b + 6))
        elif u8(s + 3) & 0x80: a = u32(s + 0xb4); w8(s + 0x18, u8(a + 4)); w8(s + 0x19, u8(a + 6))
        else: w8(s + 0x18, 0)

@F(0x43ff99)
def DefectionTargetTerritory(t):
    best, bc = 0, 1000; ow = i8(t + 0x20)
    if ow != -1:
        mask = 0x1000 << (ow & 31); ReachableTerritoriesSearch(t, 500, 3, ow, mask)
        for n in range(1, tcount() + 1):
            c = TE + n * TES
            if i8(c + 0x20) not in (ow, -1) and u8(c + 0x7e) and not u8(c + 0x1d) & 1 and mask & u32(c + 0x1c) and i16(c + 0x662 + ow * 2) < bc:
                bc = i16(c + 0x662 + ow * 2); best = c
    return best
@F(0x450fc8)
def TechnologyToStealPick(thief, victim):
    k = start = RandomBelowLimit(36)
    while True:
        v = i16(0x498be4 + k * 40)
        if v & (1 << (victim & 31)) and not v & (1 << (thief & 31)): return k
        k = (k + 1) % 36
        if k == start: return 0
econ.DefectionTargetTerritory = DefectionTargetTerritory; econ.TechnologyToStealPick = TechnologyToStealPick
econ.EventMessagePost = EventMessagePost; econ.EventMessagePostWithLogValues = EventMessagePostWithLogValues
econ.SettlementRoadsRebuild = SettlementRoadsRebuild; econ.UnitQueueBuildUnits = UnitQueueBuildUnits

def resolve_turn():
    """The calls from 0x443357 to 0x4433ee of 0x442dd1 (F23.2), then the turn number."""
    fill(0x4b53c8, 0, 0x1c)           # 0x4155a0
    w32(0x4bf68c, 0); MessageLogClear()
    UnitAndBuildingOrderListsBuild()
    MissionPassResultsApply(1); EconomyStepOfTurn(); EndOfTurnBattlesStep(); UnitUpkeepPay()
    AllTerritoriesBarsRefresh(); MissionPassResultsApply(2); TerritoriesRefreshAtEndOfTurn(0); VictoryCityCenterCheck()
    w32(0x4ed500, u32(0x4ed500) + 1)
def start_of_turn():
    """0x4431aa to 0x443265 (steps 0.1 to 0.8 and 1)."""
    RandomEventTurnStep()
    if i32(0x4ed500) > 1: StartOfTurnMessagesPost()
    ShipmentLogMessagesPost(); EventLogSortByPriority()
    ResearchAutomaticChoice(); HomeTerritoryLostSurrenderPrompt(); HomeTerritoryForgetWhenOwnedByOthers()
    AllTerritoriesBarsRefresh()

# ---- after step 1 of the next turn, up to the moment the human can save (0x4362ca, without the computer colonies' orders) ----
UnitMoveTowardDestination = unported(0x412293, 'UnitMoveTowardDestination')
@F(0x4345df)
def HumanUnitsMoveTowardDestinations():
    UnitOrderListBuild()
    for k in range(560):
        u = UN + i32(0x4de8e8 + k * 4) * UNS
        if u8(u + 6) and u32(u + 0x44) and u32(u + 0x3c) != u32(u + 0x44) and i8(0x4ed50d + i8(u + 8) * PLS) < 3: UnitMoveTowardDestination(u, u32(u + 0x44), 0)
        if u32(u + 0x3c) == u32(u + 0x44): w32(u + 0x44, 0)
@F(0x43f9c8)
def UnitUpkeepOfPlayer(p):
    UnitOrderListBuild(); n = 0
    for k in range(560):
        u = UN + i32(0x4de8e8 + k * 4) * UNS
        if i8(u + 8) == p: n += i8(0x49854e + i8(u + 6) * 24)
    return n
@F(0x43f2f2)
def WantedLevelsAddMissingSiteMaterials(t):
    pr = SCR + 0x400
    for k in range(36):
        b = sq(t, k)
        if b and not u8(b + 2) & 2 and u8(b + 2) & 4:
            if i8(b + 4) == 33: PriceOfCityCenterByNumber(b, pr)
            else: PriceOfBuildingType(PL + i8(t + 0x20) * PLS, i8(b + 4), i8(t + 0x21), pr)
            for r in range(1, 11):
                have = MetalValueOfResourceAmounts(b + 0x30) if r == 4 else u16(b + 0x30 + r * 4)
                w32(t + 0x670 + r * 4, i32(t + 0x670 + r * 4) + s16(u16(pr + 4 + r * 4) - have))
@F(0x44dd4f)
def TechnologyResearchTurnsToComplete(p, k):
    left = TechnologyResearchCost(p, 0x498be4 + k * 40) - i16(0x498bea + k * 40 + i8(p) * 2); pts = i16(p + 0x3c)
    if left == 0: return -1
    if pts == 0: return 0
    n = 1 if pts >= left else q(left, pts)
    if left > s32(pts * n): n += 1
    return n
@F(0x43f3b8)
def ColonySummaryAddTerritory(t, s):
    o = PL + i32(0x4dd920) * PLS
    if i8(t + 0x20) != -1: o = PL + i8(t + 0x20) * PLS
    def add(a, v): w32(s + a, i32(s + a) + v)
    fill(t + 0x670, 0, 0x2c); fill(t + 0x69c, 0, 0x2c)
    add(0, 1); add(4, i16(t + 0x30)); add(0xc, TaxOfTerritory(o, t)); add(0x50, -FoodNeedOfTerritory(t)); add(0x54, -EnergyNeedOfTerritory(t))
    TerritoryProductionBarsApply(t, 0, 1); TerritoryProductionBarsApply(t, 0, 2); WantedLevelsAddMissingSiteMaterials(t)
    add(0x20, i16(t + 0x2a)); add(0x10, i16(t + 0x2e))
    for r in range(1, 11):
        add(0x20 + r * 4, i32(t + 0x3a + r * 4)); add(0x4c + r * 4, i32(t + 0x69c + r * 4)); add(0x4c + r * 4, -i32(t + 0x670 + r * 4))
        if u8(t + 0x21) and u16(t + 0x30) and (1 << (u8(t + 0x20) & 31)) & i16(0x49915c): add(0x4c + r * 4, 100)
@F(0x43f4b5)
def ColonySummaryBuild(s, p):
    P = PL + p * PLS; fill(s, 0, 0x78)
    w32(s + 0x20, i32(P + 0xc) - UnitUpkeepOfPlayer(p) + (500 if (1 << p) & i16(0x49915c) else 0))
    t = TE
    for n in range(1, tcount() + 1):
        if not u8(t + 0x1d) & 1 and i8(t + 0x20) == p: ColonySummaryAddTerritory(t, s)
        t += TES
    w32(s + 8, i8(P + 0xb)); w16(P + 0x3c, u16(s + 0x10)); w32(s + 0x14, i8(P + 0x3a)); w32(s + 0x1c, TechnologyResearchTurnsToComplete(P, i8(P + 0x3a)))
def orders_phase_begin():
    for p in range(7): w8(PL + p * PLS + 8, 0)                       # 0x4424e5, called at 0x4431d3
    HumanUnitsMoveTowardDestinations()                               # 0x4362ca
    ColonySummaryBuild(SCR + 0x3000, i32(0x4dd920))                  # 0x4242c8 / 0x4247b3: the stats bar is drawn
    for p in range(i32(0x47fb48)):
        if i8(PL + p * PLS + 1) >= 3: w8(PL + p * PLS + 8, 1)        # 0x4464b1 after each computer colony's orders (the orders themselves: not ported)
