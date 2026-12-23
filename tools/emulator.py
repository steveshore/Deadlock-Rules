# Emulator harness (review step 3; designed by a top-level reviewer in session 175, design in rewrite\review\EMULATOR_DESIGN.md):
# runs one routine of DEADLOCK.exe v1.31 in Unicorn and compares it with the routine's formula function
# written from its pseudocode (rewrite\tests\<system folder>\0xADDR_Name.py); the vectors go to the .json beside it.
#
#   (cd rewrite\tools) python -I -X utf8 emulator.py run ..\tests\<system>\0xADDR_Name.py [--runs N] [--seed S] [--no-write] [--exe PATH]
#   python -I -X utf8 emulator.py replay ..\tests\<system>\0xADDR_Name.json [--exe PATH]
# The exe: --exe, else the environment variable DEADLOCK_EXE, else the work folder copy
# (C:\Users\thest\Desktop\Deadlock Work\DEADLOCK.exe); run needs it. When it is not there, replay runs each vector's
# inputs through the formula file beside the vector file instead of the exe's code, on the DATA section's initial
# bytes from rewrite\data\data_section.json (written by data_section.py), and compares with the expected outputs.
# Needs unicorn (2.1.4) and capstone; imports pseudocode.py from this folder.
import sys
sys.dont_write_bytecode = True
import os, re, json, glob, struct, hashlib, random, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
REWRITE = os.path.dirname(HERE)
EXE = os.environ.get('DEADLOCK_EXE', r'C:\Users\thest\Desktop\Deadlock Work\DEADLOCK.exe')
DATA_SECTION = os.path.join(REWRITE, 'data', 'data_section.json')   # the memory when the exe is not there
TESTS = os.path.join(REWRITE, 'tests')
sys.path.insert(0, os.path.join(REWRITE, 'tools'))
import pseudocode as P                         # class PE, read_tsv

from unicorn import (Uc, UcError, UC_ARCH_X86, UC_MODE_32, UC_HOOK_MEM_WRITE, UC_HOOK_MEM_READ,
                     UC_HOOK_BLOCK, UC_HOOK_MEM_READ_UNMAPPED, UC_HOOK_MEM_WRITE_UNMAPPED,
                     UC_ERR_FETCH_UNMAPPED)
from unicorn.x86_const import *

HARNESS_VERSION = 1
PAGE = 0x1000
STACK_BASE, STACK_SIZE = 0x0FE00000, 0x100000
STACK_ENTRY = STACK_BASE + STACK_SIZE - 0x1000      # esp at the routine's first instruction
HEAP_BASE, HEAP_SIZE = 0x20000000, 0x400000         # records first, then blocks the fake allocators give
HEAP_ALLOCATOR = HEAP_BASE + 0x200000
# The fs segment (thread block) is not set up: only the C runtime's start-up and exception code uses it.
TRAP_IMPORT = 0x70000000                            # not mapped: import slot k points at TRAP_IMPORT + 4k
TRAP_STUB = 0x70100000                              # not mapped: stubbed game routine k jumps to TRAP_STUB + 16k
SENTINEL = 0x70200000                               # not mapped: the return address of the routine under test
STACK_FILL = 0xCD                                   # value of never-written stack bytes
ENTRY_REGISTERS = {'eax': 0xA0A0A0A0, 'ecx': 0xC1C1C1C1, 'edx': 0xD2D2D2D2, 'ebx': 0xB3B3B3B3,
                   'esi': 0x51515151, 'edi': 0xD1D1D1D1, 'ebp': 0xB9B9B9B9}
REGISTER = {'eax': UC_X86_REG_EAX, 'ecx': UC_X86_REG_ECX, 'edx': UC_X86_REG_EDX, 'ebx': UC_X86_REG_EBX,
            'esi': UC_X86_REG_ESI, 'edi': UC_X86_REG_EDI, 'ebp': UC_X86_REG_EBP, 'esp': UC_X86_REG_ESP}
GENERATORS = {0x440696: 'first', 0x4636fc: 'second', 0x4636e0: 'second short'}
FIRST_SEED, SECOND_SEED = 0x4dd924, 0x4b3e44        # 4 bytes; 8 bytes (lower half first)
DEFAULT_FIRST_SEED, DEFAULT_SECOND_SEED = 0x1D2C3B4A, 0x0123456789ABCDEF
BLOCK_LIMIT = 2_000_000                             # basic blocks per run before "limit"
TYPES = {'u8': ('<B', 1), 'i8': ('<b', 1), 'u16': ('<H', 2), 'i16': ('<h', 2), 'u32': ('<I', 4),
         'i32': ('<i', 4), 'ptr': ('<I', 4)}


class Any:
    """A call-log argument the formula does not predict (a pointer into the stack)."""
    def __repr__(self):
        return 'ANY'


ANY = Any()


def u32(x):
    return x & 0xffffffff


def i32(x):
    x &= 0xffffffff
    return x - 0x100000000 if x & 0x80000000 else x


def sx8(x):
    x &= 0xff
    return x - 0x100 if x & 0x80 else x


def sx16(x):
    x &= 0xffff
    return x - 0x10000 if x & 0x8000 else x


def quotient(a, b):
    """Signed division as idiv does it: rounds toward zero."""
    q = abs(a) // abs(b)
    return q if (a < 0) == (b < 0) else -q


def remainder(a, b):
    """Signed remainder as idiv gives it: the sign of the dividend."""
    return a - b * quotient(a, b)


HELPERS = {'u32': u32, 'i32': i32, 'sx8': sx8, 'sx16': sx16, 'quotient': quotient,
           'remainder': remainder, 'ANY': ANY}


