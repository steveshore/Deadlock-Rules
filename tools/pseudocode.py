"""Pseudocode index tool for the Deadlock rewrite (rewrite\\pseudocode).

Design: rewrite\\pseudocode\\DESIGN.md (session 116, decision A1: the decoder is Capstone);
conventions of the routine files: rewrite\\pseudocode\\README.md.

--scan      decodes every routine of the tracker's Function rows from DEADLOCK.exe itself
            (recursive: from the start, following every branch inside the routine; switch
            jump tables read with their bounds), writes routines.tsv's generated columns,
            keeps its hand-written columns and refreshes the fact table of every routine file
            and its `# to do` marks (DESIGN.md section 9).
            Reports code bytes in no routine or in two. With --asm code.asm it also compares
            the scan with objdump's linear listing (direct call targets, instruction starts).
--new A N   names routine A N (Name cell, names.lock) and writes its file with the fact table,
            the plain-words headings and the instruction list as the pseudocode scaffold.
--draft A.. replaces the asm scaffold of named 'to do' routines with draft lines and fills their
            empty Arguments, Reads, Writes and Random cells with draft cells (DESIGN.md section 6);
            never touches a body with hand-written lines or a hand-written cell.
--check     the checks of DESIGN.md section 3 against a fresh scan, without writing anything;
            --final also counts every routine still 'to do' as a difference. A `draft` line or a
            `draft: ` cell in a written routine is a difference. Only the test ids written in a
            Tests cell are checked (each must name an existing vector file under rewrite\\tests);
            an empty Tests cell is no difference (Steve, 2026-12-16).

Run (cd rewrite\\tools):
  python -I -X utf8 pseudocode.py --scan|--check|--new ADDR NAME|--draft ADDR... [--to DIR]|--apply DIR --exe DEADLOCK.exe
      --inventory inventory.tsv --spec spec.txt --ui ui.txt --spec-index spec_index.tsv
      --tracker-rev 245 --out ..\\pseudocode\\routines.tsv [--asm code.asm]
      [--plan ..\\docs\\plan.json] [--data ..\\data] [--docs ..\\docs]
Needs the Python package capstone (5.0.9); --check also imports docs.py (rule ids).
Exit 1 on any difference.
"""
import argparse
import csv
import hashlib
import json
import os
import re
import struct
import sys
from typing import NamedTuple

import capstone
from capstone import x86

EXE_SHA = 'c60867df'          # first hex digits of DEADLOCK.exe v1.31 (GOG)
STATUSES = ('to do', 'written', 'drafted', 'library', 'C runtime', 'not needed')
TO_WRITE = ('to do', 'written', 'drafted')
DONE = ('written', 'drafted')          # statuses with a routine file
DRAFTED_SYSTEMS = ('0', '13', '14', '15')   # DESIGN.md section 7.1
COLUMNS = ['Address', 'Name', 'Range', 'System', 'File', 'Status', 'Build order', 'Tracker',
           'Rules', 'Arguments', 'Returns', 'Reads', 'Writes', 'Random', 'Calls', 'Called by',
           'Data', 'Tests']
GEN = {'Address', 'Range', 'System', 'File', 'Build order', 'Tracker', 'Calls', 'Called by'}
HAND = {'Name', 'Status', 'Arguments', 'Returns', 'Reads', 'Writes', 'Random', 'Data', 'Tests'}
# Rules is both: generated ids, then hand-added ids after ' + '.


# ---------------------------------------------------------------- the exe

