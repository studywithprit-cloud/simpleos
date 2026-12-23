param(
    [string] $Zig = 'zig',
    [string] $OutputDirectory = (Join-Path $PSScriptRoot 'build')
)

$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$output = (Resolve-Path -LiteralPath $OutputDirectory).Path
$support = Join-Path $PSScriptRoot 'build-support'
$kernel = Join-Path $output 'kernel.o'
$entry = Join-Path $output 'start.o'
$elf = Join-Path $output 'simpleos.elf'
$linkerScript = Join-Path $support 'link.ld'

& $Zig cc -target x86-freestanding-none -ffreestanding -fno-stack-protector -fno-pic -fno-pie -fno-unwind-tables -fno-asynchronous-unwind-tables -c (Join-Path $PSScriptRoot 'src/kernel.c') -o $kernel
if ($LASTEXITCODE -ne 0) { throw 'Kernel compilation failed.' }

& $Zig cc -target x86-freestanding-none -c (Join-Path $support 'start.S') -o $entry
if ($LASTEXITCODE -ne 0) { throw 'Boot entry assembly failed.' }

& $Zig cc -target x86-freestanding-none -nostdlib -no-pie "-Wl,-T,$linkerScript" '-Wl,--build-id=none' $entry $kernel -o $elf
if ($LASTEXITCODE -ne 0) { throw 'Kernel linking failed.' }

Get-Item -LiteralPath $elf
