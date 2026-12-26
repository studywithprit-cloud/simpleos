"""Exercise the ELF entry and VGA output without a full machine emulator."""
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32

kernel = Path(__file__).resolve().parents[1] / "build" / "simpleos.elf"
data = kernel.read_bytes()[:8192]
offset = data.find(struct.pack("<I", 0x1BADB002))
if offset < 0 or offset % 4 or sum(struct.unpack_from("<III", data, offset)) % 2**32:
    raise RuntimeError("Invalid Multiboot header")

cpu = Uc(UC_ARCH_X86, UC_MODE_32)
limit = 32 * 1024 * 1024
cpu.mem_map(0, limit)
with kernel.open("rb") as stream:
    elf = ELFFile(stream)
    if elf.elfclass != 32 or elf["e_machine"] != "EM_386":
        raise RuntimeError("Expected x86 ELF32")
    for segment in elf.iter_segments():
        if segment["p_type"] == "PT_LOAD" and segment["p_filesz"]:
            cpu.mem_write(segment["p_vaddr"], segment.data())
    cpu.emu_start(elf["e_entry"], limit, timeout=3000000, count=500000)
for row, expected in enumerate((b"Hello, kernel World!", b"SimpleOS ready")):
    actual = cpu.mem_read(0xB8000 + 160*row, 2*len(expected))[::2]
    if actual != expected:
        raise RuntimeError(f"Unexpected row {row}: {actual!r}")
    print(actual.decode())