def encode(kind, value):
    if kind == 'bytes':
        return bytes.fromhex(value)
    if kind == 'text':
        return value.encode('latin-1') + b'\0'
    fmt, size = TYPES[kind]
    return (value & ((1 << (8 * size)) - 1)).to_bytes(size, 'little')


# ---------------------------------------------------------------- the routine's row

ARGUMENT_RX = re.compile(r'(\w+):(\w+)@(?:\[ebp\+(0x[0-9a-f]+|\d+)\]|(e[a-ds][xip]))')


class Row:
    def __init__(self, cells):
        self.cells = cells
        self.address = int(cells['Address'], 16)
        self.name = cells['Name']
        self.system = cells['System']
        arguments = cells['Arguments'].replace('draft: ', '')
        m = re.match(r'stdcall ret (0x[0-9a-f]+|\d+)', arguments)
        self.removes = int(m.group(1), 0) if m else 0       # bytes of arguments the routine removes
        self.arguments = []                                  # (name, type, stack offset from ebp or None, register or None)
        for name, kind, offset, register in ARGUMENT_RX.findall(arguments):
            self.arguments.append((name, kind, int(offset, 0) if offset else None, register or None))
        stack = [a[2] for a in self.arguments if a[2] is not None]
        self.stack_slots = max(self.removes // 4, (max(stack) - 4) // 4 if stack else 0)
        m = re.match(r'(\w+)@(eax|ax|al)\b', cells['Returns'])
        self.return_type = m.group(1) if m else None
        self.pieces = [(int(a, 16), int(b, 16)) for a, b in re.findall(r'(0x[0-9a-f]+)-(0x[0-9a-f]+) \d+', cells['Range'])]
        self.sha256 = cells['Range'].split('sha256:')[1]

    def inside(self, address):
        return any(lo <= address < hi for lo, hi in self.pieces)


def folder_of_system(system):
    for d in os.listdir(os.path.join(REWRITE, 'pseudocode')):
        if re.match(r'%02d_' % int(system), d):
            return d
    raise SystemExit('no folder for system %s' % system)


# ---------------------------------------------------------------- fake imports

def c_string(read, address):
    out = bytearray()
    while True:
        b = read(address + len(out), 1)[0]
        if b == 0:
            return bytes(out)
        out.append(b)


def format_wsprintf(read, fmt, next_argument):
    out, i = bytearray(), 0
    while i < len(fmt):
        c = fmt[i:i + 1]
        if c != b'%':
            out += c
            i += 1
            continue
        m = re.match(rb'%([-0#]*)(\d*)(?:\.(\d+))?(l|h)?([dsucxXi%])', fmt[i:])
        if not m:
            raise NotRunnable('wsprintfA format not handled: %r' % fmt)
        flags, width, precision, _, conversion = m.groups()
        i += m.end()
        if conversion == b'%':
            out += b'%'
            continue
        v = next_argument()
        if conversion in b'di':
            s = b'%d' % i32(v)
        elif conversion == b'u':
            s = b'%d' % v
        elif conversion in b'xX':
            s = (b'%x' if conversion == b'x' else b'%X') % v
        elif conversion == b'c':
            s = bytes([v & 0xff])
        else:
            s = c_string(read, v)
            if precision:
                s = s[:int(precision)]
        w = int(width) if width else 0
        if b'-' in flags:
            s = s.ljust(w)
        elif b'0' in flags and conversion != b's':
            s = (b'-' + s[1:].rjust(w - 1, b'0')) if s.startswith(b'-') else s.rjust(w, b'0')
        else:
            s = s.rjust(w)
        out += s
    return bytes(out)


class NotRunnable(Exception):
    pass


def fake_lstrlen(machine, a):
    return len(c_string(machine.read, a[0]))


def fake_lstrcpy(machine, a):
    machine.write_as_routine(a[0], c_string(machine.read, a[1]) + b'\0')
    return a[0]


def fake_lstrcat(machine, a):
    machine.write_as_routine(a[0] + len(c_string(machine.read, a[0])), c_string(machine.read, a[1]) + b'\0')
    return a[0]


def fake_lstrcmp(machine, a):
    x, y = c_string(machine.read, a[0]), c_string(machine.read, a[1])
    return u32((x > y) - (x < y))


def fake_wsprintf(machine, a):
    esp = machine.uc.reg_read(UC_X86_REG_ESP)
    position = [esp + 12]

    def next_argument():
        v = struct.unpack('<I', machine.read(position[0], 4))[0]
        position[0] += 4
        return v
    text = format_wsprintf(machine.read, c_string(machine.read, a[1]), next_argument)
    machine.write_as_routine(a[0], text + b'\0')
    return len(text)


def fake_allocate(size_index):
    def fake(machine, a):
        size = (a[size_index] + 15) & ~15
        address = machine.allocator
        if address + size > HEAP_BASE + HEAP_SIZE:
            raise NotRunnable('fake heap is full')
        machine.allocator += size
        return address                      # the bytes are zero (the heap is restored before each run)
    return fake


# import -> (bytes of arguments the function removes (stdcall) or None (cdecl), arguments read, fake)
FAKE_IMPORTS = {
    'KERNEL32.lstrlenA': (4, 1, fake_lstrlen),
    'KERNEL32.lstrcpyA': (8, 2, fake_lstrcpy),
    'KERNEL32.lstrcatA': (8, 2, fake_lstrcat),
    'KERNEL32.lstrcmpA': (8, 2, fake_lstrcmp),
    'USER32.wsprintfA': (None, 2, fake_wsprintf),
    'KERNEL32.GlobalAlloc': (8, 2, fake_allocate(1)),
    'KERNEL32.GlobalFree': (4, 1, lambda machine, a: 0),
    'KERNEL32.VirtualAlloc': (16, 4, fake_allocate(1)),
    'KERNEL32.VirtualFree': (12, 3, lambda machine, a: 1),
}


# ---------------------------------------------------------------- the case: memory both sides start from

def record_addresses(case):
    """Records are laid out in the heap in the order the case names them, 16-byte aligned."""
    out, address = {}, HEAP_BASE
    for name, record in case.get('records', {}).items():
        out[name] = address
        address += (record['size'] + 15) & ~15
    if address > HEAP_ALLOCATOR:
        raise SystemExit('records do not fit the heap')
    return out

def argument_value(value, records):
    if isinstance(value, dict):
        return records[value['record']] + value.get('offset', 0)
    return u32(value)


def case_pokes(case):
    """(address, bytes) of everything the case sets; memory not named keeps the exe's initial value,
    record bytes not named are 0."""
    records = record_addresses(case)
    out = [(FIRST_SEED, encode('u32', case['first_seed'])),
           (SECOND_SEED, (case['second_seed'] & (2 ** 64 - 1)).to_bytes(8, 'little'))]
    for address, kind, value in case.get('globals', []):
        if isinstance(value, dict):
            value = argument_value(value, records)
        out.append((int(address, 16) if isinstance(address, str) else address, encode(kind, value)))
    for name, record in case.get('records', {}).items():
        for field in record.get('fields', []):
            offset, kind, value = field[:3]
            if isinstance(value, list):          # [offset, type, [values], stride]: one value every stride bytes
                stride = field[3] if len(field) > 3 else TYPES[kind][1]
                for k, v in enumerate(value):
                    out.append((records[name] + offset + k * stride, encode(kind, v)))
                continue
            if isinstance(value, dict):          # {"record": name}: the address of another record
                value = argument_value(value, records)
            out.append((records[name] + offset, encode(kind, value)))
    return out


def complete_case(case):
    case.setdefault('first_seed', DEFAULT_FIRST_SEED)
    case.setdefault('second_seed', DEFAULT_SECOND_SEED)
    case.setdefault('arguments', {})
    for entry in case.get('globals', []):
        if not isinstance(entry[0], str):
            entry[0] = '0x%x' % entry[0]
    return case


def place_text(address, records, case):
    for name, base in records.items():
        if base <= address < base + case['records'][name]['size']:
            return '%s+0x%x' % (name, address - base)
    return '0x%x' % address


def runs_of(byte_map, records, case):
    """{address: byte} -> [[place, hex bytes]] with neighbouring bytes joined."""
    out, start, previous, data = [], None, None, bytearray()
    for address in sorted(byte_map):
        if start is None or address != previous + 1:
            if start is not None:
                out.append([place_text(start, records, case), data.hex()])
            start, data = address, bytearray()
        data.append(byte_map[address])
        previous = address
    if start is not None:
        out.append([place_text(start, records, case), data.hex()])
    return out


# ---------------------------------------------------------------- the machine (the exe's own code)

class Machine:
    def __init__(self):
        self.pe = pe = P.PE(EXE)
        if not pe.sha.startswith(P.EXE_SHA):
            raise SystemExit('DEADLOCK.exe: wrong SHA-256')
        self.rows = {a: Row(c) for a, c in P.read_tsv(os.path.join(REWRITE, 'pseudocode', 'routines.tsv')).items()}
        self.starts = set(self.rows)
        lo = pe.base
        hi = max(s[1] + max(s[2], s[4]) for s in pe.sections)
        hi = (hi + PAGE - 1) & ~(PAGE - 1)
        image = bytearray(hi - lo)
        image[:PAGE] = pe.data[:PAGE]
        for name, va, vsize, raw, rsize in pe.sections:
            n = min(rsize, vsize) if vsize else rsize
            image[va - lo:va - lo + n] = pe.data[raw:raw + n]
        self.import_of_trap = {}
        for k, (slot, name) in enumerate(sorted(pe.imports.items())):
            image[slot - lo:slot - lo + 4] = struct.pack('<I', TRAP_IMPORT + 4 * k)
            self.import_of_trap[TRAP_IMPORT + 4 * k] = name
        self.image_lo, self.image_hi = lo, hi
        self.regions = {lo: bytes(image), STACK_BASE: bytes([STACK_FILL]) * STACK_SIZE,
                        HEAP_BASE: bytes(HEAP_SIZE)}
        self.image = self.regions[lo]
        self.uc = uc = Uc(UC_ARCH_X86, UC_MODE_32)
        for base, data in self.regions.items():
            uc.mem_map(base, len(data))
            uc.mem_write(base, data)
        self.dirty = set()
        uc.hook_add(UC_HOOK_MEM_WRITE, self._on_write)
        uc.hook_add(UC_HOOK_MEM_READ, self._on_stack_read, begin=STACK_BASE, end=STACK_BASE + STACK_SIZE - 1)
        uc.hook_add(UC_HOOK_BLOCK, self._on_block)
        uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED | UC_HOOK_MEM_WRITE_UNMAPPED, self._on_unmapped)

    # -- memory
    def read(self, address, size):
        return bytes(self.uc.mem_read(address, size))

    def poke(self, address, data):
        """A write by the harness (setting up the case); not part of the routine's writes."""
        self.uc.mem_write(address, data)
        for page in range(address & ~(PAGE - 1), address + len(data), PAGE):
            self.dirty.add(page)

    def write_as_routine(self, address, data):
        """A write by a fake import: counts as a write of the routine."""
        self.poke(address, data)
        if not STACK_BASE <= address < STACK_BASE + STACK_SIZE:
            self.written.update(range(address, address + len(data)))
        else:
            self.stack_written.update(range(address, address + len(data)))

    def restore(self):
        for page in self.dirty:
            for base, data in self.regions.items():
                if base <= page < base + len(data):
                    self.uc.mem_write(page, data[page - base:page - base + PAGE])
        self.dirty = set()

    # -- hooks
    def _on_write(self, uc, access, address, size, value, user):
        self.dirty.add(address & ~(PAGE - 1))
        self.dirty.add((address + size - 1) & ~(PAGE - 1))
        if STACK_BASE <= address < STACK_BASE + STACK_SIZE:
            self.stack_written.update(range(address, address + size))
        else:
            self.written.update(range(address, address + size))
            if self.image_lo <= address < self.pe.code_hi:
                self.notes.add('writes into the code section at 0x%x' % address)

    def _on_stack_read(self, uc, access, address, size, value, user):
        if address < STACK_ENTRY and address not in self.stack_written:
            eip = uc.reg_read(UC_X86_REG_EIP)
            if uc.mem_read(eip, 1) == b'\x59':      # pop ecx: Borland's way of dropping a local, the value is not used
                return
            self.notes.add('reads a stack byte it never wrote: instruction 0x%x'
                           % uc.reg_read(UC_X86_REG_EIP))

    def _on_unmapped(self, uc, access, address, size, value, user):
        self.fault = 'memory outside the machine at 0x%x, instruction 0x%x' % (address, uc.reg_read(UC_X86_REG_EIP))
        return False

    def _on_block(self, uc, address, size, user):
        self.blocks += 1
        if self.blocks > BLOCK_LIMIT:
            self.limit = True
            uc.emu_stop()
        # a frame has returned once the stack pointer is above its entry value (its return address popped):
        # drop it at the first block after the return, so a later callee's draws are not credited to an
        # earlier call site (session 175 fix; the old rule dropped frames only at a routine start)
        esp = uc.reg_read(UC_X86_REG_ESP)
        calls = self.call_stack
        while calls and calls[-1][0] < esp:
            calls.pop()
        if address in self.starts:
            while calls and calls[-1][0] <= esp:
                calls.pop()
            calls.append((esp, struct.unpack('<I', uc.mem_read(esp, 4))[0], address))
            if address in GENERATORS and len(calls) > 1:
                self.draws.append([GENERATORS[address], self.site_text(calls[1][1])])

    def site_text(self, return_address):
        """The call instruction in the routine under test (call rel32 is 5 bytes)."""
        if self.read(return_address - 5, 1) == b'\xe8':
            return '0x%x' % (return_address - 5)
        return 'before 0x%x' % return_address

    # -- one run
    def run(self, row, case, stubs=None):
        uc = self.uc
        stubs = stubs or {}
        self.restore()
        self.written, self.stack_written, self.notes = set(), set(), set()
        self.draws, self.calls, self.call_stack = [], [], []
        self.blocks, self.limit, self.fault = 0, False, None
        self.allocator = HEAP_ALLOCATOR
        records = record_addresses(case)
        for address, data in case_pokes(case):
            self.poke(address, data)
        trap_of_stub = {}
        for k, address in enumerate(sorted(stubs)):
            trap = TRAP_STUB + 16 * k
            trap_of_stub[trap] = address
            self.poke(address, b'\xe9' + struct.pack('<i', trap - (address + 5)))
        values = []
        for _ in range(case.get('repeat', 1)):      # 'repeat': the routine is called again on the memory it left
            self.call_stack = []
            # registers and the stack frame of the call
            for name, value in ENTRY_REGISTERS.items():
                uc.reg_write(REGISTER[name], value)
            frame = [SENTINEL] + [0] * row.stack_slots
            unknown = set(case['arguments']) - {a[0] for a in row.arguments}
            if unknown:
                raise SystemExit('0x%x: the case names arguments the Arguments cell lacks: %s' % (row.address, sorted(unknown)))
            for name, kind, offset, register in row.arguments:
                value = argument_value(case['arguments'].get(name, 0), records)
                if register:
                    uc.reg_write(REGISTER[register], value)
                else:
                    frame[(offset - 4) // 4] = value
            self.poke(STACK_ENTRY, struct.pack('<%dI' % len(frame), *frame))
            uc.reg_write(UC_X86_REG_ESP, STACK_ENTRY)
            uc.reg_write(UC_X86_REG_EFLAGS, 0x202)
            outcome, pc = None, row.address
            while outcome is None:
                try:
                    uc.emu_start(pc, 0)
                except UcError as error:
                    eip = uc.reg_read(UC_X86_REG_EIP)
                    esp = uc.reg_read(UC_X86_REG_ESP)
                    if error.errno != UC_ERR_FETCH_UNMAPPED or self.fault:
                        outcome = 'fault: ' + (self.fault or '%s at instruction 0x%x' % (error, eip))
                    elif eip == SENTINEL:
                        outcome = 'returned'
                    elif eip in self.import_of_trap or eip in trap_of_stub:
                        return_address, = struct.unpack('<I', self.read(esp, 4))
                        try:
                            pc = self._outside_call(eip, esp, return_address, trap_of_stub, stubs)
                        except NotRunnable as why:
                            outcome = 'not runnable on its own: %s' % why
                    else:
                        outcome = 'fault: jump to 0x%x' % eip
                else:
                    outcome = 'limit: more than %d blocks' % BLOCK_LIMIT if self.limit else 'fault: the emulator stopped at 0x%x' % uc.reg_read(UC_X86_REG_EIP)
            if outcome == 'returned':
                eax = uc.reg_read(UC_X86_REG_EAX)
                values.append(eax)
                esp = uc.reg_read(UC_X86_REG_ESP)
                if esp != STACK_ENTRY + 4 + row.removes:
                    self.notes.add('removes %d bytes of arguments, the Arguments cell says %d'
                                   % (esp - STACK_ENTRY - 4, row.removes))
                for name in ('ebx', 'esi', 'edi', 'ebp'):
                    if uc.reg_read(REGISTER[name]) != ENTRY_REGISTERS[name]:
                        self.notes.add('does not keep %s' % name)
            if outcome != 'returned':
                break
        result = {'outcome': outcome, 'returns': None, 'draws': self.draws, 'calls': self.calls, 'eax': values}
        # a write that faulted on unmapped memory is in self.written but has no byte to read (session 175 fix)
        result['written'] = {}
        for a in self.written:
            try:
                result['written'][a] = self.read(a, 1)[0]
            except UcError:
                pass
        result['first_seed_after'] = struct.unpack('<I', self.read(FIRST_SEED, 4))[0]
        result['second_seed_after'] = struct.unpack('<Q', self.read(SECOND_SEED, 8))[0]
        result['notes'] = sorted(self.notes)
        return result

    def _outside_call(self, eip, esp, return_address, trap_of_stub, stubs):
        uc = self.uc
        site = self.site_text(return_address) if self.read(return_address - 5, 1) == b'\xe8' else 'before 0x%x' % return_address
        if eip in trap_of_stub:
            address = trap_of_stub[eip]
            callee = self.rows[address]
            count = callee.stack_slots
            arguments = list(struct.unpack('<%dI' % count, self.read(esp + 4, 4 * count))) if count else []
            answer = stubs[address]
            value = answer(arguments) if callable(answer) else answer
            self.calls.append(['0x%x' % address, arguments])
            removes = callee.removes
        else:
            name = self.import_of_trap[eip]
            if name not in FAKE_IMPORTS:
                raise NotRunnable('it reaches the Windows function %s (call %s)' % (name, site))
            removes, count, fake = FAKE_IMPORTS[name]
            arguments = list(struct.unpack('<%dI' % count, self.read(esp + 4, 4 * count)))
            value = fake(self, arguments)
            removes = removes or 0
        if value is not None:
            uc.reg_write(UC_X86_REG_EAX, u32(value))
        uc.reg_write(UC_X86_REG_ESP, esp + 4 + removes)
        return return_address


class DataSectionImage:
    """Stands in for the Machine when the exe is not there: the DATA section's initial bytes from
    rewrite\\data\\data_section.json, the rest of the section 0, and the two numbers the formulas read out of the code (code_constants). The rest of the
    code and the other sections are not there,
    so only the formula side runs (replay_without_exe)."""

    def __init__(self, path=DATA_SECTION):
        if not os.path.exists(path):
            raise SystemExit('neither the exe (%s) nor %s is there' % (EXE, path))
        whole = json.load(open(path, encoding='utf8'))
        document = whole['data_section']
        self.code_constants = {int(c['address'], 16) + k: b for c in whole.get('code_constants', [])
                               for k, b in enumerate(bytes.fromhex(c['bytes']))}
        lo = int(document['address'], 16)
        image = bytearray(int(document['end'], 16) - lo)
        filled = 0
        for line in document['lines']:
            address, hex_bytes = line.split()
            data = bytes.fromhex(hex_bytes)
            if int(address, 16) != lo + filled:
                raise SystemExit('%s: line %s is out of order' % (path, address))
            image[filled:filled + len(data)] = data
            filled += len(data)
        if (lo + filled != int(document['initial_bytes_end'], 16)
                or hashlib.sha256(image[:filled]).hexdigest() != document['initial_bytes_sha256']):
            raise SystemExit('%s: the bytes differ from its SHA-256 or its end' % path)
        self.exe_sha256 = document['exe_sha256']
        self.image, self.image_lo = bytes(image), lo
        self.rows = {a: Row(c) for a, c in P.read_tsv(os.path.join(REWRITE, 'pseudocode', 'routines.tsv')).items()}


# ---------------------------------------------------------------- the model (the formula's memory)

class ModelFault(Exception):
    pass


class Model:
    """Memory as the formula sees it: the exe's initial image, the case's values over it, and the
    formula's own writes over those. Addresses are the machine's addresses."""

    def __init__(self, harness, case, stubs):
        self.harness = harness
        self.image, self.image_lo = harness.machine.image, harness.machine.image_lo
        self.records = record_addresses(case)
        self.initial, self.written = {}, {}
        for address, data in case_pokes(case):
            for k, b in enumerate(data):
                self.initial[address + k] = b
        self.stubs = stubs
        self.draws, self.calls = [], []
        self.depth, self.site = 0, None

    def byte(self, address):
        b = self.written.get(address)
        if b is None:
            b = self.initial.get(address)
        if b is None:
            if self.image_lo <= address < self.image_lo + len(self.image):
                return self.image[address - self.image_lo]
            if HEAP_BASE <= address < HEAP_BASE + HEAP_SIZE:
                return 0
            b = getattr(self.harness.machine, 'code_constants', {}).get(address)
            if b is None:
                raise ModelFault('memory outside the machine at 0x%x' % address)
        return b

    def bytes(self, address, size):
        return bytes(self.byte(address + k) for k in range(size))

    def set_bytes(self, address, data):
        for k, b in enumerate(data):
            self.written[address + k] = b

    def u8(self, a): return self.byte(a)
    def i8(self, a): return sx8(self.byte(a))
    def u16(self, a): return int.from_bytes(self.bytes(a, 2), 'little')
    def i16(self, a): return sx16(self.u16(a))
    def u32(self, a): return int.from_bytes(self.bytes(a, 4), 'little')
    def i32(self, a): return i32(self.u32(a))
    def set_u8(self, a, v): self.set_bytes(a, encode('u8', v))
    def set_u16(self, a, v): self.set_bytes(a, encode('u16', v))
    def set_u32(self, a, v): self.set_bytes(a, encode('u32', v))

    def text(self, address):
        return c_string(self.bytes, address).decode('latin-1')

    def call(self, address, *arguments, site=None):
        """A call of another game routine at the instruction `site` of the calling routine:
        the callee's formula runs, or the test's stub answers."""
        top = self.depth == 0
        if top:
            self.site = '0x%x' % site if site is not None else None
        if address in self.stubs:
            answer = self.stubs[address]
            logged = [a if a is ANY else u32(a) for a in arguments]
            self.calls.append(['0x%x' % address, logged])
            return answer([0 if a is ANY else a for a in logged]) if callable(answer) else answer
        if address in GENERATORS:
            self.draws.append([GENERATORS[address], self.site])
        self.depth += 1
        try:
            return self.harness.formula_module(address).formula(self, *arguments)
        finally:
            self.depth -= 1


# ---------------------------------------------------------------- the comparison

class Harness:
    def __init__(self):
        self.with_exe = os.path.exists(EXE)
        self.machine = Machine() if self.with_exe else DataSectionImage()
        self.modules = {}

    def formula_module(self, address, path=None):
        if address not in self.modules:
            if path is None:
                found = glob.glob(os.path.join(TESTS, '*', '0x%x_*.py' % address))
                if not found:
                    raise SystemExit('no formula file for the callee 0x%x: write it first or stub the call' % address)
                path = found[0]
            spec = importlib.util.spec_from_file_location('formula_0x%x' % address, path)
            module = importlib.util.module_from_spec(spec)
            module.__dict__.update(HELPERS)
            spec.loader.exec_module(module)
            if module.ADDRESS != address:
                raise SystemExit('%s: ADDRESS is not 0x%x' % (path, address))
            self.modules[address] = module
        return self.modules[address]

    def check_bytes(self, row):
        data = b''.join(self.machine.pe.bytes(lo, hi - lo) for lo, hi in row.pieces)
        if hashlib.sha256(data).hexdigest() != row.sha256:
            raise SystemExit('0x%x: the bytes in the exe differ from the Range cell' % row.address)

    def expected(self, row, case, stubs):
        """Run the exe's code; the result in the vector file's form."""
        r = self.machine.run(row, case, stubs)
        records = record_addresses(case)
        size = TYPES[row.return_type][1] if row.return_type else 4
        out = {'outcome': r['outcome'],
               'returns': None,
               'writes': runs_of(r['written'], records, case),
               'first_seed_after': r['first_seed_after'], 'second_seed_after': r['second_seed_after'],
               'draws': r['draws'],
               # a stubbed call's argument that points into a record is shown as record+offset
               'calls': [[address, [place_text(v, records, case) if HEAP_BASE <= v < HEAP_ALLOCATOR else v
                                    for v in arguments]] for address, arguments in r['calls']]}
        if r['outcome'] == 'returned' and row.return_type:
            values = [v & ((1 << 8 * size) - 1) for v in r['eax']]
            out['returns'] = values if 'repeat' in case else values[0]
        return out, r

    def compare(self, row, case, module, stubs):
        """Returns (expected, differences, notes)."""
        expected, raw = self.expected(row, case, stubs)
        differences = []
        model = Model(self, case, stubs)
        records = model.records
        arguments = [argument_value(case['arguments'].get(a[0], 0), records) for a in row.arguments]
        signed = [i32(v) if a[1].startswith('i') else v for v, a in zip(arguments, row.arguments)]
        values, outcome = [], 'returned'
        try:
            for _ in range(case.get('repeat', 1)):
                values.append(module.formula(model, *signed))
        except ModelFault as why:
            outcome = 'fault: %s' % why
        except ZeroDivisionError:
            outcome = 'fault: division by zero'
        if outcome.split(':')[0] != expected['outcome'].split(':')[0]:
            differences.append('outcome: exe %r, formula %r' % (expected['outcome'], outcome))
        if outcome == 'returned' and expected['outcome'] == 'returned':
            size = TYPES[row.return_type][1] if row.return_type else 4
            mask = (1 << 8 * size) - 1
            for k, (value, exe_value) in enumerate(zip(values, raw['eax'])):
                if value is None:
                    if row.return_type is not None:
                        differences.append('the Returns cell gives a value, the formula returns None')
                        break
                elif value & mask != exe_value & mask:
                    differences.append('return value (call %d): exe 0x%x (%d), formula 0x%x (%d)'
                                       % (k + 1, exe_value & mask, i32(exe_value) if size == 4 else exe_value & mask,
                                          value & mask, value))
                    break
            ignore = set()
            for address, size in getattr(module, 'IGNORE_WRITES', []):
                ignore.update(range(address, address + size))
            for address in sorted((set(raw['written']) | set(model.written)) - ignore):
                exe_byte = self.machine.read(address, 1)[0]
                formula_byte = model.byte(address)
                if exe_byte != formula_byte:
                    who = 'both write' if address in raw['written'] and address in model.written else (
                        'only the exe writes' if address in raw['written'] else 'only the formula writes')
                    differences.append('memory %s: exe 0x%02x, formula 0x%02x (%s)'
                                       % (place_text(address, records, case), exe_byte, formula_byte, who))
                    break
            if raw['draws'] != model.draws:
                differences.append('draws: exe %s, formula %s' % (raw['draws'], model.draws))
            if len(raw['calls']) != len(model.calls) or any(
                    x[0] != y[0] or len(x[1]) != len(y[1]) or any(q is not ANY and p != q for p, q in zip(x[1], y[1]))
                    for x, y in zip(raw['calls'], model.calls)):
                differences.append('stubbed calls: exe %s, formula %s' % (raw['calls'], model.calls))
            else:
                for x, y in zip(expected['calls'], model.calls):
                    x[1] = ['any' if q is ANY else p for p, q in zip(x[1], y[1])]
        return expected, differences, raw['notes']

    def formula_against(self, row, case, module, stubs, expected):
        """Without the exe: the formula's outputs against a vector's expected outputs, compared as compare()
        compares them with the exe's run (outcome, return value, final bytes of every place either side wrote,
        seeds, draws, stubbed calls). Returns the differences."""
        differences = []
        model = Model(self, case, stubs)
        records = model.records
        arguments = [argument_value(case['arguments'].get(a[0], 0), records) for a in row.arguments]
        signed = [i32(v) if a[1].startswith('i') else v for v, a in zip(arguments, row.arguments)]
        values, outcome = [], 'returned'
        try:
            for _ in range(case.get('repeat', 1)):
                values.append(module.formula(model, *signed))
        except ModelFault as why:
            outcome = 'fault: %s' % why
        except ZeroDivisionError:
            outcome = 'fault: division by zero'
        if outcome.split(':')[0] != expected['outcome'].split(':')[0]:
            differences.append('outcome: vector %r, formula %r' % (expected['outcome'], outcome))
        if outcome != 'returned' or expected['outcome'] != 'returned':
            return differences
        if row.return_type:
            mask = (1 << 8 * TYPES[row.return_type][1]) - 1
            exe_values = expected['returns'] if 'repeat' in case else [expected['returns']]
            for k, (value, exe_value) in enumerate(zip(values, exe_values)):
                if value is None:
                    differences.append('the Returns cell gives a value, the formula returns None')
                    break
                if value & mask != exe_value:
                    differences.append('return value (call %d): vector 0x%x, formula 0x%x (%d)'
                                       % (k + 1, exe_value, value & mask, value))
                    break
        exe_written = {}
        for place, hex_bytes in expected['writes']:
            if place.startswith('0x'):
                start = int(place, 16)
            else:
                name, offset = place.rsplit('+', 1)
                start = records[name] + int(offset, 16)
            for k, b in enumerate(bytes.fromhex(hex_bytes)):
                exe_written[start + k] = b
        ignore = set()
        for address, size in getattr(module, 'IGNORE_WRITES', []):
            ignore.update(range(address, address + size))
        # the vector holds no stack bytes (writes are outside the stack), so a formula's writes into the machine's
        # stack (a caller's locals it stands for) cannot be compared here; run compares them with the exe's stack
        ignore.update(a for a in model.written if STACK_BASE <= a < STACK_BASE + STACK_SIZE)
        for address in sorted((set(exe_written) | set(model.written)) - ignore):
            if address in exe_written:
                exe_byte = exe_written[address]
            else:                                   # the exe left it as it was: the case's value or the image's
                exe_byte = model.initial.get(address)
                if exe_byte is None and model.image_lo <= address < model.image_lo + len(model.image):
                    exe_byte = model.image[address - model.image_lo]
                elif exe_byte is None and HEAP_BASE <= address < HEAP_BASE + HEAP_SIZE:
                    exe_byte = 0
            formula_byte = model.byte(address)
            if exe_byte != formula_byte:
                who = 'both write' if address in exe_written and address in model.written else (
                    'only the vector writes' if address in exe_written else 'only the formula writes')
                differences.append('memory %s: vector %s, formula 0x%02x (%s)'
                                   % (place_text(address, records, case),
                                      'unknown' if exe_byte is None else '0x%02x' % exe_byte, formula_byte, who))
                break
        seeds = (model.u32(FIRST_SEED), int.from_bytes(model.bytes(SECOND_SEED, 8), 'little'))
        if seeds != (expected['first_seed_after'], expected['second_seed_after']):
            differences.append('seeds after: vector 0x%x 0x%x, formula 0x%x 0x%x'
                               % (expected['first_seed_after'], expected['second_seed_after'], *seeds))
        if expected['draws'] != model.draws:
            differences.append('draws: vector %s, formula %s' % (expected['draws'], model.draws))
        shown = [[address, ['any' if q is ANY else
                            place_text(q, records, case) if HEAP_BASE <= q < HEAP_ALLOCATOR else q for q in logged]]
                 for address, logged in model.calls]
        if shown != expected['calls']:
            differences.append('stubbed calls: vector %s, formula %s' % (expected['calls'], shown))
        return differences


def json_case(case):
    return json.loads(json.dumps(case))


def sample(indices_with_notes, keep):
    """Cases with a note (edge cases) first, up to half; then evenly spaced others."""
    edges = [i for i, note in indices_with_notes if note][:max(keep // 2, keep - sum(1 for i, n in indices_with_notes if not n))]
    others = [i for i, note in indices_with_notes if not note]
    room = keep - len(edges)
    if room > 0 and others:
        step = max(1, len(others) // room)
        others = others[::step][:room]
    else:
        others = []
    return sorted(edges + others)


def run_module(path, runs, seed, write):
    if not os.path.exists(EXE):
        raise SystemExit('run needs the exe: %s is not there (--exe or DEADLOCK_EXE)' % EXE)
    harness = Harness()
    address = int(re.match(r'0x([0-9a-f]+)_', os.path.basename(path)).group(1), 16)
    module = harness.formula_module(address, os.path.abspath(path))
    row = harness.machine.rows[address]
    harness.check_bytes(row)
    stubs = getattr(module, 'STUBS', {})
    results, notes, first = [], {}, None
    for case in module.cases(random.Random(seed), runs):
        case = complete_case(json_case(case))
        expected, differences, case_notes = harness.compare(row, case, module, stubs)
        for note in case_notes:
            notes.setdefault(note, len(results))
        results.append((case, expected))
        if differences and first is None:
            first = (len(results) - 1, case, expected, differences)
            break
    print('0x%x %s: %d runs' % (address, row.name, len(results)))
    outcomes = {}
    for case, expected in results:
        outcomes[expected['outcome'].split(':')[0]] = outcomes.get(expected['outcome'].split(':')[0], 0) + 1
    print('  outcomes of the exe: %s' % ', '.join('%s %d' % kv for kv in sorted(outcomes.items())))
    for note, index in sorted(notes.items()):
        print('  note (first in run %d): %s' % (index, note))
    if first:
        index, case, expected, differences = first
        print('  DIFFERENCE in run %d' % index)
        print('  inputs: %s' % json.dumps(case))
        print('  exe: %s' % json.dumps(expected))
        for d in differences:
            print('  %s' % d)
        return 1
    print('  agrees in all runs')
    if write:
        keep = sample([(i, c.get('note')) for i, (c, e) in enumerate(results)], getattr(module, 'KEEP', 40))
        callees = {}
        document = {
            'harness_version': HARNESS_VERSION,
            'exe_sha256': harness.machine.pe.sha,
            'address': '0x%x' % address, 'name': row.name, 'system': int(row.system),
            'routine_sha256': row.sha256,
            'arguments_cell': row.cells['Arguments'], 'returns_cell': row.cells['Returns'],
            'formula_file': os.path.basename(path),
            'stubbed_routines': ['0x%x' % a for a in sorted(stubs)],
            'runs_compared': len(results), 'case_seed': seed, 'result': 'agrees',
            'notes': sorted(notes),
            'memory_rule': 'memory a vector does not name holds the exe\'s initial value; record bytes not named are 0; '
                           'writes are the final bytes of every place the routine wrote outside its stack',
        }
        out = os.path.splitext(os.path.abspath(path))[0] + '.json'
        # the head one key per line, then one vector per two lines
        text = json.dumps(document, indent=1)[:-2] + ',\n "vectors": [\n' + ',\n'.join(
            '  {"inputs": %s,\n   "expected": %s}' % (json.dumps(results[i][0]), json.dumps(results[i][1]))
            for i in keep) + '\n ]\n}'
        with open(out, 'w', encoding='utf8', newline='\n') as f:
            f.write(text + '\n')
        print('  wrote %s (%d vectors, %d bytes)' % (out, len(keep), len(text)))
    return 0


def replay(path):
    """Run a vector file's inputs in the emulator again and compare with its expected outputs."""
    harness = Harness()
    document = json.load(open(path, encoding='utf8'))
    address = int(document['address'], 16)
    row = harness.machine.rows[address]
    if not harness.with_exe:
        return replay_without_exe(harness, row, document, path)
    harness.check_bytes(row)
    if row.sha256 != document['routine_sha256']:
        raise SystemExit('the routine bytes differ from the vector file')
    stubs = {}
    if document['stubbed_routines']:
        stubs = getattr(harness.formula_module(address), 'STUBS', {})
    bad = 0
    for k, vector in enumerate(document['vectors']):
        expected, raw = harness.expected(row, vector['inputs'], stubs)
        for x, y in zip(expected['calls'], vector['expected']['calls']):
            x[1] = ['any' if q == 'any' else p for p, q in zip(x[1], y[1])]
        if expected != vector['expected']:
            bad += 1
            print('vector %d differs: %s' % (k, json.dumps(expected)))
    print('%s: %d vectors replayed, %d differ' % (os.path.basename(path), len(document['vectors']), bad))
    return 1 if bad else 0


def replay_without_exe(harness, row, document, path):
    """The exe is not there: each vector's inputs run through the formula file beside the vector file, on the
    DATA section's initial bytes (rewrite\\data\\data_section.json), and its outputs are compared with the
    vector's expected outputs. The routine's code is not run: its Range cell must still be the one the vectors
    were made from."""
    if row.sha256 != document['routine_sha256']:
        raise SystemExit('the Range cell of 0x%x differs from the vector file' % row.address)
    if document['exe_sha256'] != harness.machine.exe_sha256:
        raise SystemExit('the vector file and %s come from different exe files' % DATA_SECTION)
    formula_path = os.path.join(os.path.dirname(os.path.abspath(path)), document['formula_file'])
    module = harness.formula_module(row.address, formula_path)
    stubs = getattr(module, 'STUBS', {})
    if ['0x%x' % a for a in sorted(stubs)] != document['stubbed_routines']:
        raise SystemExit('%s stubs other routines than the vector file' % document['formula_file'])
    bad = 0
    for k, vector in enumerate(document['vectors']):
        differences = harness.formula_against(row, vector['inputs'], module, stubs, vector['expected'])
        if differences:
            bad += 1
            print('vector %d differs: %s' % (k, '; '.join(differences)))
    print('%s: %d vectors replayed through %s without the exe, %d differ'
          % (os.path.basename(path), len(document['vectors']), document['formula_file'], bad))
    return 1 if bad else 0


def main():
    global EXE
    a = sys.argv[1:]
    if '--exe' in a:
        k = a.index('--exe')
        EXE = a[k + 1]
        a = a[:k] + a[k + 2:]
    if len(a) >= 2 and a[0] == 'run':
        runs = int(a[a.index('--runs') + 1]) if '--runs' in a else 400
        seed = int(a[a.index('--seed') + 1]) if '--seed' in a else 175
        return run_module(a[1], runs, seed, '--no-write' not in a)
    if len(a) == 2 and a[0] == 'replay':
        return replay(a[1])
    print(__doc__ or 'usage: harness.py run <formula.py> [--runs N] [--seed S] [--no-write] | replay <vectors.json>')
    return 2


if __name__ == '__main__':
    sys.exit(main())
