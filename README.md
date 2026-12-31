# SimpleOS

[Try the browser terminal](https://kozmik-lojik-github-io.vercel.app/demos/simpleos/) · [Entry point](build-support/start.S) · [C terminal](src/kernel.c)

How can a program display text before an operating system provides a console? This experimental 32-bit x86 kernel uses a Multiboot entry point to set up a stack and call C. Each cell of an 80 × 25 VGA text buffer stores a character and its color.

## Build and check

Use PowerShell, Zig 0.13 and Python 3.11. Run in the repository root with an activated Python environment.

```powershell
.\build.ps1
zig cc build-support/test_terminal.c -o build/test_terminal.exe
.\build\test_terminal.exe
python -m pip install unicorn pyelftools
python build-support/check_entry.py
```

The build produced a kernel ELF. The host console test returned zero. The emulated entry check wrote `Hello, kernel World!` and `SimpleOS ready` into VGA memory. These checks do not demonstrate a complete OS boot. For a separate loader test with QEMU installed, run `python build-support/boot_test.py`.

## Scope and contribution

The browser preview executes C terminal routines compiled to WebAssembly. It does not boot the x86 kernel. The BIOS experiment in src/boot.asm is separate from the Multiboot path.

This project comes from my earlier backups. Build verification and the browser preview were AI-assisted. I have not verified individual authorship of the original kernel and assembly files.
