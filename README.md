# SimpleOS

A small 32-bit kernel that writes directly to the VGA text buffer. Follow the transition from the boot entry point into C without a host operating system.

**C · x86 assembly · PowerShell**

## How it works

The Multiboot entry sets up the stack and calls the kernel in `src/kernel.c`. The BIOS code in `src/boot.asm` is a separate experiment. The PowerShell build script ties the kernel build together.

## Run locally

Use Windows PowerShell with Python, Zig and QEMU available. The repository excludes prebuilt images and local toolchains. Pass `-Zig` to the build script or `--qemu` to the boot test to select a local tool by path.

```powershell
.\build.ps1
python build-support/boot_test.py
```

## What to check

The boot test starts an emulator and checks the kernel output. The three C translation units can also be compiled individually for the freestanding x86 target.

## Scope and limitations

Use the PowerShell script rather than the empty Makefile. Object compilation alone does not validate the boot path.