class PE:
    def __init__(self, path):
        self.data = open(path, 'rb').read()
        self.sha = hashlib.sha256(self.data).hexdigest()
        d = self.data
        pe = struct.unpack_from('<I', d, 0x3c)[0]
        nsec = struct.unpack_from('<H', d, pe + 6)[0]
        opt = pe + 24
        self.base = struct.unpack_from('<I', d, opt + 28)[0]
        self.entry = self.base + struct.unpack_from('<I', d, opt + 16)[0]   # AddressOfEntryPoint
        sh = opt + struct.unpack_from('<H', d, pe + 20)[0]
        self.sections = []
        for i in range(nsec):
            o = sh + 40 * i
            name = d[o:o + 8].rstrip(b'\0').decode('ascii')
            vsize, va, rsize, raw = struct.unpack_from('<IIII', d, o + 8)
            self.sections.append((name, self.base + va, vsize, raw, rsize))
        self.dirs = [struct.unpack_from('<II', d, opt + 96 + 8 * k) for k in range(16)]
        code = [s for s in self.sections if s[0] == 'CODE'][0]
        self.code_lo = code[1]
        self.code_hi = code[1] + min(code[2], code[4])     # end of the bytes in the file
        self.relocs = self._relocs()
        self.imports = self._imports()
        self.exports = self._exports()

    def off(self, va):
        for name, sva, vsize, raw, rsize in self.sections:
            if sva <= va < sva + rsize:
                return raw + va - sva
        return None

    def bytes(self, va, n):
        o = self.off(va)
        return self.data[o:o + n]

    def dword(self, va):
        return struct.unpack('<I', self.bytes(va, 4))[0]

    def section_of(self, va):
        for s in self.sections:
            if s[1] <= va < s[1] + max(s[2], s[4]):
                return s[0]
        return None

    def _relocs(self):
        rva, size = self.dirs[5]
        o, end = self.off(self.base + rva), self.off(self.base + rva) + size
        out = set()
        d = self.data
        while o < end:
            page, bsize = struct.unpack_from('<II', d, o)
            if bsize < 8:
                break
            for k in range((bsize - 8) // 2):
                e = struct.unpack_from('<H', d, o + 8 + 2 * k)[0]
                if e >> 12 == 3:                     # IMAGE_REL_BASED_HIGHLOW
                    out.add(self.base + page + (e & 0xfff))
                elif e >> 12 != 0:
                    raise SystemExit('reloc type %d not handled' % (e >> 12))
            o += bsize
        return out

    def _cstr(self, va):
        o = self.off(va)
        return self.data[o:self.data.index(b'\0', o)].decode('ascii')

    def _imports(self):
        """IAT slot address -> 'DLL.function' (DLL name without .dll, upper case)."""
        rva, size = self.dirs[1]
        out = {}
        o = self.off(self.base + rva)
        while True:
            ilt, _, _, name, iat = struct.unpack_from('<IIIII', self.data, o)
            if name == 0:
                break
            dll = self._cstr(self.base + name).upper()
            dll = dll[:-4] if dll.endswith('.DLL') else dll
            k = 0
            src = ilt or iat
            while True:
                ent = self.dword(self.base + src + 4 * k)
                if ent == 0:
                    break
                fn = ('#%d' % (ent & 0xffff)) if ent & 0x80000000 else self._cstr(self.base + ent + 2)
                out[self.base + iat + 4 * k] = dll + '.' + fn
                k += 1
            o += 20
        return out

    def _exports(self):
        """routine address -> [export names]."""
        rva, size = self.dirs[0]
        out = {}
        if not rva:
            return out
        b = self.base
        d = self.bytes(b + rva, 40)
        nfun, nnames, afun, anames, aord = struct.unpack_from('<IIIII', d, 20)
        for k in range(nnames):
            nm = self._cstr(b + self.dword(b + anames + 4 * k))
            ordi = struct.unpack('<H', self.bytes(b + aord + 2 * k, 2))[0]
            out.setdefault(b + self.dword(b + afun + 4 * ordi), []).append(nm)
        return out


# ---------------------------------------------------------------- inventory

def load_inventory(path):
    with open(path, encoding='utf8', newline='') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        head = next(r)
        rows = []
        for rec in r:
            rec += [''] * (len(head) - len(rec))
            rows.append(dict(zip(head, rec)))
    return rows


def ref_tokens(ref):
    return [t.strip() for t in re.split(r'[;,]', ref) if t.strip()]


# ---------------------------------------------------------------- the scan

class Routine:
    def __init__(self, start):
        self.start = start
        self.insns = {}          # addr -> (size, mnemonic, op_str)
        self.tables = []         # (addr, size, kind) jump tables and their index bytes
        self.calls = []          # (site, kind, target) kind: call|jmp|import|indirect
        self.refs = []           # (site, value) absolute addresses in instructions (relocated)
        self.notes = []          # anything the scan could not read plainly
        self.switch_index = {}   # jump table -> (index byte table, entries): case k uses entry index[k]
        self.end = start

    def spans(self):
        out = [(a, a + s[0]) for a, s in self.insns.items()]
        out += [(a, a + n) for a, n, k in self.tables]
        return out


def scan_routine(pe, md, start, starts, entries=()):
    r = Routine(start)
    r.entries = sorted(entries)      # pointer targets inside the routine (P2, session 117)
    work = [start] + list(entries)
    while work:
        a = work.pop()
        while True:
            if a in r.insns:
                break
            if a != start and a in starts:
                r.calls.append((a, 'fall', a))       # runs on into another routine
                break
            if not (pe.code_lo <= a < pe.code_hi):
                r.notes.append('branch out of code 0x%x' % a)
                break
            if any(t <= a < t + n for t, n, k in r.tables):
                r.notes.append('branch into table 0x%x' % a)
                break
            ins = next(md.disasm(pe.bytes(a, 16), a, 1), None)
            if ins is None:
                r.notes.append('undecodable 0x%x' % a)
                break
            r.insns[a] = (ins.size, ins.mnemonic, ins.op_str)
            for k in range(ins.size - 3):
                if a + k in pe.relocs:
                    r.refs.append((a, pe.dword(a + k)))
            nxt = a + ins.size
            grp = set(ins.groups)
            m = ins.mnemonic
            if capstone.CS_GRP_RET in grp or capstone.CS_GRP_IRET in grp or m in ('hlt', 'ud2'):
                break
            if capstone.CS_GRP_CALL in grp:
                op = ins.operands[0]
                if op.type == x86.X86_OP_IMM:
                    r.calls.append((a, 'call', op.imm))
                elif op.type == x86.X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0 \
                        and op.mem.disp in pe.imports:
                    r.calls.append((a, 'import', pe.imports[op.mem.disp]))
                else:
                    r.calls.append((a, 'indirect', None))
                a = nxt
                continue
            if capstone.CS_GRP_JUMP in grp:
                op = ins.operands[0]
                if m == 'jmp':
                    if op.type == x86.X86_OP_IMM:
                        t = op.imm
                        if t != start and t in starts:
                            r.calls.append((a, 'jmp', t))
                        else:
                            work.append(t)
                    elif op.type == x86.X86_OP_MEM and op.mem.base == 0 and op.mem.index == 0 \
                            and op.mem.disp in pe.imports:
                        r.calls.append((a, 'import', pe.imports[op.mem.disp]))
                    elif op.type == x86.X86_OP_MEM and op.mem.index != 0 and op.mem.scale == 4 \
                            and op.mem.base == 0:
                        for t in switch_table(pe, md, r, a, ins):
                            if t != start and t in starts:
                                r.notes.append('switch case is a routine start 0x%x' % t)
                            work.append(t)
                    else:
                        r.calls.append((a, 'indirect', None))
                    break
                # conditional jump, jecxz, loop
                work.append(op.imm)
                a = nxt
                continue
            a = nxt
    ends = [e for s, e in r.spans()]
    r.end = max(ends)
    return r


def prev_insns(r, a, n):
    """Up to n instructions decoded right before a (by address, adjacent)."""
    out = []
    keys = sorted(k for k in r.insns if k < a)
    for k in reversed(keys):
        if k + r.insns[k][0] != (out[-1][0] if out else a):
            break
        out.append((k,) + r.insns[k])
        if len(out) == n:
            break
    return out


def switch_table(pe, md, r, site, ins):
    """Targets of jmp [reg*4+table]; the table (and a byte index table) join the routine."""
    op = ins.operands[0]
    table = op.mem.disp & 0xffffffff
    idx = ins.reg_name(op.mem.index)
    prev = prev_insns(r, site, 4)
    bound = None
    byte_tab = None
    for k, size, mn, ops in prev:
        mb = re.match(r'(\w+), byte ptr \[(\w+) \+ (0x[0-9a-f]+)\]$', ops)
        if mn in ('mov', 'movzx') and mb and byte_tab is None and bound is None:
            byte_tab = int(mb.group(3), 16)
            idx = mb.group(2)
            continue
        mc = re.match(r'(\w+), (0x[0-9a-f]+|\d+)$', ops)
        if mn == 'cmp' and mc and mc.group(1) == idx:
            bound = int(mc.group(2), 0)
            break
    if bound is None:
        # no bound before the jump: count relocated code pointers
        n = 0
        while table + 4 * n in pe.relocs and pe.code_lo <= pe.dword(table + 4 * n) < pe.code_hi:
            n += 1
        r.notes.append('switch 0x%x: no bound, %d entries by relocations' % (site, n))
        count = n
    elif byte_tab is not None:
        idxb = pe.bytes(byte_tab, bound + 1)
        r.tables.append((byte_tab, bound + 1, 'index'))
        r.switch_index[table] = (byte_tab, bound + 1)
        count = max(idxb) + 1
    else:
        count = bound + 1
    for k in range(count):
        if table + 4 * k not in pe.relocs:
            r.notes.append('switch 0x%x: entry %d not relocated' % (site, k))
    r.tables.append((table, 4 * count, 'jump'))
    return [pe.dword(table + 4 * k) for k in range(count)]


PAD = {0x00, 0x90, 0xcc}
# Bytes two routines both run (P1, session 117): GOG's no-CD patch put code into the removed CD
# check of 0x440730; that routine's own je 0x440865 (0x440764, 0x440775) lands in the last two
# bytes of the patch's jmp 0x4411b6 (0x440862), which 0x441073 runs.
SHARED = {0x440865: (0x440730, 0x441073), 0x440866: (0x440730, 0x441073)}


def scan_all(pe, starts):
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    rs = {s: scan_routine(pe, md, s, starts) for s in sorted(starts)}
    set_pieces(pe, rs)
    # a pointer into bytes of a main piece that the routine does not run is a further entry
    targets = {pe.dword(va) for va in pe.relocs}
    for s, r in rs.items():
        used = {a for lo, hi in r.spans() for a in range(lo, hi)}
        ent = [v for v in targets if r.pieces[0][0] < v < r.pieces[0][1] and v not in used
               and not (hasattr(r, 'data_tail') and r.data_tail[0] <= v < r.data_tail[1])]
        if ent:
            rs[s] = scan_routine(pe, md, s, starts, ent)
    set_pieces(pe, rs)
    # bytes of a main piece that another routine runs as an outside piece belong to that one
    taken = {}
    for s, r in rs.items():
        for lo, hi in r.pieces[1:]:
            for a in range(lo, hi):
                taken[a] = s
    for s, r in rs.items():
        lo, hi = r.pieces[0]
        keep = [a for a in range(lo, hi) if a not in taken or SHARED.get(a) == tuple(sorted((s, taken[a])))]
        if len(keep) != hi - lo:
            r.pieces = [list(x) for x in runs(keep)] + r.pieces[1:]
    return rs


def merge(spans):
    out = []
    for lo, hi in sorted(spans):
        if out and lo <= out[-1][1]:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def set_pieces(pe, rs):
    """P1 (session 117): a routine's Range is its main piece (start to the end of what it runs
    inside its slot, the slot ending at the next start) and then every piece it runs outside
    its slot (patch code, shared code). Data right after the main piece that the routine refers
    to joins the main piece."""
    order = sorted(rs)
    for i, s in enumerate(order):
        r = rs[s]
        slot = order[i + 1] if i + 1 < len(order) else pe.code_hi
        inside = [(lo, hi) for lo, hi in r.spans() if s <= lo < slot]
        outside = [(lo, hi) for lo, hi in r.spans() if not (s <= lo < slot)]
        end = max(hi for lo, hi in inside)
        # data after the main piece, up to the slot end, referred to by the routine
        refs = {v for x, v in r.refs}
        k = end
        while k < slot and pe.bytes(k, 1)[0] in PAD:
            k += 1
        if k < slot and any(k <= v < slot for v in refs):
            e2 = slot
            while e2 > k and pe.bytes(e2 - 1, 1)[0] in PAD:
                e2 -= 1
            r.data_tail = (end, e2)
            end = e2
        r.pieces = [[s, end]] + merge(outside)
        r.end = end
        r.slot = slot


def range_cell(pe, r):
    h = hashlib.sha256(b''.join(pe.bytes(lo, hi - lo) for lo, hi in r.pieces)).hexdigest()
    return ' + '.join('0x%x-0x%x %d' % (lo, hi, hi - lo) for lo, hi in r.pieces) + ' sha256:' + h


# ---------------------------------------------------------------- columns

def build_order(routines, status):
    """1 + the highest callee's order; routines in a circle share a number."""
    nodes = sorted(routines)
    edges = {}
    for s in nodes:
        edges[s] = sorted({t for site, k, t in routines[s].calls
                           if k in ('call', 'jmp', 'fall') and t in routines and t != s
                           and status.get(t, 'to do') in TO_WRITE})
    # Tarjan, iterative
    index, low, onstack, stack, comp = {}, {}, set(), [], {}
    n = [0]
    ncomp = [0]
    for v0 in nodes:
        if v0 in index:
            continue
        it = [(v0, iter(edges[v0]))]
        index[v0] = low[v0] = n[0]; n[0] += 1
        stack.append(v0); onstack.add(v0)
        while it:
            v, ch = it[-1]
            w = next(ch, None)
            if w is not None:
                if w not in index:
                    index[w] = low[w] = n[0]; n[0] += 1
                    stack.append(w); onstack.add(w)
                    it.append((w, iter(edges[w])))
                elif w in onstack:
                    low[v] = min(low[v], index[w])
                continue
            it.pop()
            if it:
                low[it[-1][0]] = min(low[it[-1][0]], low[v])
            if low[v] == index[v]:
                while True:
                    w = stack.pop(); onstack.discard(w)
                    comp[w] = ncomp[0]
                    if w == v:
                        break
                ncomp[0] += 1
    # Tarjan numbers components callees first
    members = {}
    for v, c in comp.items():
        members.setdefault(c, []).append(v)
    order = {}
    for c in range(ncomp[0]):
        o = 0
        for v in members[c]:
            for w in edges[v]:
                if comp[w] != c:
                    o = max(o, order[comp[w]] + 1)
        order[c] = o
    return {v: order[comp[v]] for v in nodes}


def gen_columns(pe, routines, inv, old, sysdirs):
    fun = {int(r['address'], 16): r for r in inv if r['layer'] == '7 Functions'}
    status = {s: (old.get(s, {}).get('Status') or 'to do') for s in routines}
    order = build_order(routines, status)
    owner = {}
    for s, r in routines.items():
        for a in r.insns:
            owner[a] = s
    # callers
    callers = {s: [] for s in routines}
    for s, r in routines.items():
        for site, k, t in r.calls:
            if k in ('call', 'jmp', 'fall') and t in callers and s not in callers[t]:
                callers[t].append(s)
    ptrs = {s: [] for s in routines}
    code_ptr = {s: [] for s in routines}
    # further entries (P2): a pointer to one is listed under its routine with the entry it names
    entry_of = {e: s for s, r in routines.items() for e in r.entries}
    ent_ptr = {s: [] for s in routines}
    jump_targets = {(site, t) for r in routines.values() for site, k, t in r.calls if k in ('call', 'jmp')}
    for va in sorted(pe.relocs):
        v = pe.dword(va)
        if v not in routines and v not in entry_of:
            continue
        if pe.code_lo <= va < pe.code_hi:
            site = None
            for back in range(0, 12):
                if va - back in owner:
                    site = va - back
                    break
            if site is None:          # a jump table entry or a word outside every routine
                continue
            if (site, v) in jump_targets:
                continue
            if v in entry_of:
                c = 'ptr in 0x%x entry 0x%x' % (owner[site], v)
                if c not in ent_ptr[entry_of[v]]:
                    ent_ptr[entry_of[v]].append(c)
                continue
            if owner[site] not in code_ptr[v]:
                code_ptr[v].append(owner[site])
        elif v in entry_of:
            ent_ptr[entry_of[v]].append('ptr@0x%x entry 0x%x' % (va, v))
        else:
            ptrs[v].append(va)
    # rows of other layers in each range
    others = []
    for row in inv:
        if row['layer'] == '7 Functions':
            continue
        for a in re.findall(r'0x[0-9a-f]+', row['address'].lower()):
            others.append((int(a, 16), int(row['row'])))
    out = {}
    for s, r in routines.items():
        o = old.get(s, {})
        frow = fun[s]
        rows = [int(frow['row'])] + sorted({rw for a, rw in others if s <= a < r.end})
        byrow = {int(x['row']): x for x in inv}
        toks = []
        for rw in rows:
            for t in ref_tokens(byrow[rw]['specref']):
                if t not in toks:
                    toks.append(t)
        hand_rules = o.get('Rules', '').split(' + ', 1)[1] if ' + ' in o.get('Rules', '') else ''
        rules = '; '.join(toks) + ((' + ' + hand_rules) if hand_rules else '')
        calls = []
        for site, k, t in sorted(r.calls):
            if k == 'call':
                c = '0x%x' % t
                nm = old.get(t, {}).get('Name', '')
                c += (' ' + nm) if nm else ''
            elif k in ('jmp', 'fall'):
                nm = old.get(t, {}).get('Name', '')
                c = '%s 0x%x' % (k, t) + ((' ' + nm) if nm else '')
            elif k == 'import':
                c = t
            else:
                c = 'indirect@0x%x' % site
            if c not in calls:
                calls.append(c)
        cb = []
        for c in sorted(callers[s]):
            nm = old.get(c, {}).get('Name', '')
            cb.append('0x%x' % c + ((' ' + nm) if nm else ''))
        cb += ['ptr@0x%x' % p for p in ptrs[s]]
        cb += ['ptr in 0x%x' % p for p in sorted(code_ptr[s])]
        cb += ent_ptr[s]
        cb += ['export %s' % e for e in pe.exports.get(s, [])]
        if s == pe.entry:
            cb.append('entry point')
        sysno = frow['system']
        name = o.get('Name', '')
        st = status[s]
        fl = ('%s/0x%x_%s.md' % (sysdirs[sysno], s, name)) if name and st in DONE else ''
        rng = range_cell(pe, r)
        row = {c: o.get(c, '') for c in COLUMNS}
        row.update({'Address': '0x%x' % s, 'Range': rng, 'System': sysno, 'File': fl,
                    'Status': st, 'Build order': str(order[s]),
                    'Tracker': ';'.join(map(str, rows)), 'Rules': rules,
                    'Calls': '; '.join(calls) if calls else 'none',
                    'Called by': '; '.join(cb) if cb else 'none found'})
        out[s] = row
    return out


# ---------------------------------------------------------------- routines.tsv

def read_tsv(path):
    old = {}
    if not os.path.exists(path):
        return old
    with open(path, encoding='utf8', newline='') as f:
        lines = [ln.rstrip('\n') for ln in f if not ln.startswith('#')]
    head = lines[0].split('\t')
    if head != COLUMNS:
        raise SystemExit('routines.tsv: columns differ from the design')
    for ln in lines[1:]:
        p = ln.split('\t')
        old[int(p[0], 16)] = dict(zip(COLUMNS, p))
    return old


def write_tsv(path, rows, pe, revs):
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write('# Routines of DEADLOCK.exe v1.31 (GOG), sha256:%s\n' % pe.sha)
        f.write('# Spec rev %s, UI doc rev %s, tracker rev %s. Made by rewrite/tools/pseudocode.py --scan;'
                ' design: rewrite/pseudocode/DESIGN.md\n' % revs)
        f.write('# Generated columns (never typed): %s. Hand-written: %s. Rules: generated ids,'
                ' hand-added ids after " + ".\n' % (', '.join(c for c in COLUMNS if c in GEN),
                                                    ', '.join(c for c in COLUMNS if c in HAND)))
        f.write('\t'.join(COLUMNS) + '\n')
        for s in sorted(rows):
            f.write('\t'.join(rows[s][c] for c in COLUMNS) + '\n')


# ---------------------------------------------------------------- checks

def coverage(pe, routines):
    """Code bytes in no routine and in two routines (as address runs)."""
    owner = {}
    two = []
    for s, r in routines.items():
        for lo, hi in r.pieces:
            for a in range(lo, hi):
                if a in owner and owner[a] != s and SHARED.get(a) != tuple(sorted((owner[a], s))):
                    two.append((a, owner[a], s))
                owner.setdefault(a, s)
    none = [a for a in range(pe.code_lo, pe.code_hi) if a not in owner]
    return none, two, owner


def runs(addrs):
    out = []
    for a in sorted(addrs):
        if out and out[-1][1] == a:
            out[-1][1] = a + 1
        else:
            out.append([a, a + 1])
    return out


def read_asm(path):
    starts, calls = set(), set()
    rx = re.compile(r'^\s*([0-9a-f]+):\t[0-9a-f ]+\t(\S+)\s*(.*)$')
    with open(path, encoding='utf8', errors='replace') as f:
        for ln in f:
            m = rx.match(ln)
            if not m:
                continue
            a = int(m.group(1), 16)
            starts.add(a)
            if m.group(2) == 'call':
                mc = re.match(r'0x([0-9a-f]+)$', m.group(3).strip())
                if mc:
                    calls.add(int(mc.group(1), 16))
    return starts, calls


# ---------------------------------------------------------------- routine files (--new, --check)

NAME_RX = re.compile(r'^[A-Za-z][A-Za-z0-9_]*$')
# Draw routines of the two generators (spec F30 .78494, .428165): a call to one is a draw.
# first generator: 0x440696 (seed 0x4dd924). second generator: the runtime library's 64-bit seed 0x4b3e44: 0x4636fc,
# its 32-bit variant 0x4636e0 (low dword of the same seed), and the wrappers 0x440678 (below n)
# and 0x44066c (calls 0x4636e0).
RNG_ROUTINES = {0x440696: 'first generator', 0x4636fc: 'second generator', 0x4636e0: 'second generator',
                0x440678: 'second generator', 0x44066c: 'second generator'}
CITE_RX = re.compile(r';\s*(0x[0-9a-f]+(?:-0x[0-9a-f]+)?(?:\s*,\s*0x[0-9a-f]+(?:-0x[0-9a-f]+)?)*)\s*$')
BARE_RX = re.compile(r'^\s*(\}|\{|else|end\w*|//.*|#.*)?\s*$')   # lines that need no address
FACT_HEAD = ('<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv;'
             ' edit routines.tsv, not this table -->')


def routine_path(pdir, sysdirs, row):
    """rewrite/pseudocode/<system folder>/0x4125bb_Name.md for a named routine, else None."""
    if not row.get('Name'):
        return None
    return os.path.join(pdir, sysdirs[row['System']], '%s_%s.md' % (row['Address'], row['Name']))


def md_esc(s):
    return s.replace('|', '\\|')


def fact_table(row):
    out = [FACT_HEAD, '| Field | Value |', '| --- | --- |']
    out += ['| %s | %s |' % (c, md_esc(row[c])) for c in COLUMNS]
    return out


def read_routine_file(path):
    """(fact table dict or None, [(line number, pseudocode line)], [problems])"""
    lines = open(path, encoding='utf8').read().split('\n')
    probs, facts, code = [], None, []
    try:
        i = lines.index(FACT_HEAD)
        facts = {}
        for ln in lines[i + 3:]:
            if not ln.startswith('| '):
                break
            m = re.match(r'^\| (\S+(?: \S+)?) \| (.*) \|$', ln)
            if m:
                facts[m.group(1)] = m.group(2).replace('\\|', '|')
    except ValueError:
        probs.append('no fact table')
    for h in ('## What it does', '## Pseudocode'):      # How it is used is optional (DESIGN.md 7.2)
        if h not in lines:
            probs.append('no heading %r' % h)
    if '## Pseudocode' in lines:
        k = lines.index('## Pseudocode') + 1
        while k < len(lines) and not lines[k].startswith('```'):
            k += 1
        k += 1
        while k < len(lines) and not lines[k].startswith('```'):
            code.append((k + 1, lines[k]))
            k += 1
        if k >= len(lines):
            probs.append('pseudocode block not closed')
    return facts, code, probs


def section_text(path, heading):
    """The text under a ## heading of a routine file, up to the next ## heading ('' if none)."""
    lines = open(path, encoding='utf8').read().split('\n')
    if heading not in lines:
        return ''
    out = []
    for ln in lines[lines.index(heading) + 1:]:
        if ln.startswith('## '):
            break
        out.append(ln)
    return '\n'.join(out).strip()


def drafted_refusals(row, r):
    """Why a routine may not be `drafted` (DESIGN.md section 7.1); [] when it may."""
    out = []
    if row['System'] not in DRAFTED_SYSTEMS:
        out.append('System %s is not 0, 13, 14 or 15' % row['System'])
    gen, _, hand = row['Rules'].partition(' + ')
    for tok in [x.strip() for x in gen.split('; ') + hand.split(';') if x.strip()]:
        if not (tok.startswith('UI ') or tok.startswith('Assets') or tok.startswith('Appendix')):
            out.append('rule %r is a rules-spec id' % tok)
    draws = sorted(site for site, k, t in r.calls if k in ('call', 'jmp') and t in RNG_ROUTINES)
    if draws:
        out.append('it draws random numbers at %s' % ', '.join('0x%x' % x for x in draws))
    return out


def replace_fact_table(path, row):
    """Write the routine file's fact table from the row; returns True if the file changed."""
    text = open(path, encoding='utf8').read()
    lines = text.split('\n')
    i = lines.index(FACT_HEAD)
    j = i + 3
    while j < len(lines) and lines[j].startswith('| '):
        j += 1
    new = '\n'.join(lines[:i] + fact_table(row) + lines[j:])
    if new != text:
        open(path, 'w', encoding='utf8', newline='\n').write(new)
        return True
    return False


def scaffold(pe, r, row):
    """A new routine file: title, fact table, the plain-words headings, and the routine's
    instructions as the starting scaffold of the pseudocode (lines 'asm ...')."""
    out = ['# %s %s' % (row['Address'], row['Name'])] + fact_table(row)
    out += ['', '## What it does', '', '## How it is used', '', '## Pseudocode', '', '```']
    tables = {a: (n, k) for a, n, k in r.tables}
    for a in sorted(set(r.insns) | set(tables)):
        if a in tables:
            out.append('# table 0x%x, %d bytes (%s)' % (a, tables[a][0], tables[a][1]))
        else:
            size, m, ops = r.insns[a]
            out.append(('asm %s %s' % (m, ops)).rstrip().ljust(48) + '; 0x%x' % a)
    out += ['```', '']
    return '\n'.join(out)


def cited(text):
    m = CITE_RX.search(text)
    if not m:
        return None
    out = []
    for part in m.group(1).split(','):
        lo, _, hi = part.strip().partition('-')
        out.append((int(lo, 16), int(hi, 16) if hi else int(lo, 16)))
    return out


TO_DO_MARK = '     # to do'


def to_do_marks(routines, rows, pdir, sysdirs, fix):
    """The `# to do` mark (DESIGN.md section 9): a pseudocode line that shows a call (or a jump or
    fall into another routine) whose callee's Status is `to do` ends, before its address, with
    the mark; no other line has it. fix=True (--scan) puts the marks right in the files and
    returns the number of files changed; fix=False (--check) returns ['0x...: line N ...']."""
    out, changed = [], 0
    for s, row in sorted(rows.items()):
        path = routine_path(pdir, sysdirs, row)
        r = routines.get(s)
        if not path or not os.path.exists(path) or r is None:
            continue
        todo = {}
        for site, k, t in r.calls:
            if k in ('call', 'jmp', 'fall') and rows.get(t, {}).get('Status') == 'to do':
                todo.setdefault(site, set()).add(t)
        text = open(path, encoding='utf8').read()
        lines = text.split('\n')
        _, code, _ = read_routine_file(path)
        for no, ln in code:
            m = CITE_RX.search(ln)
            if not m:
                continue
            head = ln[:m.start()].rstrip()
            want = any(lo <= site <= hi and any(('0x%x' % t) in head for t in ts)
                       for site, ts in todo.items() for lo, hi in cited(ln))
            has = head.endswith(' # to do')
            if want == has:
                continue
            if not fix:
                out.append('0x%x: line %d %s the to do mark (run --scan)' % (s, no, 'lacks' if want else 'has a stale'))
                continue
            if want:
                lines[no - 1] = head + TO_DO_MARK + ' ' + ln[m.start():]
            else:
                lines[no - 1] = head[:-len(' # to do')].rstrip() + ' ' + ln[m.start():]
        new = '\n'.join(lines)
        if fix and new != text:
            open(path, 'w', encoding='utf8', newline='\n').write(new)
            changed += 1
    return changed if fix else out


def load_lock(path):
    lock = {}
    if os.path.exists(path):
        for ln in open(path, encoding='utf8'):
            p = ln.split()
            if len(p) == 2:
                lock[int(p[0], 16)] = p[1]
    return lock


def named(cell, v):
    """True if a Reads/Writes/Data cell names address v: the address itself, a range
    0xA-0xB (A <= v < B) or base+offset 0xA+0xN."""
    for m in re.finditer(r'0x[0-9a-f]+(?:[-+]0x[0-9a-f]+)?', cell.lower()):
        t = m.group(0)
        if '-' in t:
            lo, hi = (int(x, 16) for x in t.split('-'))
            if lo <= v < hi:
                return True
        elif '+' in t:
            b, o = (int(x, 16) for x in t.split('+'))
            if b + o == v or b == v:
                return True
        elif int(t, 16) == v:
            return True
    return False


def is_string(pe, v):
    if pe.section_of(v) is None or (pe.code_lo <= v < pe.code_hi):
        return False
    try:
        b = pe.bytes(v, 64)
    except Exception:
        return False
    n = b.find(b'\0')
    return n >= 2 and all(32 <= c < 127 or c in (9, 10, 13) or c >= 0xa0 for c in b[:n])


def as_memory(op_str, v):
    """True when the instruction reads or writes v as memory ([... 0xv ...]), not as a number."""
    return re.search(r'\[[^\]]*0x%x\b[^\]]*\]' % v, op_str) is not None


def data_refs(pe, r):
    """(site, address) for every data address an instruction of r holds: a relocated value the
    instruction shows, and an absolute memory operand [0x...] in a data section (the GOG patch
    code has no relocation entries). A relocation value the instruction does not show is a stale
    entry left by the GOG patch (0x4407ff, 0x440812, 0x440837, 0x440845, 0x442ec5) and is not one."""
    out = set()
    for site, v in r.refs:
        if re.search(r'\b0x%x\b' % v, r.insns[site][2]):
            out.add((site, v))
    for site, (size, m, ops) in r.insns.items():
        for mm in re.finditer(r'\[(0x[0-9a-f]+)\]', ops):
            v = int(mm.group(1), 16)
            if pe.section_of(v) is not None and not (pe.code_lo <= v < pe.code_hi):
                out.add((site, v))
    return out


def json_key(path, key):
    j = json.load(open(path, encoding='utf8'))
    for k in key.split('.'):
        if not isinstance(j, dict) or k not in j:
            return False
        j = j[k]
    return True


# Test ids of the Tests cell (DESIGN.md table row 18, EMULATOR_DESIGN.md section 4): T3-0x4125bb-01 names
# vector file 01 of routine 0x4125bb, its files rewrite/tests/<system folder>/0x4125bb_Name*.json in name order.
TEST_ID_RX = re.compile(r'^T3-(0x[0-9a-f]+)-(\d\d)$')


def vector_files(tests_dir, sysdirs, row):
    """The vector files of a named routine, in name order (the first is 0x4125bb_Name.json)."""
    if not row.get('Name') or row['System'] not in sysdirs:
        return []
    p = os.path.join(tests_dir, sysdirs[row['System']])
    if not os.path.isdir(p):
        return []
    head = '%s_%s' % (row['Address'], row['Name'])
    return sorted(fn for fn in os.listdir(p) if fn.startswith(head) and fn.endswith('.json'))


def test_id_problem(tid, disk, tests_dir, sysdirs):
    """None when test id tid names an existing vector file, else why it does not."""
    m = TEST_ID_RX.match(tid)
    if not m:
        return 'is not "T3-0xADDR-NN"'
    row = disk.get(int(m.group(1), 16))
    if row is None or row['Address'] != m.group(1):
        return 'names no routine address'
    files = vector_files(tests_dir, sysdirs, row)
    n = int(m.group(2))
    if not 1 <= n <= len(files):
        return 'names no vector file: rewrite/tests has %d for 0x%x' % (len(files), int(m.group(1), 16))
    return None


def check_routines(pe, routines, rows, disk, inv, a, sysdirs, pdir, diffs, warns):
    """The 10 checks of DESIGN.md section 3 (--check)."""
    # 1-2: routines.tsv rows = the tracker's Function rows; generated columns = a fresh scan
    if set(disk) != set(rows):
        for s in sorted(set(rows) - set(disk)):
            diffs.append('0x%x: Function row %s has no routines.tsv row' % (s, rows[s]['Tracker'].split(';')[0]))
        for s in sorted(set(disk) - set(rows)):
            diffs.append('0x%x: routines.tsv row with no Function row' % s)
    res = rule_resolver(a)
    inv_rows = {r['row'] for r in inv}
    for s in sorted(set(disk) & set(rows)):
        d, f = disk[s], rows[s]
        for c in COLUMNS:
            if c in GEN and d[c] != f[c]:
                diffs.append('0x%x: %s is %r, a fresh scan gives %r' % (s, c, d[c][:80], f[c][:80]))
        gen_d, _, hand = d['Rules'].partition(' + ')
        if gen_d != f['Rules'].partition(' + ')[0]:
            diffs.append('0x%x: Rules (generated part) differs from a fresh scan' % s)
        for t in [x for x in gen_d.split('; ') if x] + [x.strip() for x in hand.split(';') if x.strip()]:
            if res and res(t) is None:
                diffs.append('0x%x: rule id %r resolves to no block' % (s, t))
        for rw in d['Tracker'].split(';'):
            if rw and rw not in inv_rows:
                diffs.append('0x%x: tracker row %s does not exist' % (s, rw))
        if d['Status'] not in STATUSES:
            diffs.append('0x%x: Status %r is not one of the design' % (s, d['Status']))
    # 9: names unique, valid, and as in names.lock
    lock = load_lock(os.path.join(pdir, 'names.lock'))
    seen = {}
    for s, d in sorted(disk.items()):
        nm = d['Name']
        if nm:
            if not NAME_RX.match(nm):
                diffs.append('0x%x: Name %r is not [A-Za-z][A-Za-z0-9_]*' % (s, nm))
            if nm.lower() in seen:
                diffs.append('0x%x: Name %r is also 0x%x\'s' % (s, nm, seen[nm.lower()]))
            seen[nm.lower()] = s
            if lock.get(s) != nm:
                diffs.append('0x%x: Name %r, names.lock has %r' % (s, nm, lock.get(s)))
        elif s in lock:
            diffs.append('0x%x: names.lock has %r, routines.tsv no name' % (s, lock[s]))
        if d['Status'] in DONE and not nm:
            diffs.append('0x%x: %s but has no Name' % (s, d['Status']))
    for s in lock:
        if s not in disk:
            diffs.append('names.lock: 0x%x is no routine' % s)
    # stray routine files
    known = {os.path.normcase(routine_path(pdir, sysdirs, d)) for d in disk.values() if d['Name']}
    for sd in sorted(set(sysdirs.values())):
        p = os.path.join(pdir, sd)
        if os.path.isdir(p):
            for fn in os.listdir(p):
                if fn not in README_PAGES and os.path.normcase(os.path.join(p, fn)) not in known:
                    diffs.append('%s/%s: no routine has this name and system' % (sd, fn))
    tests_dir = os.path.join(pdir, '..', 'tests')
    # 3-8: routine files
    for s, d in sorted(disk.items()):
        # 8 (Tests): only the ids written are checked, in every row; an empty Tests cell is no difference
        for t in [x.strip() for x in d['Tests'].split(';') if x.strip()]:
            why = test_id_problem(t, disk, tests_dir, sysdirs)
            if why:
                diffs.append('0x%x %s: test %s %s' % (s, d['Name'], t, why))
        path = routine_path(pdir, sysdirs, d)
        if d['Status'] not in DONE:
            if path and os.path.exists(path):
                facts, _, probs = read_routine_file(path)
                if facts is not None and facts != d:
                    diffs.append('0x%x: fact table differs from routines.tsv (run --scan)' % s)
            continue
        if not path or not os.path.exists(path):
            diffs.append('0x%x: %s, but %s does not exist' % (s, d['Status'], path))
            continue
        r = routines[s]
        tag = '0x%x %s' % (s, d['Name'])
        drafted = d['Status'] == 'drafted'
        facts, code, probs = read_routine_file(path)
        diffs += ['%s: %s' % (tag, p) for p in probs]
        if facts != d:
            diffs.append('%s: fact table differs from routines.tsv (run --scan)' % tag)
        if not section_text(path, '## What it does'):
            diffs.append('%s: What it does is empty' % tag)
        if drafted:
            diffs += ['%s: may not be drafted: %s' % (tag, x) for x in drafted_refusals(d, r)]
        for c in HAND:
            if drafted and c != 'Name':
                continue           # drafted: the draft cells stay as the generator wrote them
            if d[c].startswith(DRAFT_MARK):
                diffs.append('%s: %s is still a draft cell' % (tag, c))
            if c == 'Tests':
                continue           # may stay empty; its written ids are checked above (8)
            if not d[c]:
                diffs.append('%s: %s is empty (write "none" when there is none)' % (tag, c))
        # 4: cited addresses are instruction starts; every instruction is covered
        ins = sorted(r.insns)
        covered, lines_at = set(), {}
        for no, ln in code:
            if ln.lstrip().startswith('asm ') and not drafted:
                diffs.append('%s: line %d is still the scaffold' % (tag, no))
            if ln.lstrip().startswith('draft ') and not drafted:
                diffs.append('%s: line %d is still a draft line' % (tag, no))
            c = cited(ln)
            if c is None:
                if not BARE_RX.match(ln):
                    diffs.append('%s: line %d cites no address' % (tag, no))
                continue
            for lo, hi in c:
                for x in sorted({lo, hi}):
                    if x not in r.insns:
                        diffs.append('%s: line %d cites 0x%x, no instruction start of the routine' % (tag, no, x))
                if lo > hi:
                    diffs.append('%s: line %d: range 0x%x-0x%x runs backwards' % (tag, no, lo, hi))
                for x in ins:
                    if lo <= x <= hi:
                        covered.add(x)
                        lines_at.setdefault(x, []).append(ln)
        left = [x for x in ins if x not in covered]
        if left:
            diffs.append('%s: %d instructions cited by no line: %s' % (tag, len(left), ' '.join(runs_text(left))))
        # 5: every call shown at its site; callees' status
        for site, k, t in sorted(r.calls, key=lambda x: x[0]):
            texts = [CITE_RX.sub('', ln) for ln in lines_at.get(site, [])]
            if k in ('call', 'jmp', 'fall'):
                want = ['0x%x' % t] + ([disk[t]['Name']] if t in disk and disk[t]['Name'] else [])
                if not any(w in x for x in texts for w in want):
                    diffs.append('%s: the %s at 0x%x to 0x%x is not shown on its line' % (tag, k, site, t))
                st = disk.get(t, {}).get('Status', '')
                if st == 'to do':
                    (diffs if a.final else warns).append('%s: callee 0x%x is still to do' % (tag, t))
            elif k == 'import':
                fn = t.split('.', 1)[-1]
                if not any(fn in x for x in texts):
                    diffs.append('%s: the call of %s at 0x%x is not shown on its line' % (tag, t, site))
        # 6: every absolute data address is named in Reads, Writes or Data (or is code, an import or a string)
        cells = ' '.join(d[c] for c in ('Reads', 'Writes', 'Data'))
        for site, v in sorted(data_refs(pe, r)):
            if pe.code_lo <= v < pe.code_hi or v in pe.imports:
                continue
            if is_string(pe, v) and not as_memory(r.insns[site][2], v):
                continue
            if not named(cells, v):
                diffs.append('%s: 0x%x (at 0x%x) is named in no Reads, Writes or Data cell' % (tag, v, site))
        # 7: Random lists every draw site, by generator
        draws = {}
        for site, k, t in r.calls:
            if k in ('call', 'jmp') and t in RNG_ROUTINES:
                draws[site] = RNG_ROUTINES[t]
        listed = {}
        rnd = d['Random'][len(DRAFT_MARK):] if drafted and d['Random'].startswith(DRAFT_MARK) else d['Random']
        if rnd != 'none':
            for item in [x.strip() for x in rnd.split(';') if x.strip()]:
                m = re.match(r'^((?:first|second) generator) x(\d+|N) @(0x[0-9a-f]+(?:,0x[0-9a-f]+)*)( loop)?$', item)
                if not m:
                    diffs.append('%s: Random item %r is not "first|second generator xN @0x..,0x.. [loop]"' % (tag, item))
                    continue
                sites = [int(x, 16) for x in m.group(3).split(',')]
                if m.group(2) != 'N' and int(m.group(2)) != len(sites):
                    diffs.append('%s: Random item %r: x%s but %d sites' % (tag, item, m.group(2), len(sites)))
                for x in sites:
                    listed[x] = m.group(1)
        if listed != draws:
            diffs.append('%s: Random lists %s, the calls are %s' % (
                tag, ', '.join('%s@0x%x' % (g, x) for x, g in sorted(listed.items())) or 'none',
                ', '.join('%s@0x%x' % (g, x) for x, g in sorted(draws.items())) or 'none'))
        # 8: Data objects exist (Tests ids: at the top of the loop)
        if d['Data'] not in ('', 'none'):
            for obj in [x.strip() for x in d['Data'].split(';') if x.strip()]:
                fn, _, key = obj.partition('#')
                p = os.path.join(a.data, fn)
                if not os.path.exists(p):
                    diffs.append('%s: data file %s does not exist' % (tag, fn))
                elif key and (not fn.endswith('.json') or not json_key(p, key)):
                    diffs.append('%s: %s has no object %s' % (tag, fn, key))
    # 10: coverage
    todo = {}
    for s, d in disk.items():
        if d['Status'] == 'to do':
            todo[d['System']] = todo.get(d['System'], 0) + 1
            if a.final:
                diffs.append('0x%x: still to do' % s)
    st = {}
    for d in disk.values():
        st[d['Status']] = st.get(d['Status'], 0) + 1
    print('status: ' + ', '.join('%s %d' % (k, v) for k, v in sorted(st.items())))
    print('to do by system: ' + ', '.join('%s: %d' % (k, todo[k]) for k in sorted(todo, key=int)))


def runs_text(addrs):
    return ['0x%x' % x for x in addrs[:12]] + (['...'] if len(addrs) > 12 else [])


def rule_resolver(a):
    """Resolves a Rules token to a spec or UI doc block with docs.py's resolver (None: no check)."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    sys.dont_write_bytecode = True
    import docs
    plan = json.load(open(a.plan, encoding='utf8'))
    items = docs.parse_source(a.spec, 'spec')[1] + docs.parse_source(a.ui, 'ui')[1]
    all_ids = docs.assign(items, plan, [])
    res = docs.Resolver(items, all_ids, docs.load_rule_index(a.spec_index))
    return res.token


# ---------------------------------------------------------------- --draft (DESIGN.md section 6)

SAVED_REGS = ('ebx', 'esi', 'edi')
WIDTH = {1: 'u8', 2: 'u16', 4: 'u32'}
JCC = {   # jump -> (comparison, signed or unsigned or '')
    'je': ('==', ''), 'jne': ('!=', ''),
    'jl': ('<', 'signed'), 'jge': ('>=', 'signed'), 'jle': ('<=', 'signed'), 'jg': ('>', 'signed'),
    'jb': ('<', 'unsigned'), 'jae': ('>=', 'unsigned'), 'jbe': ('<=', 'unsigned'), 'ja': ('>', 'unsigned')}
RESULT_FLAG_OPS = ('add', 'sub', 'and', 'or', 'xor', 'inc', 'dec', 'neg')
ARITH = {'add': '+', 'sub': '-', 'and': '&', 'or': '|', 'xor': '^'}
DRAFT_MARK = 'draft: '


def known_names(disk):
    """address -> name, from the Reads and Writes cells of written routines (`0xA:type name (...)`)."""
    out = {}
    for d in disk.values():
        if d.get('Status') != 'written':
            continue
        for c in ('Reads', 'Writes'):
            for item in d.get(c, '').split(';'):
                m = re.match(r'^\s*(0x[0-9a-f]+):(\w+)\s+([^(]*)', item.strip())
                if m and m.group(3).strip():
                    out.setdefault(int(m.group(1), 16), m.group(3).strip())
    return out


def imm_text(v):
    return str(v) if -10 < v < 10 else ('-0x%x' % -v if v < 0 else '0x%x' % v)


def import_stubs(routines):
    """routine address -> import name, for the one-instruction routines `jmp [import]`."""
    out = {}
    for s, r in routines.items():
        imp = [x for site, k, x in r.calls if k == 'import']
        if len(r.insns) == 1 and len(imp) == 1:
            out[s] = imp[0]
    return out


STACK_ESP_RX = re.compile(r'^esp, (-?0x[0-9a-f]+|-?\d+)$')
STACK_WORD_RX = re.compile(r'^(ax|bx|cx|dx|si|di|bp|word ptr)\b')


def stack_shift(e, c, var=None, k=0):
    """A stack depth (constant, ((unknown, factor), ...)) plus c bytes and k times an unknown."""
    terms = dict(e[1])
    if var is not None:
        terms[var] = terms.get(var, 0) + k
    return e[0] + c, tuple(sorted((v, f) for v, f in terms.items() if f))


def stack_equations(pe, r, stubs, rets, known):
    """The stack depth equations of one routine (each depth must be 0): the depth after the
    return address, followed along every path, must agree where paths join and be 0 at each
    `ret`. An import call removes 4 x its unknown argument count; a call whose removal is not
    known (no single `ret N`, a call through a register or memory) is an unknown of its own."""
    callk = {site: (k, t) for site, k, t in r.calls}
    state = {r.start: (0, ())}
    work = [r.start]
    for e in r.entries:
        if e not in state:
            state[e] = (0, (('entry@%x' % e, 1),))
            work.append(e)
    ebp, eqs = None, []
    while work:
        a = work.pop()
        d = nd = state[a]
        size, m, ops = r.insns[a]
        if m in ('push', 'pop'):
            n = 2 if STACK_WORD_RX.match(ops) else 4
            nd = stack_shift(d, n if m == 'push' else -n)
        elif m in ('pushal', 'pushad', 'popal', 'popad'):
            nd = stack_shift(d, 32 if m.startswith('push') else -32)
        elif m in ('pushfd', 'popfd'):
            nd = stack_shift(d, 4 if m == 'pushfd' else -4)
        elif m == 'mov' and ops == 'ebp, esp':
            ebp = d if ebp is None else ebp
        elif (m == 'mov' and ops == 'esp, ebp') or m == 'leave':
            nd = ebp if ebp is not None else (0, (('esp@%x' % a, 1),))
            if m == 'leave' and ebp is not None:
                nd = stack_shift(nd, -4)
        elif m in ('add', 'sub') and STACK_ESP_RX.match(ops):
            n = int(ops[5:], 0) & 0xffffffff
            n = n - (1 << 32) if n >= 0x80000000 else n
            nd = stack_shift(d, -n if m == 'add' else n)
        elif re.match(r'^(esp|sp)\b', ops) and m not in ('cmp', 'test', 'push'):
            nd = (0, (('esp@%x' % a, 1),))
        elif m == 'call':
            k, t = callk.get(a, ('indirect', None))
            f = stubs.get(t) if k == 'call' else (t if k == 'import' else None)
            if f is not None:
                nd = stack_shift(d, -4 * known[f]) if f in known else stack_shift(d, 0, f, -4)
            elif k == 'call' and rets.get(t) is not None:
                nd = stack_shift(d, -rets[t])
            else:
                nd = stack_shift(d, 0, 'call@%x' % a, -4)
        if m == 'ret':
            eqs.append(d)
            continue
        if m in ('hlt', 'ud2'):
            continue
        succ = []
        if m == 'jmp':
            if callk.get(a, (None,))[0] in ('jmp', 'import', 'indirect'):
                continue
            mm = re.match(r'^0x([0-9a-f]+)$', ops)
            if mm:
                succ = [int(mm.group(1), 16)]
            else:
                succ = [pe.dword(t + 4 * i) for t, n, kk in r.tables if kk == 'jump' for i in range(n // 4)]
        elif m.startswith('j') or m.startswith('loop'):
            mm = re.match(r'^0x([0-9a-f]+)$', ops)
            succ = ([int(mm.group(1), 16)] if mm else []) + [a + size]
        else:
            succ = [a + size]
        for b in succ:
            if b not in r.insns:
                continue
            if b not in state:
                state[b] = nd
                work.append(b)
            elif state[b] != nd:
                diff = stack_shift(state[b], -nd[0])
                for v, f in nd[1]:
                    diff = stack_shift(diff, 0, v, -f)
                eqs.append(diff)
    return eqs


IMPORT_COUNTS = {}


class WindowsFunction(NamedTuple):
    """One Windows function as its header declares it (all are WINAPI, that is stdcall: the function
    removes its arguments, 4 bytes each, from the stack)."""
    library: str        # the DLL the exe imports it from, as PE.imports names it
    name: str
    header: str         # the Win32 SDK header that declares it
    arguments: tuple    # ((type, name), ...) as declared, in order: argument 1 is pushed last

    @property
    def count(self):
        return len(self.arguments)


WINDOWS_ARGUMENTS_SOURCE = ('the standard Windows declarations: the Win32 SDK headers windows.h and the headers it includes '
                            '(winbase.h, wingdi.h, winuser.h, winreg.h, commdlg.h, mmsystem.h)')
# The argument counts of the imports whose counts the code alone cannot settle (import_argument_counts
# leaves them out: no stack-depth equation pins them down), from WINDOWS_ARGUMENTS_SOURCE (Steve,
# 2026-12-17). --draft uses a count of the code first and this table second; --check compares the two
# where both give one.
WINDOWS_ARGUMENTS = tuple(WindowsFunction(lib, nm, hd, tuple(tuple(x.rsplit(' ', 1)) for x in args.split(', ') if x))
                          for lib, nm, hd, args in (
    ('ADVAPI32', 'RegCloseKey', 'winreg.h', 'HKEY hKey'),
    ('ADVAPI32', 'RegQueryValueExA', 'winreg.h', 'HKEY hKey, LPCSTR lpValueName, LPDWORD lpReserved, LPDWORD lpType, '
                                                 'LPBYTE lpData, LPDWORD lpcbData'),
    ('COMDLG32', 'GetOpenFileNameA', 'commdlg.h', 'LPOPENFILENAMEA lpofn'),
    ('COMDLG32', 'GetSaveFileNameA', 'commdlg.h', 'LPOPENFILENAMEA lpofn'),
    ('GDI32', 'CreateBitmap', 'wingdi.h', 'int nWidth, int nHeight, UINT nPlanes, UINT nBitCount, CONST VOID* lpBits'),
    ('GDI32', 'CreateBrushIndirect', 'wingdi.h', 'CONST LOGBRUSH* lplb'),
    ('GDI32', 'CreateCompatibleDC', 'wingdi.h', 'HDC hdc'),
    ('GDI32', 'CreatePen', 'wingdi.h', 'int iStyle, int cWidth, COLORREF color'),
    ('GDI32', 'CreateRectRgn', 'wingdi.h', 'int x1, int y1, int x2, int y2'),
    ('GDI32', 'GdiFlush', 'wingdi.h', ''),
    ('GDI32', 'GetDeviceCaps', 'wingdi.h', 'HDC hdc, int index'),
    ('GDI32', 'GetNearestPaletteIndex', 'wingdi.h', 'HPALETTE h, COLORREF color'),
    ('GDI32', 'LineTo', 'wingdi.h', 'HDC hdc, int x, int y'),
    ('GDI32', 'MoveToEx', 'wingdi.h', 'HDC hdc, int x, int y, LPPOINT lppt'),
    ('GDI32', 'SelectClipRgn', 'wingdi.h', 'HDC hdc, HRGN hrgn'),
    ('KERNEL32', 'FindResourceA', 'winbase.h', 'HMODULE hModule, LPCSTR lpName, LPCSTR lpType'),
    ('KERNEL32', 'GetCommandLineA', 'winbase.h', ''),
    ('KERNEL32', 'GetCurrentThreadId', 'winbase.h', ''),
    ('KERNEL32', 'GetEnvironmentStrings', 'winbase.h', ''),
    ('KERNEL32', 'GetLocalTime', 'winbase.h', 'LPSYSTEMTIME lpSystemTime'),
    ('KERNEL32', 'GetLogicalDrives', 'winbase.h', ''),
    ('KERNEL32', 'GetStartupInfoA', 'winbase.h', 'LPSTARTUPINFOA lpStartupInfo'),
    ('KERNEL32', 'GlobalMemoryStatus', 'winbase.h', 'LPMEMORYSTATUS lpBuffer'),
    ('KERNEL32', 'LoadResource', 'winbase.h', 'HMODULE hModule, HRSRC hResInfo'),
    ('KERNEL32', 'RaiseException', 'winbase.h', 'DWORD dwExceptionCode, DWORD dwExceptionFlags, DWORD nNumberOfArguments, '
                                                'CONST DWORD* lpArguments'),
    ('KERNEL32', 'SetErrorMode', 'winbase.h', 'UINT uMode'),
    ('KERNEL32', 'SetHandleCount', 'winbase.h', 'UINT uNumber'),
    ('KERNEL32', 'UnhandledExceptionFilter', 'winbase.h', 'struct _EXCEPTION_POINTERS* ExceptionInfo'),
    ('USER32', 'BeginPaint', 'winuser.h', 'HWND hWnd, LPPAINTSTRUCT lpPaint'),
    ('USER32', 'DispatchMessageA', 'winuser.h', 'CONST MSG* lpMsg'),
    ('USER32', 'EndPaint', 'winuser.h', 'HWND hWnd, CONST PAINTSTRUCT* lpPaint'),
    ('USER32', 'EnumThreadWindows', 'winuser.h', 'DWORD dwThreadId, WNDENUMPROC lpfn, LPARAM lParam'),
    ('USER32', 'FindWindowA', 'winuser.h', 'LPCSTR lpClassName, LPCSTR lpWindowName'),
    ('USER32', 'GetAsyncKeyState', 'winuser.h', 'int vKey'),
    ('USER32', 'GetUpdateRect', 'winuser.h', 'HWND hWnd, LPRECT lpRect, BOOL bErase'),
    ('USER32', 'LoadAcceleratorsA', 'winuser.h', 'HINSTANCE hInstance, LPCSTR lpTableName'),
    ('USER32', 'LoadBitmapA', 'winuser.h', 'HINSTANCE hInstance, LPCSTR lpBitmapName'),
    ('USER32', 'LoadCursorA', 'winuser.h', 'HINSTANCE hInstance, LPCSTR lpCursorName'),
    ('USER32', 'LoadIconA', 'winuser.h', 'HINSTANCE hInstance, LPCSTR lpIconName'),
    ('USER32', 'LoadMenuA', 'winuser.h', 'HINSTANCE hInstance, LPCSTR lpMenuName'),
    ('USER32', 'PeekMessageA', 'winuser.h', 'LPMSG lpMsg, HWND hWnd, UINT wMsgFilterMin, UINT wMsgFilterMax, UINT wRemoveMsg'),
    ('USER32', 'PostQuitMessage', 'winuser.h', 'int nExitCode'),
    ('USER32', 'RegisterClassA', 'winuser.h', 'CONST WNDCLASSA* lpWndClass'),
    ('USER32', 'SetCursor', 'winuser.h', 'HCURSOR hCursor'),
    ('USER32', 'SetForegroundWindow', 'winuser.h', 'HWND hWnd'),
    ('USER32', 'SetScrollRange', 'winuser.h', 'HWND hWnd, int nBar, int nMinPos, int nMaxPos, BOOL bRedraw'),
    ('USER32', 'ShowScrollBar', 'winuser.h', 'HWND hWnd, int wBar, BOOL bShow'),
    ('USER32', 'ShowWindow', 'winuser.h', 'HWND hWnd, int nCmdShow'),
    ('USER32', 'TranslateMessage', 'winuser.h', 'CONST MSG* lpMsg'),
    ('WINMM', 'waveOutGetDevCapsA', 'mmsystem.h', 'UINT uDeviceID, LPWAVEOUTCAPSA pwoc, UINT cbwoc'),
))
WINDOWS_BY_IMPORT = {'%s.%s' % (e.library, e.name): e for e in WINDOWS_ARGUMENTS}


def windows_table_problems(pe, routines):
    """--check: every entry of WINDOWS_ARGUMENTS names an import of the exe once, and where the code
    settles the import's count too (import_argument_counts), the two agree."""
    out = []
    if len(WINDOWS_BY_IMPORT) != len(WINDOWS_ARGUMENTS):
        out.append('WINDOWS_ARGUMENTS names an import twice')
    imports = set(pe.imports.values())
    counts = import_argument_counts(pe, routines)
    for f, e in sorted(WINDOWS_BY_IMPORT.items()):
        if f not in imports:
            out.append('WINDOWS_ARGUMENTS: %s is no import of the exe' % f)
        elif f in counts and counts[f] != e.count:
            out.append('WINDOWS_ARGUMENTS: %s has %d arguments, the code removes %d' % (f, e.count, counts[f]))
    return out


def import_argument_counts(pe, routines):
    """{import name: number of 4-byte arguments the function removes from the stack}, solved from
    the stack depth equations of every routine (stack_equations): an equation with one unknown
    left gives its value, which then counts in the other equations, until no new value comes.
    An unknown with two different values, a fraction or a negative value stays unknown. An
    import that no equation pins down is missing (its calls take the count of its declaration,
    WINDOWS_ARGUMENTS, or else stay `arguments not known`)."""
    key = id(routines)
    if key in IMPORT_COUNTS:
        return IMPORT_COUNTS[key]
    stubs = import_stubs(routines)
    rets = {}
    for s, r in routines.items():
        v = {int(o, 0) if o else 0 for size, m, o in r.insns.values() if m == 'ret'}
        rets[s] = v.pop() if len(v) == 1 else None
    known, bad = {}, set()
    while True:
        cand = {}
        for s, r in routines.items():
            for c, terms in stack_equations(pe, r, stubs, rets, known):
                if len(terms) == 1:
                    v, f = terms[0]
                    cand.setdefault(v, set()).add((-c) // f if (-c) % f == 0 else None)
        new = 0
        for v, vals in cand.items():
            if v in known or v in bad:
                continue
            x = next(iter(vals))
            if len(vals) == 1 and x is not None and x >= 0:
                known[v] = x
                new += 1
            else:
                bad.add(v)
        if not new:
            break
    names = set(stubs.values()) | {t for r in routines.values() for site, k, t in r.calls if k == 'import'}
    IMPORT_COUNTS[key] = {f: n for f, n in known.items() if f in names}
    return IMPORT_COUNTS[key]


class Drafter:
    """Turns one routine's instructions into `draft` lines (no judgment: anything not plainly
    covered by DESIGN.md section 6 stays an `asm` line)."""

    def __init__(self, pe, md, r, routines, disk, names):
        self.pe, self.r, self.routines, self.disk, self.names = pe, r, routines, disk, names
        self.md = md
        self.stubs = import_stubs(routines)
        self.kept = {}
        self.order = sorted(r.insns)
        self.ins = {a: next(md.disasm(pe.bytes(a, r.insns[a][0]), a, 1)) for a in self.order}
        self.next = {a: b for a, b in zip(self.order, self.order[1:]) if a + r.insns[a][0] == b}
        self.prev = {b: a for a, b in self.next.items()}
        self.ebp_frame = (self.text(r.start) == 'push ebp' and r.start in self.next
                          and self.text(self.next[r.start]) == 'mov ebp, esp')
        self.halves = self.signed_halves()
        self.targets = set(r.entries)
        self.switch = {}
        tables = {t: n for t, n, k in r.tables if k == 'jump'}
        inner = {g[1] for g in self.halves.values()}
        for a in self.order:
            i = self.ins[a]
            if not (capstone.CS_GRP_JUMP in set(i.groups)) or a in inner:
                continue
            op = i.operands[0]
            if op.type == x86.X86_OP_IMM:
                if op.imm in r.insns:
                    self.targets.add(op.imm)
            elif op.type == x86.X86_OP_MEM and op.mem.base == 0 and op.mem.index != 0 and op.mem.scale == 4:
                t = op.mem.disp & 0xffffffff
                if t in tables:
                    cases = [pe.dword(t + 4 * k) for k in range(tables[t] // 4)]
                    if t in r.switch_index:
                        # movzx/mov of a byte index table first: case k jumps through entry index[k]
                        bt, bn = r.switch_index[t]
                        cases = [cases[b] for b in pe.bytes(bt, bn)]
                    self.switch[a] = (i.reg_name(op.mem.index), t, cases)
                    self.targets.update(c for c in cases if c in r.insns)
        self.used_names = set()
        self.used_regs = set()
        self.held = self.held_addresses()

    def text(self, a):
        size, m, ops = self.r.insns[a]
        return (m + ' ' + ops).strip()

    def signed_halves(self):
        """{sar address: [sar, jns, adc]} for `sar R, 1; jns L; adc R, 0` with L right after the
        adc: Borland's signed division by 2. sar shifts the low bit into the carry and jns skips
        the adc for a result that is not negative, so a negative odd number gets the 1 back:
        R / 2, rounded toward zero."""
        out = {}
        for a in self.order:
            j = self.next.get(a)
            c = self.next.get(j) if j is not None else None
            if c is None or self.ins[a].mnemonic != 'sar' or self.ins[a].operands[0].type != x86.X86_OP_REG:
                continue
            reg = self.ins[a].reg_name(self.ins[a].operands[0].reg)
            if self.ins[a].operands[0].size != 4 or self.text(a) != 'sar %s, 1' % reg:
                continue
            if self.text(j) != 'jns 0x%x' % (c + self.r.insns[c][0]) or self.text(c) != 'adc %s, 0' % reg:
                continue
            out[a] = [a, j, c]
        for g in list(out.values()):       # neither the jns nor the adc may be reached by another jump
            for a in self.order:
                i = self.ins[a]
                if a != g[1] and capstone.CS_GRP_JUMP in set(i.groups) and i.operands[0].type == x86.X86_OP_IMM \
                        and i.operands[0].imm in g[1:]:
                    out.pop(g[0], None)
            if any(e in g[1:] for e in self.r.entries):
                out.pop(g[0], None)
        return out

    def preserves(self, t, reg, seen=None):
        """True when a call to t gives reg back unchanged: an import (the Windows functions keep
        ebx, esi and edi), a routine whose set-up run pushes reg, or a routine that writes no part
        of reg and whose callees all keep it."""
        if reg not in SAVED_REGS:
            return False
        if t in self.stubs:
            return True
        r = self.routines.get(t)
        if r is None:
            return False
        if (t, reg) in self.kept:
            return self.kept[(t, reg)]
        seen = set() if seen is None else seen
        if t in seen:
            return False        # a call cycle: not shown to keep it
        seen.add(t)
        a, ok = r.start, None
        while a in r.insns:     # the set-up run, as frames() reads it
            size, m, ops = r.insns[a]
            t_ = (m + ' ' + ops).strip()
            if t_ == 'push %s' % reg:
                ok = True
                break
            if not (t_ in ('push ebp', 'mov ebp, esp', 'push ecx') or (m == 'push' and ops in SAVED_REGS)
                    or re.match(r'^(sub esp, |add esp, )', t_)):
                break
            a += size
        if ok is None:
            ok = True
            for x, (size, m, ops) in r.insns.items():
                i = next(self.md.disasm(self.pe.bytes(x, size), x, 1))
                try:
                    written = {REG_FAMILY.get(i.reg_name(w), i.reg_name(w)) for w in i.regs_access()[1]}
                except capstone.CsError:
                    written = {reg}
                if reg in written:
                    ok = False
                    break
            if ok:
                ok = all(k not in ('indirect',) and (k not in ('call', 'jmp', 'fall') or self.preserves(c, reg, seen))
                         for site, k, c in r.calls)
        self.kept[(t, reg)] = ok
        return ok

    def held_addresses(self):
        """{instruction address: {register: data address}}: the registers that hold an absolute
        data address (mov R, 0xA or lea R, [0xA]) when the instruction runs, on every path that
        reaches it. A write to any part of the register ends it; so does a call, for eax, ecx and
        edx always and for ebx, esi and edi unless the callee keeps them (preserves)."""
        pe = self.pe
        start = {}
        for a in self.order:
            i = self.ins[a]
            if i.mnemonic in ('mov', 'lea') and len(i.operands) == 2 and i.operands[0].type == x86.X86_OP_REG \
                    and i.operands[0].size == 4:
                op = i.operands[1]
                v = None
                if i.mnemonic == 'mov' and op.type == x86.X86_OP_IMM:
                    v = op.imm & 0xffffffff
                elif i.mnemonic == 'lea' and op.type == x86.X86_OP_MEM and not op.mem.base and not op.mem.index \
                        and op.mem.segment == 0:
                    v = op.mem.disp & 0xffffffff
                if v is not None and pe.section_of(v) is not None and not (pe.code_lo <= v < pe.code_hi) \
                        and v not in pe.imports:
                    start[a] = (i.reg_name(i.operands[0].reg), v)
        if not start:
            return {}
        callk = {site: (k, t) for site, k, t in self.r.calls}
        succ = {}
        for a in self.order:
            i = self.ins[a]
            m = i.mnemonic
            out = []
            if m == 'ret' or (a in callk and callk[a][0] in ('jmp', 'import', 'indirect') and m == 'jmp'):
                pass
            elif a in self.switch:
                out = [c for c in self.switch[a][2] if c in self.r.insns]
            elif capstone.CS_GRP_JUMP in set(i.groups):
                if i.operands[0].type == x86.X86_OP_IMM and i.operands[0].imm in self.r.insns:
                    out.append(i.operands[0].imm)
                if m != 'jmp' and a in self.next:
                    out.append(self.next[a])
            elif a in self.next:
                out = [self.next[a]]
            succ[a] = out
        state = {self.r.start: {}}
        for e in self.r.entries:
            state[e] = {}
        work = list(state)
        while work:
            a = work.pop()
            cur = dict(state[a])
            i = self.ins[a]
            try:
                written = {REG_FAMILY.get(i.reg_name(w), i.reg_name(w)) for w in i.regs_access()[1]}
            except capstone.CsError:
                written = set(cur)
            if i.mnemonic == 'call':
                k, t = callk.get(a, ('indirect', None))
                written |= {x for x in cur if not (k == 'call' and self.preserves(t, x))}
            for x in written:
                cur.pop(x, None)
            if a in start:
                cur[start[a][0]] = start[a][1]
            for b in succ[a]:
                if b not in state:
                    state[b] = cur
                    work.append(b)
                else:
                    meet = {x: v for x, v in state[b].items() if cur.get(x) == v}
                    if meet != state[b]:
                        state[b] = meet
                        work.append(b)
        return {a: s for a, s in state.items() if s}

    # operands
    def mem(self, i, op, sign=False):
        m = op.mem
        if m.segment != 0 or op.size not in WIDTH:
            return None
        w = WIDTH[op.size]
        if sign:
            w = 'i' + w[1:]
        base = i.reg_name(m.base) if m.base else None
        idx = i.reg_name(m.index) if m.index else None
        if base == 'esp' or idx == 'esp':
            return None
        disp = m.disp
        if self.ebp_frame and base == 'ebp' and not idx:
            if disp >= 8 and (disp - 8) % 4 == 0:
                n = 'argument %d' % ((disp - 8) // 4 + 1)
                return n if op.size == 4 and not sign else '%s %s' % (w, n)
            if disp < 0:
                n = 'local_0x%x' % -disp
                return n if op.size == 4 and not sign else '%s %s' % (w, n)
        held = self.held.get(i.address, {})
        if base in held:
            self.used_regs.add((base, held[base]))
        return '%s[%s]' % (w, self.addr_expr(base, idx, m.scale, disp))

    def addr_expr(self, base, idx, scale, disp):
        parts = []
        if base:
            parts.append(base)
        if idx:
            parts.append(idx if scale == 1 else '%s * %d' % (idx, scale))
        if not parts:
            v = disp & 0xffffffff
            self.note_name(v)
            return '0x%x' % v
        s = ' + '.join(parts)
        if disp > 0:
            s += ' + 0x%x' % disp
            self.note_name(disp)
        elif disp < 0:
            s += ' - 0x%x' % -disp
        return s

    def note_name(self, v):
        if v in self.names:
            self.used_names.add(v)

    def opnd(self, i, op, sign=False):
        if op.type == x86.X86_OP_REG:
            r = i.reg_name(op.reg)
            if r == 'esp' or (r == 'ebp' and self.ebp_frame):
                return None
            return r
        if op.type == x86.X86_OP_IMM:
            v = op.imm
            if (v & 0xffffffff) in self.names:
                self.used_names.add(v & 0xffffffff)
            return imm_text(v) if v < 0 else imm_text(v & 0xffffffff)
        if op.type == x86.X86_OP_MEM:
            return self.mem(i, op, sign)
        return None

    def lea_text(self, i, op):
        m = op.mem
        if m.segment != 0:
            return None
        base = i.reg_name(m.base) if m.base else None
        idx = i.reg_name(m.index) if m.index else None
        if base == 'esp' or idx == 'esp':
            return None
        if self.ebp_frame and base == 'ebp' and not idx:
            if m.disp >= 8 and (m.disp - 8) % 4 == 0:
                return 'address of argument %d' % ((m.disp - 8) // 4 + 1)
            if m.disp < 0:
                return 'address of local_0x%x' % -m.disp
        return self.addr_expr(base, idx, m.scale, m.disp)

    # one instruction
    def single(self, a):
        i = self.ins[a]
        m = i.mnemonic
        ops = i.operands
        n = len(ops)
        if i.prefix[0] or m in ('cmpsb', 'movsb', 'movsd', 'stosb', 'stosd', 'lodsb', 'scasb', 'adc', 'sbb'):
            return None
        if any(o.type == x86.X86_OP_REG and i.reg_name(o.reg) in ('esp',) for o in ops):
            return None
        if any(o.type == x86.X86_OP_REG and i.reg_name(o.reg) == 'ebp' for o in ops) and self.ebp_frame:
            return None
        d = self.opnd(i, ops[0]) if n else None
        small = n and ops[0].size in (1, 2)
        tr = ('trunc8' if ops[0].size == 1 else 'trunc16') if small else None
        if m == 'mov' and n == 2:
            s = self.opnd(i, ops[1])
            return None if d is None or s is None else '%s = %s' % (d, s)
        if m in ('movsx', 'movzx') and n == 2:
            s = self.opnd(i, ops[1], sign=(m == 'movsx'))
            if d is None or s is None or ops[1].size not in (1, 2):
                return None
            f = ('sx' if m == 'movsx' else 'zx') + ('8' if ops[1].size == 1 else '16')
            return '%s = %s(%s)' % (d, f, s)
        if m == 'lea' and n == 2:
            s = self.lea_text(i, ops[1])
            return None if d is None or s is None else '%s = %s' % (d, s)
        if m in ARITH and n == 2:
            s = self.opnd(i, ops[1])
            if d is None or s is None:
                return None
            if m in ('xor', 'sub') and ops[0].type == x86.X86_OP_REG and ops[1].type == x86.X86_OP_REG \
                    and ops[0].reg == ops[1].reg:
                return '%s = 0' % d
            e = '%s %s %s' % (d, ARITH[m], s)
            return '%s = %s' % (d, '%s(%s)' % (tr, e) if tr and m in ('add', 'sub') else e)
        if m in ('inc', 'dec', 'neg', 'not') and n == 1:
            if d is None:
                return None
            e = {'inc': '%s + 1', 'dec': '%s - 1', 'neg': '0 - %s', 'not': 'bitwise not %s'}[m] % d
            return '%s = %s' % (d, '%s(%s)' % (tr, e) if tr and m != 'not' else e)
        if m in ('shl', 'sal', 'shr', 'sar') and n in (1, 2):
            c = self.opnd(i, ops[1]) if n == 2 else '1'
            if d is None or c is None:
                return None
            if m in ('shl', 'sal'):
                e = '%s << %s' % (d, c)
                return '%s = %s' % (d, '%s(%s)' % (tr, e) if tr else e + ' (wraps)')
            how = 'signed, rounds toward minus infinity' if m == 'sar' else 'unsigned, rounds down'
            return '%s = %s >> %s (%s)' % (d, d, c, how)
        if m == 'imul' and n in (2, 3) and ops[0].size == 4:
            if n == 2:
                s = self.opnd(i, ops[1])
                e = '%s * %s' % (d, s) if s else None
            else:
                s, c = self.opnd(i, ops[1]), self.opnd(i, ops[2])
                e = '%s * %s' % (s, c) if s and c else None
            return None if d is None or e is None else '%s = %s (signed, lower 32 bits kept)' % (d, e)
        if m in ('imul', 'mul') and n == 1 and ops[0].size == 4:
            if d is None:
                return None
            sg = 'signed' if m == 'imul' else 'unsigned'
            return 'edx:eax = eax * %s (%s 64-bit product: edx = upper32, eax = lower32)' % (d, sg)
        if m in ('idiv', 'div') and n == 1 and ops[0].size == 4:
            if d is None:
                return None
            if m == 'idiv':
                return ('eax = edx:eax / %s (signed, rounds toward zero); edx = remainder'
                        ' (takes the sign of the dividend)' % d)
            return 'eax = edx:eax / %s (unsigned, rounds down); edx = remainder' % d
        if m in ('push', 'pop') and n == 1:
            return None if d is None else '%s %s' % (m, d)
        if m == 'nop' and n == 0:
            return 'no operation (nop)'
        if m == 'cdq':
            return 'edx = upper32 of eax sign-extended to 64 bits (-1 if eax < 0 signed, else 0)'
        if m == 'jmp' and n == 1 and ops[0].type == x86.X86_OP_IMM:
            t = ops[0].imm
            if t in self.r.insns:
                return 'go to L_%x' % t
            return 'return %s  # tail jump' % self.callee(t)
        if a in self.switch:
            reg, t, cases = self.switch[a]
            by = {}
            for k, c in enumerate(cases):
                by.setdefault(c, []).append(k)
            parts = ['%s %s -> L_%x' % ('case' if len(ks) == 1 else 'cases', ', '.join(map(str, ks)), c)
                     for c, ks in sorted(by.items(), key=lambda x: x[1][0])]
            return 'switch on %s (table 0x%x): %s' % (reg, t, '; '.join(parts))
        return None

    def callee(self, t):
        d = self.disk.get(t, {})
        nm = d.get('Name', '')
        if not nm:
            imp = [x for s, k, x in self.routines[t].calls if k == 'import'] if t in self.routines else []
            if len(imp) == 1 and len(self.routines[t].insns) == 1:
                nm = imp[0].split('.', 1)[1]
        return ('%s 0x%x' % (nm, t)) if nm else 'call 0x%x' % t

    def arg_count(self, a, kind, t):
        """(argument count or None, cleanup addresses after the call, note)"""
        nx = self.next.get(a)
        if nx is not None and nx not in self.targets:
            i = self.ins[nx]
            if i.mnemonic == 'add' and i.op_str.startswith('esp, ') and i.operands[1].type == x86.X86_OP_IMM \
                    and i.operands[1].imm % 4 == 0 and i.operands[1].imm > 0:
                return i.operands[1].imm // 4, [nx], ''
        f = self.stubs.get(t) if kind == 'call' else (t if kind == 'import' else None)
        if f is not None:
            # a Windows function: the count its calls remove from the stack (import_argument_counts),
            # else the count of its declaration (WINDOWS_ARGUMENTS)
            n = import_argument_counts(self.pe, self.routines).get(f)
            if n is None:
                e = WINDOWS_BY_IMPORT.get(f)
                return (None if e is None else e.count), [], ''
            p = self.prev.get(a)
            if n == 0 and p is not None and a not in self.targets and self.ins[p].mnemonic == 'push':
                n = None        # none removed but a push just before: its caller may clean up later
            return n, [], ''
        if kind == 'call' and t in self.routines:
            rets = set()
            for x, (size, m, ops) in self.routines[t].insns.items():
                if m == 'ret':
                    rets.add(int(ops, 0) if ops else 0)
            if len(rets) == 1:
                n = rets.pop() // 4
                if n == 0 and nx is not None and nx not in self.targets and self.text(nx) == 'pop ecx':
                    return 1, [nx], '  # pop ecx removes the argument (ecx keeps its value)'
                return n, [], ''
        return None, [], ''

    def call_group(self, a, kind, t, taken):
        """(addresses, text) for the call at a with its pushes, or None to leave it to single lines."""
        i = self.ins[a]
        if kind == 'call':
            name = self.callee(t)
        elif kind == 'import':
            name = 'call %s' % t
        else:
            op = i.operands[0]
            s = self.opnd(i, op)
            if s is None:
                return None
            name = 'call through %s' % s
        n, after, note = self.arg_count(a, kind, t)
        if any(x in taken for x in after):
            n, after, note = None, [], ''
        if n is None:
            return [a], 'eax = %s(arguments not known from the code)' % name, []
        pushes, moves, moved = [], [], set()
        b = a
        ok = n == 0 or a not in self.targets
        while ok and len(pushes) < n:
            b = self.prev.get(b)
            if b is None or b in taken:
                ok = False
                break
            ib = self.ins[b]
            if ib.mnemonic == 'push':
                if self.opnd(ib, ib.operands[0]) is None:
                    ok = False
                    break
                regs = {REG_FAMILY.get(x, x) for x in re.findall(r'[a-z]+', ib.op_str)}
                if regs & moved:
                    ok = False      # a move after this push changes what it pushed
                    break
                pushes.append(b)
                if b in self.targets:
                    if moves or len(pushes) < n:
                        ok = False
                    break
                continue
            if b in self.targets:
                ok = False
                break
            if ib.mnemonic in ('mov', 'movzx', 'movsx', 'lea') and ib.operands[0].type == x86.X86_OP_REG \
                    and self.single(b) is not None:
                reg = ib.reg_name(ib.operands[0].reg)
                moved.add(REG_FAMILY.get(reg, reg))
                moves.append(b)
                continue
            ok = False
        if not ok:
            if n == 0:
                return [a] + after, 'eax = %s()' % name + note, []
            return [a] + after, 'eax = %s(%d argument%s pushed above; the last one pushed is argument 1)' % (
                name, n, '' if n == 1 else 's') + note, []
        args = [self.opnd(self.ins[p], self.ins[p].operands[0]) for p in pushes]   # last pushed first
        return sorted(pushes + [a] + after), 'eax = %s(%s)' % (name, ', '.join(args)) + note, moves

    def sub_compare(self, a, jm, where):
        """The condition of the jump jm on the flags of `sub X, Y` at a, other than je and jne:
        sub sets every flag as `cmp X, Y` does, so the jump compares X before the subtraction
        with Y (`X was < Y before the subtraction (unsigned)`); None when a is no such sub."""
        i = self.ins[a]
        if i.mnemonic != 'sub' or jm not in JCC or jm in ('je', 'jne') or len(i.operands) != 2:
            return None
        if i.operands[0].type == x86.X86_OP_REG and i.operands[1].type == x86.X86_OP_REG \
                and i.operands[0].reg == i.operands[1].reg:
            return None
        x, y = self.opnd(i, i.operands[0]), self.opnd(i, i.operands[1])
        if x is None or y is None:
            return None
        op, sg = JCC[jm]
        return '%s was %s %s before the subtraction%s (%s)' % (x, op, y, where, sg)

    def second_jump(self, j):
        """(addresses, text) for a conditional jump right after the conditional jump of a
        `sub` line, on the same flags (a jump changes no flag); None otherwise."""
        p = self.prev.get(j)
        s = self.prev.get(p) if p is not None else None
        if s is None or j in self.targets or p in self.targets or self.ins[s].mnemonic != 'sub':
            return None
        ip, ij = self.ins[p], self.ins[j]
        if ip.mnemonic not in JCC or ij.mnemonic not in JCC or ij.operands[0].type != x86.X86_OP_IMM:
            return None
        t = ij.operands[0].imm
        if t not in self.r.insns or self.single(s) is None:
            return None
        if ij.mnemonic in ('je', 'jne'):
            x = self.single(s).split(' = ', 1)[0]
            cond = '%s %s 0' % (x, '==' if ij.mnemonic == 'je' else '!=')
        else:
            cond = self.sub_compare(s, ij.mnemonic, ' at 0x%x' % s)
            if cond is None:
                return None
        return [j], 'if %s, go to L_%x' % (cond, t)

    def compare(self, a):
        """(addresses, text) for cmp/test followed by its conditional jump."""
        j = self.next.get(a)
        if j is None or j in self.targets:
            return None
        i, ij = self.ins[a], self.ins[j]
        if ij.mnemonic not in JCC and ij.mnemonic not in ('js', 'jns'):
            return None
        t = ij.operands[0].imm
        if t not in self.r.insns:
            return None
        if i.mnemonic in RESULT_FLAG_OPS:
            # the zero and sign flags follow the result alone
            c = {'je': '== 0', 'jne': '!= 0', 'js': '< 0 (signed)', 'jns': '>= 0 (signed)'}.get(ij.mnemonic)
            s = self.single(a)
            before = self.sub_compare(a, ij.mnemonic, '') if c is None and s is not None else None
            if before:
                return [a, j], '%s; if %s, go to L_%x' % (s, before, t)
            if c is None or s is None:
                return None
            d = s.split(' = ', 1)[0]
            return [a, j], '%s; if %s %s, go to L_%x' % (s, d, c, t)
        x = self.opnd(i, i.operands[0])
        y = self.opnd(i, i.operands[1])
        if x is None or y is None:
            return None
        same = i.operands[0].type == x86.X86_OP_REG and i.operands[1].type == x86.X86_OP_REG \
            and i.operands[0].reg == i.operands[1].reg
        jm = ij.mnemonic
        if i.mnemonic == 'cmp':
            if jm not in JCC:
                return None
            op, sg = JCC[jm]
            cond = '%s %s %s' % (x, op, y) + (' (%s)' % sg if sg else '')
        elif same:
            c = {'je': '== 0', 'jne': '!= 0', 'js': '< 0 (signed)', 'jns': '>= 0 (signed)',
                 'jle': '<= 0 (signed)', 'jg': '> 0 (signed)', 'jl': '< 0 (signed)',
                 'jge': '>= 0 (signed)'}.get(jm)
            if c is None:
                return None
            cond = '%s %s' % (x, c)
        else:
            c = {'je': '== 0', 'jne': '!= 0'}.get(jm)
            if c is None:
                return None
            cond = '(%s & %s) %s' % (x, y, c)
        return [a, j], 'if %s, go to L_%x' % (cond, t)

    def frames(self):
        """[(addresses, text)] for the set-up run at the start and the return runs."""
        out = []
        r = self.r
        run, a = [], r.start
        while a is not None and a in self.ins and (not run or a not in self.targets):
            t = self.text(a)
            if t in ('push ebp', 'mov ebp, esp', 'push ecx') or (t.startswith('push ') and t[5:] in SAVED_REGS) \
                    or re.match(r'^(sub esp, (0x[0-9a-f]+|\d+)|add esp, -(0x[0-9a-f]+|\d+)|add esp, 0xf[0-9a-f]{7})$', t):
                run.append(a)
                a = self.next.get(a)
            else:
                break
        if run:
            out.append(run)
        for x in self.order:
            if self.ins[x].mnemonic != 'ret':
                continue
            run = [x]
            b = x
            while b not in self.targets:
                b = self.prev.get(b)
                if b is None:
                    break
                t = self.text(b)
                if t in ('pop ebp', 'mov esp, ebp', 'leave', 'pop ecx') or (t.startswith('pop ') and t[4:] in SAVED_REGS):
                    run.insert(0, b)
                else:
                    break
            out.append(run)
        return [(g, 'frame ' + '; '.join(self.text(x) for x in g)) for g in out]

    def body(self):
        """[draft and asm lines], each ending in its cited addresses."""
        taken = {}
        lines = []          # (position address, addresses, text)
        for g, txt in self.frames():
            if any(x in taken for x in g):
                continue
            for x in g:
                taken[x] = 1
            lines.append((g[0], g, txt))
        for a, g in sorted(self.halves.items()):
            if any(x in taken for x in g):
                continue
            for x in g:
                taken[x] = 1
            reg = self.ins[a].reg_name(self.ins[a].operands[0].reg)
            lines.append((a, g, '%s = %s / 2 (signed, rounds toward zero)' % (reg, reg)))
        for site, kind, t in sorted(self.r.calls):
            if kind not in ('call', 'import', 'indirect') or site in taken or site not in self.ins:
                continue
            if self.ins[site].mnemonic != 'call':
                continue
            self.used_names, self.used_regs = set(), set()
            res = self.call_group(site, kind, t, taken)
            if res is None:
                continue
            g, txt, moves = res
            for x in g:
                taken[x] = 1
            lines.append((site, g, self.with_names(txt)))
        for a in self.order:
            if a in taken or self.ins[a].mnemonic not in ('cmp', 'test') + RESULT_FLAG_OPS:
                continue
            self.used_names, self.used_regs = set(), set()
            res = self.compare(a)
            if res:
                g, txt = res
                for x in g:
                    taken[x] = 1
                lines.append((a, g, self.with_names(txt)))
        for a in self.order:
            p = self.prev.get(a)
            if a in taken or self.ins[a].mnemonic not in JCC or p not in taken or self.prev.get(p) not in taken:
                continue
            self.used_names, self.used_regs = set(), set()
            res = self.second_jump(a)
            if res:
                g, txt = res
                taken[a] = 1
                lines.append((a, g, self.with_names(txt)))
        for a in self.order:
            if a in taken:
                continue
            self.used_names, self.used_regs = set(), set()
            txt = self.single(a)
            if txt is None:
                lines.append((a, [a], None))
            else:
                lines.append((a, [a], self.with_names(txt)))
        tables = {t: (n, k) for t, n, k in self.r.tables}
        out = []
        items = sorted(lines, key=lambda x: x[0])
        tab = sorted(tables)
        for pos, g, txt in items:
            while tab and tab[0] < pos:
                t = tab.pop(0)
                out.append('# table 0x%x, %d bytes (%s)' % (t, tables[t][0], tables[t][1]))
            lab = ('L_%x: ' % min(g)) if min(g) in self.targets else ''
            if txt is None:
                body = 'asm %s%s' % (lab, self.text(pos))
            else:
                body = 'draft %s%s' % (lab, txt)
            out.append(body.ljust(60) + ' ; ' + cite_text(g, self.order))
        for t in tab:
            out.append('# table 0x%x, %d bytes (%s)' % (t, tables[t][0], tables[t][1]))
        return out

    def with_names(self, txt):
        regs = ['%s = 0x%x%s' % (x, v, ' ' + self.names[v] if v in self.names else '')
                for x, v in sorted(self.used_regs)]
        names = ['0x%x %s' % (v, self.names[v]) for v in sorted(self.used_names)
                 if v not in {w for x, w in self.used_regs}]
        if not regs and not names:
            return txt
        return txt + '  # ' + '; '.join(regs + names)

    # cells
    def cells(self):
        r = self.r
        out = {}
        rets = {int(ops, 0) if ops else 0 for size, m, ops in r.insns.values() if m == 'ret'}
        if not rets:
            conv = 'no ret instruction'
        elif rets == {0}:
            conv = 'cdecl'
        elif len(rets) == 1:
            conv = 'stdcall ret %d' % min(rets)
        else:
            conv = 'ret instructions differ: ' + ', '.join('ret %d' % x for x in sorted(rets))
        args = {}
        for a in self.order:
            i = self.ins[a]
            for op in i.operands:
                if op.type == x86.X86_OP_MEM and self.ebp_frame and op.mem.base and not op.mem.index \
                        and i.reg_name(op.mem.base) == 'ebp' and op.mem.disp >= 8 and i.mnemonic != 'lea':
                    args.setdefault(op.mem.disp, set()).add(WIDTH.get(op.size, '%d bytes' % op.size))
        parts = [conv]
        for dp, w in sorted(args.items()):
            nm = ('argument %d' % ((dp - 8) // 4 + 1)) if (dp - 8) % 4 == 0 else 'part of an argument'
            parts.append('%s:%s@[ebp+0x%x]' % (nm, '/'.join(sorted(w)), dp))
        if conv == 'cdecl' and not args:
            parts[0] = 'cdecl, no arguments read'
        if any(re.search(r'\[esp \+ ', ops) for size, m, ops in r.insns.values()):
            parts.append('memory read through esp ([esp + N]): see the asm lines for arguments')
        out['Arguments'] = DRAFT_MARK + '; '.join(parts)
        reads, writes = {}, {}
        # memory reached through a register that holds an absolute data address (held_addresses)
        through = {}        # (register, address) -> [accesses through it, other uses of the register]
        exits = {site for site, k, t in r.calls if k in ('jmp', 'import', 'indirect')}
        for a in self.order:
            held = self.held.get(a)
            if not held:
                continue
            i = self.ins[a]
            try:
                rd = {REG_FAMILY.get(i.reg_name(x), i.reg_name(x)) for x in i.regs_access()[0]}
            except capstone.CsError:
                rd = set(held)
            for reg, v in held.items():
                st = through.setdefault((reg, v), [0, False])
                based, other = 0, False
                for op in i.operands:
                    if op.type == x86.X86_OP_REG and REG_FAMILY.get(i.reg_name(op.reg), i.reg_name(op.reg)) == reg \
                            and op.access & capstone.CS_AC_READ:
                        other = True
                    elif op.type == x86.X86_OP_MEM:
                        if op.mem.index and REG_FAMILY.get(i.reg_name(op.mem.index), i.reg_name(op.mem.index)) == reg:
                            other = True
                        if op.mem.base and i.reg_name(op.mem.base) == reg and op.mem.segment == 0:
                            if i.mnemonic == 'lea':
                                other = True
                                continue
                            based += 1
                            u = (v + op.mem.disp) & 0xffffffff
                            item = '0x%x:%s %s (%sthrough %s)' % (
                                u, WIDTH.get(op.size, '%d bytes' % op.size), self.names.get(u, '?'),
                                'indexed, ' if op.mem.index else '', reg)
                            if op.access & capstone.CS_AC_READ or i.mnemonic in ('push', 'cmp', 'test'):
                                reads.setdefault(item, a)
                            if op.access & capstone.CS_AC_WRITE:
                                writes.setdefault(item, a)
                if (reg in rd and not based) or (i.mnemonic == 'call' and reg not in SAVED_REGS) \
                        or i.mnemonic == 'ret' or (i.mnemonic == 'jmp' and a in exits):
                    other = True        # read some other way, a register a callee may take, or left at the exit
                st[0] += based
                st[1] = st[1] or other
        loads = {}          # load site -> True when its address is only used through the register
        for a in self.order:
            i = self.ins[a]
            if i.mnemonic in ('mov', 'lea') and len(i.operands) == 2 and i.operands[0].type == x86.X86_OP_REG:
                for (reg, v), (n, other) in through.items():
                    if reg == i.reg_name(i.operands[0].reg) and self.held.get(self.next.get(a), {}).get(reg) == v:
                        # the address itself must stay named: an access through the register at +0
                        loads[a] = n > 0 and not other and any(
                            x.startswith('0x%x:' % v) for x in list(reads) + list(writes))
        refs = {}
        for site, v in data_refs(self.pe, r):
            refs.setdefault(site, set()).add(v)
        pe = self.pe
        for site, vs in sorted(refs.items()):
            i = self.ins.get(site)
            if i is None:
                continue
            for v in sorted(vs):
                if pe.code_lo <= v < pe.code_hi or v in pe.imports:
                    continue
                if is_string(pe, v) and not as_memory(self.r.insns[site][2], v):
                    continue
                nm = self.names.get(v, '?')
                hit = False
                for op in i.operands:
                    if op.type == x86.X86_OP_MEM and (op.mem.disp & 0xffffffff) == v:
                        hit = True
                        w = WIDTH.get(op.size, '%d bytes' % op.size)
                        idx = ' (indexed)' if op.mem.base or op.mem.index else ''
                        item = '0x%x:%s %s%s' % (v, w, nm, idx)
                        acc = op.access
                        if acc & capstone.CS_AC_READ or i.mnemonic in ('push', 'cmp', 'test'):
                            reads.setdefault(item, site)
                        if acc & capstone.CS_AC_WRITE:
                            writes.setdefault(item, site)
                    elif op.type == x86.X86_OP_IMM and (op.imm & 0xffffffff) == v:
                        hit = True
                        if loads.get(site):
                            continue        # named by the accesses through the register instead
                        reads.setdefault('0x%x:address %s (the address is used as a number)' % (v, nm), site)
                if not hit:
                    reads.setdefault('0x%x:? %s (in the instruction at 0x%x)' % (v, nm, site), site)
        out['Reads'] = DRAFT_MARK + ('; '.join(sorted(reads, key=lambda x: int(x.split(':')[0], 16))) or 'none')
        out['Writes'] = DRAFT_MARK + ('; '.join(sorted(writes, key=lambda x: int(x.split(':')[0], 16))) or 'none')
        loops = []
        for a in self.order:
            i = self.ins[a]
            if capstone.CS_GRP_JUMP in set(i.groups) and i.operands[0].type == x86.X86_OP_IMM \
                    and i.operands[0].imm in r.insns and i.operands[0].imm <= a:
                loops.append((i.operands[0].imm, a))
        items = {}
        for site, k, t in sorted(r.calls):
            if k in ('call', 'jmp') and t in RNG_ROUTINES:
                lp = any(lo <= site <= hi for lo, hi in loops)
                items.setdefault((RNG_ROUTINES[t], lp), []).append(site)
        rnd = []
        for (g, lp), sites in sorted(items.items()):
            rnd.append('%s x%s @%s%s' % (g, 'N' if lp else len(sites), ','.join('0x%x' % x for x in sites),
                                          ' loop' if lp else ''))
        out['Random'] = DRAFT_MARK + ('; '.join(rnd) or 'none')
        return out


REG_FAMILY = {}
for _f, _rs in (('eax', 'ax al ah'), ('ebx', 'bx bl bh'), ('ecx', 'cx cl ch'), ('edx', 'dx dl dh'),
                ('esi', 'si'), ('edi', 'di'), ('ebp', 'bp')):
    for _r in _rs.split():
        REG_FAMILY[_r] = _f


def cite_text(addrs, order):
    """`0xA, 0xB-0xC`: runs of consecutive instructions (in the routine's address order) as ranges."""
    pos = {a: k for k, a in enumerate(order)}
    out = []
    for a in sorted(addrs):
        if out and pos[a] == pos[out[-1][1]] + 1:
            out[-1][1] = a
        else:
            out.append([a, a])
    return ', '.join('0x%x' % lo if lo == hi else '0x%x-0x%x' % (lo, hi) for lo, hi in out)


def body_is_scaffold(code):
    """True when every line of the pseudocode block is asm, draft, a table comment or blank."""
    for no, ln in code:
        s = ln.strip()
        if not s or s.startswith('asm ') or s.startswith('draft ') or s.startswith('# table 0x'):
            continue
        return False
    return True


def draft_routines(pe, a, starts, sysdirs, pdir):
    """--draft ADDR...: draft lines and draft cells for named `to do` routines (DESIGN.md section 6)."""
    old = read_tsv(a.out)
    want = [int(x, 16) for x in a.draft]
    for s in want:
        if s not in old:
            raise SystemExit('0x%x is no routine of routines.tsv' % s)
        if not old[s]['Name']:
            raise SystemExit('0x%x has no Name (run --new first)' % s)
        if old[s]['Status'] != 'to do':
            raise SystemExit('0x%x is %s, not to do' % (s, old[s]['Status']))
    rs = scan_all(pe, starts)
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    names = known_names(old)
    lines = open(a.out, encoding='utf8').read().split('\n')
    for s in want:
        row = old[s]
        path = routine_path(pdir, sysdirs, row)
        if not os.path.exists(path):
            raise SystemExit('%s does not exist (run --new first)' % path)
        facts, code, probs = read_routine_file(path)
        if probs:
            raise SystemExit('%s: %s' % (path, '; '.join(probs)))
        if not body_is_scaffold(code):
            print('0x%x: the body holds hand-written lines; left as it is' % s)
            continue
        dr = Drafter(pe, md, rs[s], rs, old, names)
        body = dr.body()
        cells = dr.cells()
        nd = sum(ln.startswith('draft ') for ln in body)
        na = sum(ln.startswith('asm ') for ln in body)
        text = open(path, encoding='utf8').read().split('\n')
        k = text.index('## Pseudocode') + 1
        while not text[k].startswith('```'):
            k += 1
        e = k + 1
        while not text[e].startswith('```'):
            e += 1
        text = text[:k + 1] + body + text[e:]
        changed = []
        for c, v in cells.items():
            if row[c] == '' or row[c].startswith(DRAFT_MARK):
                if row[c] != v:
                    row[c] = v
                    changed.append(c)
        open(path, 'w', encoding='utf8', newline='\n').write('\n'.join(text))
        replace_fact_table(path, row)
        k = [i for i, ln in enumerate(lines) if ln.startswith('0x%x\t' % s)][0]
        lines[k] = '\t'.join(row[c] for c in COLUMNS)
        print('0x%x %s: %d draft lines, %d asm lines; draft cells: %s' % (
            s, row['Name'], nd, na, ', '.join(changed) or 'none changed'))
    open(a.out, 'w', encoding='utf8', newline='\n').write('\n'.join(lines))


def draft_to_folder(pe, a, starts):
    """--draft ADDR... --to DIR (DESIGN.md section 7.3): the draft body of each routine to
    DIR/bodies/0x<address>.md (and an untouched copy in DIR/drafts/) and its draft cells, with its generated facts, to
    DIR/draft_cells.json. Needs no name; writes nothing else."""
    old = read_tsv(a.out)
    want = [int(x, 16) for x in a.draft]
    for s in want:
        if s not in old:
            raise SystemExit('0x%x is no routine of routines.tsv' % s)
        if old[s]['Status'] != 'to do':
            raise SystemExit('0x%x is %s, not to do' % (s, old[s]['Status']))
    rs = scan_all(pe, starts)
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    names = known_names(old)
    for sub_ in ('bodies', 'drafts'):
        os.makedirs(os.path.join(a.to, sub_), exist_ok=True)
    out = {}
    for s in want:
        row = old[s]
        dr = Drafter(pe, md, rs[s], rs, old, names)
        body = dr.body()
        for sub_ in ('bodies', 'drafts'):     # bodies: the helper finishes it; drafts: kept as it came
            open(os.path.join(a.to, sub_, '0x%x.md' % s), 'w', encoding='utf8', newline='\n').write(
                '\n'.join(body) + '\n')
        out['0x%x' % s] = {'cells': dr.cells(),
                           'facts': {c: row[c] for c in ('Name', 'Range', 'System', 'Build order', 'Tracker',
                                                         'Rules', 'Calls', 'Called by')},
                           'may be drafted': not drafted_refusals(row, rs[s]),
                           'why not': drafted_refusals(row, rs[s])}
        print('0x%x: %d draft lines, %d asm lines' % (s, sum(x.startswith('draft ') for x in body),
                                                      sum(x.startswith('asm ') for x in body)))
    with open(os.path.join(a.to, 'draft_cells.json'), 'w', encoding='utf8', newline='\n') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print('wrote %d drafts to %s' % (len(want), a.to))


APPLY_CELLS = ('Arguments', 'Returns', 'Reads', 'Writes', 'Random', 'Data')


def apply_lot(pe, a, starts, sysdirs, pdir):
    """--apply DIR (DESIGN.md section 7.3): for each routine of DIR/cells.json set the Name,
    the hand-written cells, the prose, the body (DIR/bodies/0x<address>.md) and the Status.
    The whole lot is checked first; nothing is written if any routine is refused."""
    lot = json.load(open(os.path.join(a.apply, 'cells.json'), encoding='utf8'))
    dp = os.path.join(a.apply, 'draft_cells.json')
    drafts = json.load(open(dp, encoding='utf8')) if os.path.exists(dp) else {}
    old = read_tsv(a.out)
    lockp = os.path.join(pdir, 'names.lock')
    lock = load_lock(lockp)
    taken = {o['Name'].lower(): s for s, o in old.items() if o['Name']}
    taken.update({v.lower(): s for s, v in lock.items()})
    rs = scan_all(pe, starts)
    errs, plan = [], []
    for key, e in lot.items():
        s = int(key, 16)
        tag = '0x%x' % s
        if s not in old:
            errs.append('%s is no routine of routines.tsv' % tag)
            continue
        row = dict(old[s])
        nm, st = e.get('Name', ''), e.get('Status', '')
        if row['Status'] != 'to do':
            errs.append('%s is %s, not to do' % (tag, row['Status']))
        if st not in DONE:
            errs.append('%s: Status %r is not written or drafted' % (tag, st))
        if not NAME_RX.match(nm or ''):
            errs.append('%s: name %r is not [A-Za-z][A-Za-z0-9_]*' % (tag, nm))
        if row['Name'] and row['Name'] != nm:
            errs.append('%s already has the name %s (names never change)' % (tag, row['Name']))
        if taken.get(nm.lower(), s) != s:
            errs.append('%s: the name %s is taken by 0x%x' % (tag, nm, taken[nm.lower()]))
        taken[nm.lower()] = s
        if st == 'drafted':
            errs += ['%s may not be drafted: %s' % (tag, x) for x in drafted_refusals(row, rs[s])]
        if not (e.get('What it does') or '').strip():
            errs.append('%s: What it does is empty' % tag)
        bp = os.path.join(a.apply, 'bodies', '0x%x.md' % s)
        if not os.path.exists(bp):
            errs.append('%s: %s does not exist' % (tag, bp))
            continue
        body = open(bp, encoding='utf8').read().rstrip('\n').split('\n')
        dcells = drafts.get(key, {}).get('cells', {})
        for c in APPLY_CELLS + ('Rules added',):
            v = e.get(c)
            if isinstance(v, str) and any(ch in v for ch in '\n\r\t'):
                errs.append('%s: %s holds a line break or a tab (a routines.tsv cell is one line)' % (tag, c))
        for c in APPLY_CELLS:
            v = e.get(c)
            if v is None or v == '':
                v = dcells.get(c, '') if st == 'drafted' else ''
            if st == 'written' and (not v or v.startswith(DRAFT_MARK)):
                errs.append('%s: %s is empty or still a draft cell' % (tag, c))
            row[c] = v
        if e.get('Rules added'):
            gen = row['Rules'].partition(' + ')[0]
            row['Rules'] = gen + ' + ' + e['Rules added']
        row['Name'], row['Status'] = nm, st
        path = routine_path(pdir, sysdirs, row)
        if os.path.exists(path):
            _, code, _ = read_routine_file(path)
            if not body_is_scaffold(code):
                errs.append('%s: %s holds hand-written lines' % (tag, path))
        plan.append((s, row, body, e, path, dcells))
    if errs:
        for x in errs:
            print('REFUSED', x)
        raise SystemExit('%d refusals; nothing written' % len(errs))
    lines = open(a.out, encoding='utf8').read().split('\n')
    new_lock = []
    for s, row, body, e, path, dcells in plan:
        out = ['# %s %s' % (row['Address'], row['Name'])] + fact_table(row)
        out += ['', '## What it does', '', e['What it does'].strip(), '']
        if (e.get('How it is used') or '').strip():
            out += ['## How it is used', '', e['How it is used'].strip(), '']
        out += ['## Pseudocode', '', '```'] + body + ['```', '']
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf8', newline='\n').write('\n'.join(out))
        k = [i for i, ln in enumerate(lines) if ln.startswith('0x%x\t' % s)][0]
        lines[k] = '\t'.join(row[c] for c in COLUMNS)
        if s not in load_lock(lockp):
            new_lock.append('0x%x %s\n' % (s, row['Name']))
        # how far the body moved from the draft
        def unmarked(x):
            x = x.strip()
            return x[len('draft '):].strip() if x.startswith('draft ') else x
        dset = set()
        dfile = os.path.join(a.apply, 'drafts', '0x%x.md' % s)
        if os.path.exists(dfile):
            dset = {unmarked(x) for x in open(dfile, encoding='utf8').read().split('\n')}
        changed = sum(1 for x in body if x.strip() and unmarked(x) not in dset) if dset else None
        print('applied 0x%x %s (%s, %d lines%s)' % (s, row['Name'], row['Status'], len(body),
              '' if changed is None else ', %d differ from the draft' % changed))
    open(a.out, 'w', encoding='utf8', newline='\n').write('\n'.join(lines))
    with open(lockp, 'a', encoding='utf8', newline='\n') as f:
        f.writelines(new_lock)
    print('applied %d routines; run --scan, then --check' % len(plan))


CALL_RX = re.compile(r'^0x([0-9a-f]+)(?: (\S+))?$')

# ---------------------------------------------------------------- --readme: the system READMEs

README_PAGES = ('README.md', 'BUILD_ORDER.md', 'main_screen.md')     # pages --readme writes into the system folders
BATTLE_SEED = 0x4d1864
SKIPPED = ('library', 'C runtime', 'not needed')
# Calls through pointer tables (Steve, 2026-12-17): per call site, how the code picks the routine, the
# tables it picks from as (first record, record size, offset of the routine in the record, records; None:
# up to the record whose 16-bit kind at + 0x8 is 0), routines that code puts there, and the one routine
# the site calls only ('only') or never ('except'). The routines themselves are read from the exe.
PERSONALITY = 0x470b10      # personality records of player types 3 to 7, 24 bytes: name, setup, turn, + 0xc, + 0x10, message reaction
MINISTER_KINDS = 0x470b88   # minister kind records of kinds 0 to 5, 16 bytes: id, score, orders, follow-up
POINTER_CALLS = [
    ((0x43639c,), 'd[0x470ad0 + 24 x type] (0x436392-0x43639c): the turn routine of the personality record (+ 0x8), player types 3 to 7',
     [(PERSONALITY, 24, 0x8, 5)], [], {}),
    ((0x412146,), 'd[player + 0x46] (0x412146): the setup routine of the personality record (+ 0x4), which 0x4120a4 copies to player + 0x42',
     [(PERSONALITY, 24, 0x4, 5)], [], {}),
    ((0x42aee9,), 'd[0x470b1c + 24 x (type - 3)] (0x42aece-0x42aee9): the routine at + 0xc of the personality record',
     [(PERSONALITY, 24, 0xc, 5)], [], {}),
    ((0x42afdd,), 'd[0x470b20 + 24 x (type - 3)] (0x42afc5-0x42afdd): the routine at + 0x10 of the personality record',
     [(PERSONALITY, 24, 0x10, 5)], [], {}),
    ((0x43710b, 0x4371a2), 'd[0x470b24 + 24 x (type - 3)] (0x437101-0x43710b, 0x437198-0x4371a2): the message reaction of the personality record (+ 0x14)',
     [(PERSONALITY, 24, 0x14, 5)], [], {}),
    ((0x412f24,), 'd[minister slot + 0x2] (0x412f06-0x412f24): the score routine, copied from the minister kind record (+ 0x4) by 0x412de5 (0x412e37-0x412e3a), or the empty routine 0x4121f9 that 0x4120a4 puts there (0x412117)',
     [(MINISTER_KINDS, 16, 0x4, 6)], [0x4121f9], {}),
    ((0x412f2b,), 'd[minister slot + 0x6] (0x412f06-0x412f2b): the orders routine, copied from the minister kind record (+ 0x8) by 0x412de5 (0x412e3d-0x412e40), or the empty routine 0x4121f9 that 0x4120a4 puts there (0x412122)',
     [(MINISTER_KINDS, 16, 0x8, 6)], [0x4121f9], {}),
    ((0x412f32,), 'd[minister slot + 0xa] (0x412f06-0x412f32): the follow-up routine, copied from the minister kind record (+ 0xc) by 0x412de5 (0x412e43-0x412e46), or the empty routine 0x4121f9 that 0x4120a4 puts there (0x41212d)',
     [(MINISTER_KINDS, 16, 0xc, 6)], [0x4121f9], {}),
    ((0x4487d6,), 'd[0x4808e4 + 4 x event type] (0x4487cf-0x4487d6): the random event routine of types 0 to 8',
     [(0x4808e4, 4, 0, 9)], [], {}),
    ((0x436810,), 'd[0x47a8a2 + 18 x message] (0x436806-0x436810): the routine of the event message record (0x47a8a0, + 0x2), except 0x436aa8 (0x4367fb)',
     [(0x47a8a0, 18, 0x2, 98)], [], {'except': 0x436aa8}),
    ((0x436881,), 'd[0x47a8a2 + 18 x message] (0x436877-0x436881): the routine of the event message record (0x47a8a0, + 0x2), only when it is 0x436d06 (0x43686c)',
     [(0x47a8a0, 18, 0x2, 98)], [], {'only': 0x436d06}),
    ((0x44c3dd, 0x44c515), 'd[toolbar item + 0x2c] (0x44c3dd, 0x44c515): the routine of the toolbar item, from the lists 0x480c84 (world), 0x4810a4 (settlement) and 0x4814f4 (battle) of 48-byte records, each ended by an item of kind 0',
     [(0x480c84, 48, 0x2c, None), (0x4810a4, 48, 0x2c, None), (0x4814f4, 48, 0x2c, None)], [], {}),
]
# Where a path of the random draw lists leaves the main list (Steve, 2026-12-17): a call of a command routine,
# of the wait loop that pumps the window messages, of a network routine from outside the network routines,
# or of a routine of the interface, graphics or sound and video systems from a routine of another system.
PRESENTATION = {'13': 'interface', '14': 'graphics', '15': 'sound and video'}
COMMAND_ROUTINES = (0x446945, 0x4469f6)     # SendCommand, SendCommandWithText
WAIT_LOOP = 0x4411b8                        # WaitLoopMessagePump
NETWORK_PREFIXES = ('Network', 'Receive', 'WaitForNetwork')
# Game routines kept in the presentation systems (Steve, 2026-12-17: not re-filed, marked): the draw lists
# follow them as game routines, and the call trees mark them.
GAME_IN_PRESENTATION = {
    0x437021: 'posts an event message, which runs the message reactions of the computer colonies (spec .65759)',
    0x42ad8b: 'shows a diplomacy clip, then on the host runs the diplomacy reaction 0x415775 of each computer recipient '
              '(called at 0x42aee9; F33.16); game work (Steve, 2026-12-17)',
    0x4435f8: 'the colony stock totals that the budget allocator 0x412aa2 uses (F33.6); not re-filed (Steve, 2026-12-17)',
    0x44dd4f: 'the turns a technology still needs, for the colony summary 0x43f4b5 (F37.5); not re-filed (Steve, 2026-12-17)',
}
# Short draw-order lists put first (Steve, 2026-12-17): (title, root, call sites of the root that are followed
# (from, up to but not including), {call site: the one routine followed there}, the draws listed (those whose
# text starts so), words before the list).
FOCUS = {
    '9': [("One battle's own draws", 0x42f3cd, None, {}, 'battle generator',
           "The draws of one battle's own sequence, the battle generator, in call order, for the territory's main battle 0x42f3cd "
           "TerritoryMainBattleSetUpAndRun (spec .65759 gives them in words: the seed set from the battle record, then stepped in the fire "
           "steps and in the hit rolls; the tie-break of 0x42da92 never runs). The other draws a battle reaches (the message reactions on the "
           "first generator, the experience gains on the second) are in the list of all draws below; the battle step runs no sound draw, since "
           "it clears the replay flag 0x478f44 that gates them (spec .65759).")],
    '12': [("Draws of one computer turn", 0x4362ca, (0x43634e, 0x4363ac), {0x43639c: 0x411652}, '',
            "One computer colony's part of 0x4362ca GiveOrdersForAllPlayers (system 2): the calls of its per-player loop from 0x43634e "
            "up to 0x4363ac in code order, with the turn routine of player type 3, Senator Bob 0x411652, which the loop calls through "
            "d[0x470ad0 + 24 x type] at 0x43639c; the minister phases run through 0x412eef ComputerPlayerMinistersPhaseRun and its "
            "minister slots. A draw on an interface path, such as those through SendCommand's wait loop 0x4411b8, is marked.")],
}
TREE_INDENT = '  '             # call tree lines: two spaces per call level
SCREEN_GROUPED = ('13',)       # systems whose entry routines are grouped by UI doc section
MAIN_SCREEN = [(0x445199, 'Main window'), (0x444b09, 'Command switch (every menu item and key)'),
               (0x44c61f, 'Toolbar'), (0x44c3dd, 'Toolbar buttons'), (0x425ebc, 'Map area (with its mouse routines)')]
# (a routine, or a call site through a pointer table: then its routines are listed)
MAIN_SCREEN_DRAWING = [0x432dfc, 0x431c82, 0x44a66f, 0x44aed7]


def write_readmes(a, pdir, sysdirs):
    """--readme: each system folder's README.md (DESIGN.md section 2, P1 and P2 of session 150): entry
    routines, call tree and the random draws in call order, and its BUILD_ORDER.md; calls through pointer tables
    resolved from the exe; system 13's main-screen page and system 14's main-screen drawing tree
    (Steve, 2026-12-17). Reads routines.tsv, the exe, the UI doc headings and the docs files."""
    rows = read_tsv(a.out)
    head = ''
    with open(a.out, encoding='utf8') as f:
        for ln in f:
            if ln.startswith('# Spec rev'):
                head = ln[2:].split('. Made by')[0].strip()
                break
    pe = PE(a.exe)
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
    md.detail = True
    starts = set(rows)
    problems = []

    # ---- calls through pointer tables and pointer slots, read from the exe
    site_owner = {}
    for s, r in rows.items():
        for t in r['Calls'].split('; '):
            t = t.strip()
            if t.startswith('indirect@'):
                site_owner[int(t[9:], 16)] = s
    resolved = {}           # call site -> (how the routine is picked, [routines])
    table_cells = set()     # data addresses the routines were read from

    def read_table(first, size, off, count):
        out = []
        k = 0
        while (k < count) if count is not None else struct.unpack('<H', pe.bytes(first + size * k + 8, 2))[0] != 0:
            va = first + size * k + off
            v = pe.dword(va)
            if v:
                if va not in pe.relocs or v not in rows:
                    problems.append('table entry 0x%x holds 0x%x, no routine' % (va, v))
                else:
                    table_cells.add(va)
                    if v not in out:
                        out.append(v)
            k += 1
        return out

    for sites, how, tables, extra, pick in POINTER_CALLS:
        targets = []
        for t in tables:
            targets += [v for v in read_table(*t) if v not in targets]
        for v in extra:
            if v not in rows:
                problems.append('0x%x is no routine' % v)
            elif v not in targets:
                targets.append(v)
        if 'only' in pick:
            if pick['only'] not in targets:
                problems.append('0x%x is not in the table of %s' % (pick['only'], how))
            targets = [pick['only']]
        targets = [v for v in targets if v != pick.get('except')]
        for site in sites:
            if site not in site_owner:
                problems.append('0x%x is no indirect call site of routines.tsv' % site)
            resolved[site] = (how, targets)
    called_by_items = {s: [x.strip() for x in r['Called by'].split('; ')] for s, r in rows.items()}
    for site in sorted(site_owner):
        if site in resolved:
            continue
        ins = next(md.disasm(pe.bytes(site, 16), site, 1), None)
        m = re.match(r'dword ptr \[(0x[0-9a-f]+)\]$', ins.op_str) if ins else None
        if not m:
            continue
        slot = int(m.group(1), 16)
        if slot not in pe.relocs or pe.dword(slot) not in rows:
            continue
        table_cells.add(slot)
        writers = [w for w in sorted(rows) if named(rows[w]['Writes'], slot)]
        targets = [pe.dword(slot)]
        targets += [t for t in sorted(rows) if t not in targets
                    and any('ptr in 0x%x' % w in called_by_items[t] for w in writers)]
        how = 'the slot 0x%x (0x%x at load' % (slot, targets[0])
        if writers:
            how += '; written by %s' % ', '.join('0x%x' % w for w in writers)
            if len(targets) > 1:
                how += ', which hold the address of %s' % ', '.join('0x%x' % t for t in targets[1:])
        how += ')'
        resolved[site] = (how, targets)
    if problems:
        raise SystemExit('--readme: ' + '; '.join(problems))
    via = {}                # routine -> [(caller, call site, how)]
    for site, (how, targets) in sorted(resolved.items()):
        for t in targets:
            via.setdefault(t, []).append((site_owner[site], site, how))

    def children(s):
        """The callees of s in the order of its Calls cell: ('routine', c), ('table', call site) or ('indirect', call site)."""
        out = []
        for t in rows[s]['Calls'].split('; '):
            t = t.strip()
            m = re.match(r'^(?:jmp |fall )?0x([0-9a-f]+)(?: \S+)?$', t)
            if m and int(m.group(1), 16) in rows:
                out.append(('routine', int(m.group(1), 16)))
            elif t.startswith('indirect@'):
                site = int(t[9:], 16)
                out.append(('table' if site in resolved else 'indirect', site))
        return out

    def callees(s):
        """(call site or None, routine) for every routine s calls, the table routines included."""
        out = []
        for kind, c in children(s):
            if kind == 'routine':
                out.append((None, c))
            elif kind == 'table':
                out += [(c, t) for t in resolved[c][1]]
        return out

    def callers(r):
        out = []
        for t in r['Called by'].split('; '):
            m = CALL_RX.match(t.strip())
            out.append(int(m.group(1), 16) if m and int(m.group(1), 16) in rows else t.strip())
        return out

    def label(s):
        return '0x%x %s' % (s, rows[s]['Name'] or '(no name)')

    def presentation(x):
        return rows[x]['System'] in PRESENTATION and x not in GAME_IN_PRESENTATION

    def network(x):
        return rows[x]['Name'].startswith(NETWORK_PREFIXES)

    def cut(p, c):
        """The kind of path that starts where p calls c, or None when the call stays on the main list's paths."""
        if c in COMMAND_ROUTINES and p not in COMMAND_ROUTINES:
            return 'command'
        if c == WAIT_LOOP and p != WAIT_LOOP:
            return 'interface (the wait loop that pumps the window messages)'
        if network(c) and not network(p):
            return 'network'
        if presentation(c) and not presentation(p):
            return PRESENTATION[rows[c]['System']]
        return None

    seed_sites = {}

    def draws(s):
        r = rows[s]
        out = []
        rc = r['Random']
        if rc.startswith('draft: '):
            rc = rc[len('draft: '):]
        if rc and rc != 'none':
            out.append(rc)
        if named(r['Writes'], BATTLE_SEED):
            if s not in seed_sites:
                seed_sites[s] = sorted({x for x, v in scan_routine(pe, md, s, starts).refs if v == BATTLE_SEED})
            if seed_sites[s]:
                out.append('battle generator, the battle seed 0x%x at %s' % (BATTLE_SEED, ', '.join('0x%x' % x for x in seed_sites[s])))
        return out

    def path_text(path):
        """The calls that reach the last routine of path: the routines before it (the routine itself, named on its
        line, is left out unless it is the only one)."""
        return ' > '.join('0x%x' % p for p in (path[:-1] if len(path) > 1 else path))

    def where(s, sysno):
        return '' if rows[s]['System'] == sysno else ' (system %s)' % rows[s]['System']

    def file_link(s, folder):
        f = rows[s]['File']
        if not f:
            return 'no file (%s)' % rows[s]['Status']
        return '[%s](%s)' % (os.path.basename(f), os.path.basename(f) if os.path.dirname(f) == folder else '../' + f)

    # ---- the UI doc's section headings and the docs blocks that name each routine
    ui_heads = {}
    with open(a.ui, encoding='utf8') as f:
        for ln in f:
            m = re.match(r'^#{2,4} \[[^\]]+\] (U\d+(?:\.\d+)?) (.+)$', ln.rstrip('\n'))
            if m:
                ui_heads[m.group(1)] = m.group(2).strip()
    doc_blocks = {}

    def blocks_of(s):
        folder = sysdirs.get(rows[s]['System'])
        if folder not in doc_blocks:
            doc_blocks[folder] = []
            p = os.path.join(a.docs, '%s.md' % folder)
            if folder and os.path.exists(p):
                with open(p, encoding='utf8') as f:
                    uid = None
                    for ln in f:
                        h = re.match(r'^#+ (?:\[[^\]]+\] )?(U\d+(?:\.\d+)?)? ?', ln)
                        if h:
                            uid = h.group(1)
                            continue
                        m = re.match(r'^\[([^\]]+)\] (.*)$', ln.rstrip('\n'))
                        if m:
                            doc_blocks[folder].append((m.group(1), m.group(2), uid))
        tok = re.compile(r'(?<![0-9a-fx])0x%x(?![0-9a-f])' % s)
        out = []
        for bid, text, uid in doc_blocks[folder]:
            if tok.search(text):
                t = re.split(r' \(|: |\. ', text.lstrip('- '), 1)[0]
                out.append(('[%s] %s' % (bid, t[:70]), uid))
        return '%s.md' % folder, out

    def screen_of(s):
        """The UI doc section of the routine: the first UI id of its Rules cell, else the UI section of the first
        block of its system's docs file that names its address."""
        m = re.search(r'\bUI (U\d+(?:\.\d+)?)', rows[s]['Rules'])
        u = m.group(1) if m else next((uid for b, uid in blocks_of(s)[1] if uid), None)
        if not u:
            return None
        return u if u in ui_heads else u.split('.')[0] if u.split('.')[0] in ui_heads else None

    def screen_title(u):
        return '%s %s' % (u, ui_heads[u]) if u else 'Not tied to a UI doc section'

    def screen_key(u):
        return (1, ()) if u is None else (0, tuple(int(x) for x in u[1:].split('.')))

    def game_note(s, sysno):
        if s in GAME_IN_PRESENTATION and rows[s]['System'] != sysno:
            return '  [game routine kept in system %s: %s]' % (rows[s]['System'], GAME_IN_PRESENTATION[s])
        return ''

    def tree(roots, sysno, follow_all=False, heads=None, shown=None):
        """Call tree lines: each routine once, its callees in call order; a callee already shown goes into one
        line '(also calls, shown above: ...)'; without follow_all a callee of another system is a leaf."""
        L = []
        shown = set() if shown is None else shown
        named_once = set()
        hows = {}           # how a pointer-table call picks its routine -> the first call site shown with it

        def one(c, depth, above):
            cr = rows[c]
            if cr['Status'] in ('library', 'C runtime'):
                return
            if c in shown:
                if c not in above[0]:
                    above[0].append(c)
            elif not follow_all and cr['System'] != sysno:
                if c in named_once:
                    t = '0x%x' % c
                else:
                    named_once.add(c)
                    t = '%s (system %s%s)%s' % (label(c), cr['System'], '' if cr['Status'] in DONE else ', ' + cr['Status'], game_note(c, sysno))
                if t not in above[1]:
                    above[1].append(t)
            else:
                node(c, depth)

        def node(s, depth):
            r = rows[s]
            shown.add(s)
            L.append(TREE_INDENT * depth + label(s) + ('' if r['System'] == sysno else '  (system %s)' % r['System'])
                     + ('' if r['Status'] in DONE else '  [%s]' % r['Status']) + game_note(s, sysno))
            above = ([], [])
            ind = None          # the line of the indirect calls just before, which takes the next one
            for kind, c in children(s):
                if kind == 'indirect':
                    if ind is None:
                        ind = len(L)
                        L.append(TREE_INDENT * (depth + 1) + 'indirect call at 0x%x' % c)
                    else:
                        L[ind] = L[ind].replace('indirect call at', 'indirect calls at') + ', 0x%x' % c
                    continue
                ind = None
                if kind == 'table':
                    how = resolved[c][0]
                    if how in hows:     # picked as at an earlier call site: named once
                        L.append(TREE_INDENT * (depth + 1) + 'call at 0x%x through the same table or slot as at 0x%x:' % (c, hows[how]))
                    else:
                        hows[how] = c
                        L.append(TREE_INDENT * (depth + 1) + 'call at 0x%x through %s:' % (c, how))
                    above2 = ([], [])
                    for t in resolved[c][1]:
                        one(t, depth + 2, above2)
                    rest_lines(above2, depth + 2)
                else:
                    one(c, depth + 1, above)
            rest_lines(above, depth + 1)

        def rest_lines(above, depth):
            parts = []
            if above[1]:
                parts.append('(other systems: %s)' % '; '.join(above[1]))
            if above[0]:
                parts.append('(shown above: %s)' % ', '.join('0x%x' % x for x in above[0]))
            if parts:
                L.append(TREE_INDENT * depth + ' '.join(parts))

        last = object()
        for s in roots:
            if heads and heads.get(s, last) != last:
                last = heads[s]
                L.append('# ' + screen_title(last))
            if s not in shown:
                node(s, 0)
        return L, shown

    def focus_list(sysno, root, window, pick, only):
        """Draws of one path from root, in call order, each routine once; interface, graphics and sound and video
        paths are followed and marked, network paths are not followed."""
        out, notes, seen = [], [], {root}
        nfi = [0]

        def visit(s, path, mark):
            if s in seen:
                return
            seen.add(s)
            for d in draws(s):
                if d.startswith(only):
                    out.append((s, d, path, mark))
            if rows[s]['Status'] not in DONE:
                notes.append('- not followed: %s%s is %s' % (label(s), where(s, sysno), rows[s]['Status']))
                return
            for kind, c in children(s):
                if kind == 'indirect':
                    nfi[0] += 1
            for site, c in callees(s):
                go(s, c, path, mark)

        def go(s, c, path, mark):
            if rows[c]['Status'] in SKIPPED:
                return
            k = cut(s, c)
            if k == 'network':
                n = '- not followed: the network path from %s into %s%s' % (label(s), label(c), where(c, sysno))
                if n not in notes and c not in seen:
                    notes.append(n)
                return
            visit(c, path + [c], mark if mark or not k else (k, s, c))

        if window is None:
            for d in draws(root):
                if d.startswith(only):
                    out.append((root, d, [root], None))
            for site, c in callees(root):
                go(root, c, [root], None)
        else:
            for site, kind, t in sorted(scan_routine(pe, md, root, starts).calls):
                if not (window[0] <= site < window[1]):
                    continue
                if kind in ('call', 'jmp', 'fall') and t in rows:
                    go(root, t, [root], None)
                elif kind == 'indirect' and site in resolved:
                    for c in resolved[site][1]:
                        if pick.get(site, c) == c:
                            go(root, c, [root], None)
        L = []
        for i, (s, d, path, mark) in enumerate(out, 1):
            L.append('%d. %s%s: %s; reached through %s%s' % (
                i, label(s), where(s, sysno), d, path_text(path),
                '' if not mark else '; marked: %s path (0x%x calls 0x%x)' % mark))
        L += notes
        if nfi[0]:
            L.append('- not followed: %d indirect calls whose target is chosen at run time' % nfi[0])
        return L

    # ---- the system READMEs
    for sysno, folder in sorted(sysdirs.items(), key=lambda x: int(x[0])):
        mine = sorted(s for s, r in rows.items() if r['System'] == sysno and r['Status'] not in SKIPPED)
        if not mine or not os.path.isdir(os.path.join(pdir, folder)):
            continue
        stat = {}
        for s in mine:
            stat[rows[s]['Status']] = stat.get(rows[s]['Status'], 0) + 1
        entries = []
        for s in mine:
            cs = [c for c in callers(rows[s]) if isinstance(c, int)] + [c for c, site, how in via.get(s, [])]
            if not any(rows[c]['System'] == sysno for c in cs):
                entries.append(s)
        heads = None
        if sysno in SCREEN_GROUPED:
            heads = {s: screen_of(s) for s in entries}
            entries.sort(key=lambda s: (screen_key(heads[s]), s))
        L = ['# System %s: %s' % (sysno, folder[3:].replace('_', ' ').capitalize()), '',
             'Generated by rewrite/tools/pseudocode.py --readme from routines.tsv (%s); never typed. '
             'Routines of this system that are written, drafted or to do (library, C runtime and not needed ones are left out): %s.' % (
                 head, ', '.join('%s %d' % (k, v) for k, v in sorted(stat.items()))), '',
             'Record layouts: the records these routines read and write, field by field with the routines that read and write each field, '
             'are on the record-layout pages, [../layouts/README.md](../layouts/README.md) (rewrite\\pseudocode\\layouts\\).', '']
        if sysno == '13':
            L += ['Main screen: the window procedures, the command switch, the toolbar routines and the map-area mouse, each with its file and doc blocks, '
                  'are on [main_screen.md](main_screen.md); the drawing of the map area is in [../14_graphics/README.md](../14_graphics/README.md), Main-screen drawing.', '']
        L += ['## Entry routines', '',
              'Routines of this system that no routine of this system calls, directly or through a pointer table: called from another system, '
              'by a pointer, or by nobody.' + (' Grouped by screen: the UI doc section of their Rules cell, else the UI doc section of the '
                                               'first block of docs\\%s.md that names their address.' % folder if heads else ''), '']
        last = object()
        for s in entries:
            if heads and heads[s] != last:
                last = heads[s]
                L += ([] if L[-1] == '' else ['']) + ['### ' + screen_title(last), '']
            cs = callers(rows[s])
            done_ptr = {x for x in cs if isinstance(x, str) and re.match(r'^ptr@0x[0-9a-f]+$', x) and int(x[4:], 16) in table_cells}
            items = ['%s (system %s)' % (label(c), rows[c]['System']) if isinstance(c, int) else c for c in cs
                     if not (isinstance(c, str) and c in done_ptr)]
            items += ['%s (system %s) at 0x%x through %s' % (label(c), rows[c]['System'], site, how.split(' (')[0])
                      for c, site, how in via.get(s, [])]
            L.append('- %s (%s): called by %s' % (label(s), rows[s]['Status'], '; '.join(i for i in items if i != 'none found') or 'nobody'))
        games = []
        for g in sorted(GAME_IN_PRESENTATION):
            if rows[g]['System'] != sysno:
                by = sorted({s for s in mine for site, c in callees(s) if c == g})
                if by:
                    games.append('- %s (system %s): %s; called by %s' % (label(g), rows[g]['System'], GAME_IN_PRESENTATION[g], ', '.join(label(x) for x in by)))
        if games:
            L += ['', '## Game routines kept in the presentation systems', '',
                  'Routines of the interface, graphics or sound and video systems (13, 14, 15) that do game work for this system\'s routines, '
                  'marked here and in the call tree. The random draw lists follow them as game routines.', ''] + games
        L += ['', '## Call tree', '',
              'From each entry routine, its callees of this system in call order (the Calls cell, tail jumps included), each routine shown once with its '
              'subtree: under a routine, after its callees, one line names in "(other systems: ...)" its callees of other systems (with name and system the first time, '
              'then by address) and in "(shown above: ...)" the callees already shown; calls of imported functions are left out. Each call level is indented by two spaces. '
              'A line "indirect call at 0x..." (or "indirect calls at", for calls one after another) is a call whose target is chosen at run time. A call through a pointer table or slot names how the code picks '
              'the routine (the first time; after that, the call site where it was named), and the routines are read from the exe.'
              + (' The entry routines are grouped by UI doc section (lines starting with #).' if heads else ''), '', '```']
        lines, shown = tree(entries, sysno, heads=heads)
        rest = [s for s in mine if s not in shown]     # routines only reached through a circle of calls
        more = tree(rest, sysno, shown=shown)[0]
        L += lines + more + ['```']
        if sysno == '14':
            L += ['', '## Main-screen drawing', '',
                  'The drawing of the map area of the main screen, from the view routines of system 13 down to the primitives: 0x432dfc '
                  'WorldMapViewIsometricDraw and 0x431c82 WorldMapViewTopDownDraw (the world map), 0x44a66f SettlementViewDraw and 0x44aed7 '
                  'SettlementPictureMake (the settlement view). The callees of every system are followed, in the form of the call tree above; '
                  'a routine of another system than 14 carries its system.', '', '```']
            L += tree(MAIN_SCREEN_DRAWING, sysno, follow_all=True)[0] + ['```']
        # the build order on its own page, BUILD_ORDER.md (Steve, 2026-12-17), linked from the README
        title = 'System %s: %s' % (sysno, folder[3:].replace('_', ' ').capitalize())
        B = ['# %s, build order' % title, '',
             'Generated by rewrite/tools/pseudocode.py --readme from routines.tsv (%s); never typed. The routines of this system '
             '(library, C runtime and not needed ones left out); the entry routines, call tree and random draws are in [README.md](README.md).' % head, '',
             'The numbers run through all systems together: a routine calls only routines of a lower build order, in whatever system those are, '
             'except routines that call each other in a circle (they share a number). A routine that is called only through a pointer or a table '
             '(the ministers, the personality setups, the timers, the dialog procedures) does not count in its caller\'s number. '
             'Write and test in this order; a callee of a system you have not come to yet has to be written first or stand in as a stub. '
             'The routines of each number are grouped by Status.', '', '| Build order | Routines |', '| --- | --- |']
        levels = {}
        for s in mine:
            levels.setdefault(int(rows[s]['Build order'] or 0), []).append(s)
        for k in sorted(levels):
            by = {}
            for s in sorted(levels[k]):
                by.setdefault(rows[s]['Status'], []).append(label(s))
            B.append('| %d | %s |' % (k, '; '.join('%s: %s' % (st, ', '.join(v)) for st, v in sorted(by.items()))))
        L += ['', '## Build order', '',
              'The routines of this system by build order (a routine calls only routines of a lower build order), grouped by Status, '
              'are on [BUILD_ORDER.md](BUILD_ORDER.md): build order %d to %d.' % (min(levels), max(levels))]
        L += ['', '## Random draws in call order', '',
              'The draws reached from the entry routines, in the order of the call tree with the callees of other systems and the routines of '
              'pointer tables followed: first generator and second generator as the Random cells name them, and the battle generator (the battle '
              'seed 0x4d1864, where the Writes cell names it, a range of the cell not including its end, and the routine\'s own instructions refer '
              'to it: their addresses are read from the exe). A routine\'s own draws are listed before '
              'those of its callees; its Random cell gives their order and where they fall among its calls. The order is the order of the calls '
              'in the code: branches and loops decide which draws run and how often. Each routine is listed once, where it is first reached, '
              'with the path that reaches it ("reached through A > B": A calls B, which calls the routine of the line).']
        n = 0
        for title, root, window, pick, only, words in FOCUS.get(sysno, []):
            fl = focus_list(sysno, root, window, pick, only)
            n += sum(1 for x in fl if not x.startswith('-'))
            L += ['', '### ' + title, '', words + ' Draws on interface, graphics or sound and video paths are marked with the call where the path '
                  'starts; network paths are not followed.', ''] + (fl or ['No draw.'])
        main, nf, side_starts = [], [], []
        seen = set()

        def walk(s, path):
            if s in seen:
                return
            seen.add(s)
            r = rows[s]
            for d in draws(s):
                main.append((s, d, path))
            if r['Status'] not in DONE + SKIPPED:
                nf.append('- not followed: %s%s is %s (reached through %s)' % (label(s), where(s, sysno), r['Status'], path_text(path)))
                return
            for kind, c in children(s):
                if kind == 'indirect':
                    nf.append('- not followed: the indirect call at 0x%x in %s%s (the target is chosen at run time)' % (c, label(s), where(s, sysno)))
            for site, c in callees(s):
                if rows[c]['Status'] in SKIPPED:
                    continue
                k = cut(s, c)
                if k:
                    side_starts.append((c, path + [c], (k, s, c)))
                else:
                    walk(c, path + [c])
        for s in entries + rest:
            if network(s) or s in COMMAND_ROUTINES or s == WAIT_LOOP:
                side_starts.append((s, [s], ('network' if network(s) else 'command' if s != WAIT_LOOP else 'interface', s, s)))
            else:
                walk(s, [s])
        side, side_nf, side_net = [], [0], {}
        side_seen = set(seen)
        for c, path, mark in side_starts:
            if mark[0] == 'network' and mark[1] != c:
                side_net.setdefault(c, mark[1])

        def walk_side(s, path, mark):
            if s in side_seen:
                return
            side_seen.add(s)
            for d in draws(s):
                side.append((s, d, path, mark))
            if rows[s]['Status'] not in DONE:
                side_nf[0] += 1
                return
            side_nf[0] += sum(1 for kind, c in children(s) if kind == 'indirect')
            for site, c in callees(s):
                if rows[c]['Status'] in SKIPPED:
                    continue
                if cut(s, c) == 'network':
                    side_net.setdefault(c, s)
                else:
                    walk_side(c, path + [c], mark)
        for c, path, mark in side_starts:
            if mark[0] != 'network' or mark[1] == c:
                walk_side(c, path, mark)
        L += ['', '### Draws reached from the entry routines', '',
              'Every draw reached without a call of a command routine (SendCommand 0x446945, SendCommandWithText 0x4469f6), of the wait loop '
              '0x4411b8 that pumps the window messages, of a network routine (a name starting with Network, Receive or WaitForNetwork) from '
              'another routine, or of a routine of the interface, graphics or sound and video systems (13, 14, 15) from a routine of another '
              'system, and without an entry routine that is itself one of those routines; those paths are in the next list. A call that is not followed (a routine still to do, or an indirect call whose target is '
              'chosen at run time) may draw: the list names it.', '']
        for i, (s, d, path) in enumerate(main, 1):
            L.append('%d. %s%s: %s; reached through %s' % (i, label(s), where(s, sysno), d, path_text(path) if len(path) > 1 else 'an entry routine'))
        L += nf
        if not main and not nf:
            L.append('No draw.')
        L += ['', '### Draws on network, command and interface paths', '',
              'The draws reached only through the calls the list above leaves out, each with the call where its path starts (the kind of path: '
              'command, interface, graphics or sound and video, or network for an entry routine that is a network routine) and the whole path; '
              'routines listed above are not listed again. Other network paths are not followed: there a command or message from the network is applied by the Receive routine of its kind, whose draws its own '
              'system\'s README lists.', '']
        for i, (s, d, path, mark) in enumerate(side, 1):
            how = ('%s path (0x%x calls 0x%x)' % mark) if mark[1] != mark[2] else '%s path (the entry routine 0x%x is a %s routine)' % (
                mark[0], mark[1], 'wait loop' if mark[0] == 'interface' else mark[0])
            L.append('%d. %s%s: %s; %s; reached through %s' % (i, label(s), where(s, sysno), d, how, path_text(path)))
        if not side:
            L.append('No draw.')
        for c, p in side_net.items():
            L.append('- not followed: the network path into %s%s (first from %s)' % (label(c), where(c, sysno), label(p)))
        if side_nf[0]:
            L.append('- not followed on these paths: %d calls (indirect calls whose target is chosen at run time)' % side_nf[0])
        n += len(main) + len(side)
        text = '\n'.join(L).rstrip() + '\n'
        with open(os.path.join(pdir, folder, 'README.md'), 'w', encoding='utf8', newline='\n') as f:
            f.write(text)
        print('%s/README.md: %d entry routines, %d routines, %d draws, %d lines' % (folder, len(entries), len(mine), n, text.count('\n')))
        with open(os.path.join(pdir, folder, 'BUILD_ORDER.md'), 'w', encoding='utf8', newline='\n') as f:
            f.write('\n'.join(B).rstrip() + '\n')
        print('%s/BUILD_ORDER.md: %d build orders' % (folder, len(levels)))
        if sysno == '13':
            write_main_screen(os.path.join(pdir, folder, 'main_screen.md'), rows, head, folder, label, file_link, blocks_of, callees, resolved)


def write_main_screen(path, rows, head, folder, label, file_link, blocks_of, callees, resolved):
    """System 13's main-screen entry page (Steve, 2026-12-17): the window procedures, the command switch, and
    their direct callees, each with its pseudocode file and the doc blocks that name it."""
    L = ['# Main screen: entry routines (system 13)', '',
         'Generated by rewrite/tools/pseudocode.py --readme from routines.tsv (%s) and the docs files; never typed. '
         'The main window and its two child windows, the toolbar and the map area, each with its window procedure, and the command switch '
         'that every menu item and key goes through (spec F37.1, F37.6). For each routine: its pseudocode file and the blocks of its '
         'system\'s docs file (rewrite\\docs) that name its address. Under each, the routines it calls, in call order (imported functions '
         'left out). The call tree of system 13 is in [README.md](README.md); the drawing of the map area is in '
         '[../14_graphics/README.md](../14_graphics/README.md), Main-screen drawing; the record layouts are in '
         '[../layouts/README.md](../layouts/README.md).' % head]

    def line(s, lead):
        docfile, b = blocks_of(s)
        b = [x for x, uid in b]
        return '%s%s (system %s): %s%s' % (lead, label(s), rows[s]['System'], file_link(s, folder),
                                          ('; docs\\%s %s' % (docfile, ', '.join(b[:3]))) if b else '')
    for root, title in MAIN_SCREEN:
        if root in resolved:
            L += ['', '## %s' % title, '', 'The routine of each item, called at 0x%x through %s, in the order of the lists:' % (root, resolved[root][0]), '']
            L += [line(c, '- ') for c in resolved[root][1]]
            continue
        L += ['', '## %s: %s' % (title, label(root)), '', line(root, ''), '']
        seen = []
        for site, c in callees(root):
            if rows[c]['Status'] in ('library', 'C runtime') or c in seen:
                continue
            seen.append(c)
            L.append(line(c, '- ' + ('through the call at 0x%x: ' % site if site else '')))
    with open(path, 'w', encoding='utf8', newline='\n') as f:
        f.write('\n'.join(L).rstrip() + '\n')
    print('13_interface/main_screen.md: %d lines' % len(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--scan', action='store_true', help='write routines.tsv and refresh the fact tables')
    ap.add_argument('--new', nargs=2, metavar=('ADDR', 'NAME'), help='name a routine and make its file')
    ap.add_argument('--draft', nargs='+', metavar='ADDR', help='draft lines and cells for named to do routines')
    ap.add_argument('--to', metavar='DIR', help='with --draft: write the drafts to DIR (bodies\\, draft_cells.json); no name needed')
    ap.add_argument('--apply', metavar='DIR', help='put a finished lot (DIR\\cells.json, DIR\\bodies\\) into the index and the routine files')
    ap.add_argument('--check', action='store_true', help='check routines.tsv and the routine files')
    ap.add_argument('--readme', action='store_true', help="write each system folder's README.md and BUILD_ORDER.md from routines.tsv")
    ap.add_argument('--final', action='store_true', help='with --check: any to do is a difference')
    ap.add_argument('--exe', required=True)
    ap.add_argument('--inventory', required=True)
    ap.add_argument('--spec', required=True)
    ap.add_argument('--ui', required=True)
    ap.add_argument('--spec-index', help='spec_index.tsv (--check: rule ids)')
    ap.add_argument('--plan', default=os.path.join('..', 'docs', 'plan.json'), help='rewrite/docs/plan.json (--check: rule ids)')
    ap.add_argument('--data', default=os.path.join('..', 'data'), help='rewrite/data (--check: Data cells)')
    ap.add_argument('--tracker-rev', required=True)
    ap.add_argument('--out', required=True, help='routines.tsv')
    ap.add_argument('--asm', help='code.asm, for the comparisons with the linear listing')
    ap.add_argument('--docs', default=os.path.join('..', 'docs'), help='rewrite/docs (system folder names)')
    a = ap.parse_args()
    if [a.scan, bool(a.new), bool(a.draft), a.check, bool(a.apply), a.readme].count(True) != 1:
        raise SystemExit('give one of --scan, --new ADDR NAME, --draft ADDR... [--to DIR], --apply DIR, --check, --readme')
    if a.to and not a.draft:
        raise SystemExit('--to goes with --draft')
    if a.check and not a.spec_index:
        raise SystemExit('--check needs --spec-index')
    pe = PE(a.exe)
    if not pe.sha.startswith(EXE_SHA):
        raise SystemExit('not DEADLOCK.exe v1.31 (sha256 %s)' % pe.sha)
    inv = load_inventory(a.inventory)
    fun = [r for r in inv if r['layer'] == '7 Functions']
    starts = {int(r['address'], 16) for r in fun}
    diffs = []
    if len(starts) != len(fun):
        diffs.append('Function rows share an address')
    sysdirs = {}
    for fn in os.listdir(a.docs):
        m = re.match(r'^(\d\d)_.*\.md$', fn)
        if m:
            sysdirs[str(int(m.group(1)))] = fn[:-3]
    pdir = os.path.dirname(os.path.abspath(a.out))
    with open(a.spec, encoding='utf8') as f:
        srev = re.match(r'rev (\d+)', f.readline()).group(1)
    with open(a.ui, encoding='utf8') as f:
        urev = re.search(r'rev (\d+)', f.readline()).group(1)

    if a.new:
        return new_routine(pe, a, starts, sysdirs, pdir)
    if a.draft and a.to:
        return draft_to_folder(pe, a, starts)
    if a.draft:
        return draft_routines(pe, a, starts, sysdirs, pdir)
    if a.apply:
        return apply_lot(pe, a, starts, sysdirs, pdir)
    if a.readme:
        return write_readmes(a, pdir, sysdirs)
    routines = scan_all(pe, starts)
    old = read_tsv(a.out)
    for s, o in old.items():
        if o.get('Status') and o['Status'] not in STATUSES:
            diffs.append('0x%x: Status %r is not one of the design' % (s, o['Status']))
    rows = gen_columns(pe, routines, inv, old, sysdirs)
    if a.check:
        warns = []
        check_routines(pe, routines, rows, old, inv, a, sysdirs, pdir, diffs, warns)
        diffs += to_do_marks(routines, old, pdir, sysdirs, fix=False)
        diffs += windows_table_problems(pe, routines)
        for s, r in routines.items():
            for n in r.notes:
                print('note 0x%x: %s' % (s, n))
        for w in warns:
            print('warning', w)
        for d in diffs:
            print('DIFF', d)
        print('%d differences, %d warnings' % (len(diffs), len(warns)))
        sys.exit(1 if diffs else 0)

    # reports
    for s, r in routines.items():
        for n in r.notes:
            print('note 0x%x: %s' % (s, n))
    none, two, owner = coverage(pe, routines)
    for lo, hi in runs(none):
        print('no routine: 0x%x-0x%x (%d bytes) %s' % (lo, hi, hi - lo, pe.bytes(lo, min(hi - lo, 16)).hex()))
    seen = set()
    for b, s1, s2 in two:
        if (s1, s2) not in seen:
            seen.add((s1, s2))
            diffs.append('byte 0x%x in two routines: 0x%x and 0x%x' % (b, s1, s2))
    for s, r in routines.items():
        used = set()
        for lo, hi in r.spans():
            used.update(range(lo, hi))
        if hasattr(r, 'data_tail'):
            used.update(range(*r.data_tail))
        idle = [a for lo, hi in r.pieces for a in range(lo, hi) if a not in used]
        if idle:
            print('unreached 0x%x: %s' % (s, ' '.join('0x%x-0x%x %s' % (lo, hi, pe.bytes(lo, min(hi - lo, 8)).hex())
                                                     for lo, hi in runs(idle))))
        if len(r.pieces) > 1:
            print('pieces 0x%x: %s' % (s, range_cell(pe, r)[:120]))
    direct = {t for r in routines.values() for site, k, t in r.calls if k == 'call'}
    print('routines %d, Function rows %d, direct call targets %d, tail jumps %d, falls %d, '
          'switch tables %d' % (len(routines), len(fun), len(direct),
                                sum(k == 'jmp' for r in routines.values() for x, k, t in r.calls),
                                sum(k == 'fall' for r in routines.values() for x, k, t in r.calls),
                                sum(k == 'jump' for r in routines.values() for x, n, k in r.tables)))
    for t in sorted(direct - starts):
        diffs.append('call target 0x%x has no Function row' % t)
    if a.asm:
        astarts, acalls = read_asm(a.asm)
        print('code.asm: direct call targets %d' % len(acalls))
        for t in sorted(acalls ^ direct):
            diffs.append('call target 0x%x only in %s' % (t, 'code.asm' if t in acalls else 'the scan'))
        bad = sorted(s for s in starts if s not in astarts)
        print('starts code.asm misdecodes: %d' % len(bad))
        # every scan instruction must start a code.asm instruction, unless code.asm is out of step
        # there: its covering instruction began at a byte that is no scan instruction (it decoded
        # a table, data, padding or the byte before a start as code and has not yet met the scan
        # again), or objdump fused a 'wait' with the next x87 instruction
        sstart = {x: (s, ins[1]) for s, r in routines.items() for x, ins in r.insns.items()}
        asorted = sorted(astarts)
        import bisect
        why = {}
        for s, r in routines.items():
            for x in r.insns:
                if x in astarts:
                    continue
                y = asorted[bisect.bisect_left(asorted, x) - 1]
                if y in sstart and sstart[y][1] == 'wait':
                    why.setdefault('objdump fuses wait with the next x87 instruction', []).append(x)
                elif x in SHARED:
                    why.setdefault('GOG patch bytes run by two routines (SHARED)', []).append(x)
                elif y not in sstart:
                    # last instruction both listings start at, before y; code.asm must give it the
                    # scan's length, so the step was lost after it, in bytes the scan does not run
                    i = bisect.bisect_left(asorted, y)
                    while i > 0 and asorted[i] not in sstart:
                        i -= 1
                    w = asorted[i]
                    ws = routines[sstart[w][0]].insns[w][0] if w in sstart else 0
                    gap = range(w + ws, asorted[i + 1] + 1)
                    if (asorted[i + 1] == w + ws or not any(pe.bytes(w + ws, asorted[i + 1] - w - ws))) and not any(g in sstart for g in gap if g < x):
                        why.setdefault('code.asm out of step after a table, data, padding or a misdecoded start', []).append(x)
                    else:
                        diffs.append('instruction 0x%x of 0x%x: code.asm decodes 0x%x with another length' % (x, s, w))
                else:
                    diffs.append('instruction 0x%x of 0x%x: code.asm has %s at 0x%x' % (x, s, 'an instruction', y))
        for k, v in why.items():
            print('explained: %d instructions (%s)' % (len(v), k))
        # code.asm instructions inside routines that the scan does not have (code not reached)
        ok = [s for s in bad if s in routines[s].insns and not any('undecodable' in n for n in routines[s].notes)]
        print('misdecoded starts read from their first byte: %d of %d' % (len(ok), len(bad)))
        if len(ok) != len(bad):
            diffs.append('misdecoded starts not read: %s' % ' '.join('0x%x' % s for s in sorted(set(bad) - set(ok))))
    write_tsv(a.out, rows, pe, (srev, urev, a.tracker_rev))
    print('wrote %s: %d rows' % (a.out, len(rows)))
    nf = 0
    for s, row in sorted(rows.items()):
        path = routine_path(pdir, sysdirs, row)
        if path and os.path.exists(path) and replace_fact_table(path, row):
            nf += 1
    print('fact tables refreshed: %d' % nf)
    print('to do marks set right in %d files' % to_do_marks(routines, rows, pdir, sysdirs, fix=True))
    for d in diffs:
        print('DIFF', d)
    print('%d differences' % len(diffs))
    sys.exit(1 if diffs else 0)



def new_routine(pe, a, starts, sysdirs, pdir):
    """--new ADDR NAME: set the Name cell, add it to names.lock, make the routine file."""
    s = int(a.new[0], 16)
    nm = a.new[1]
    old = read_tsv(a.out)
    if s not in old:
        raise SystemExit('0x%x is no routine of routines.tsv' % s)
    row = old[s]
    if row['Name']:
        raise SystemExit('0x%x already has the name %s (names never change)' % (s, row['Name']))
    if not NAME_RX.match(nm):
        raise SystemExit('a name is [A-Za-z][A-Za-z0-9_]*')
    if any(o['Name'].lower() == nm.lower() for o in old.values()):
        raise SystemExit('the name %s is taken' % nm)
    lockp = os.path.join(pdir, 'names.lock')
    lock = load_lock(lockp)
    if any(v.lower() == nm.lower() for v in lock.values()) or s in lock:
        raise SystemExit('names.lock already has 0x%x or %s' % (s, nm))
    row['Name'] = nm
    path = routine_path(pdir, sysdirs, row)
    if os.path.exists(path):
        raise SystemExit('%s exists' % path)
    rs = scan_all(pe, starts)
    # the Name cell, changed in place (the other cells stay as the last --scan wrote them)
    lines = open(a.out, encoding='utf8').read().split('\n')
    k = [i for i, ln in enumerate(lines) if ln.startswith('0x%x\t' % s)]
    p = lines[k[0]].split('\t')
    p[1] = nm
    lines[k[0]] = '\t'.join(p)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf8', newline='\n').write(scaffold(pe, rs[s], row))
    open(a.out, 'w', encoding='utf8', newline='\n').write('\n'.join(lines))
    with open(lockp, 'a', encoding='utf8', newline='\n') as f:
        f.write('0x%x %s\n' % (s, nm))
    print('named 0x%x %s; wrote %s' % (s, nm, path))


if __name__ == '__main__':
    main()
