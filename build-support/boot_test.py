import argparse
import json
import subprocess
from pathlib import Path
from queue import Empty, Queue
from threading import Thread
from time import monotonic, sleep


def read_messages(pipe, messages):
    for line in pipe:
        messages.put(json.loads(line))


def next_message(messages, timeout=5):
    try:
        return messages.get(timeout=timeout)
    except Empty as error:
        raise RuntimeError("Timed out waiting for the QEMU monitor.") from error


def command(process, messages, operation, **arguments):
    process.stdin.write(json.dumps({"execute": operation, "arguments": arguments}) + "\n")
    process.stdin.flush()
    while True:
        reply = next_message(messages)
        if "return" in reply:
            return reply["return"]
        if "error" in reply:
            raise RuntimeError(reply["error"]["desc"])


def boot_test(qemu, kernel, output):
    output.mkdir(parents=True, exist_ok=True)
    output = output.resolve()
    expected = b"Hello, kernel World!"
    snapshot = output / "simpleos-vga.bin"
    screenshot = output / "simpleos-boot.ppm"
    log = output / "simpleos-qemu.log"

    with log.open("w", encoding="utf-8") as error_log, subprocess.Popen(
        [
            str(qemu), "-machine", "pc,accel=tcg", "-m", "32M",
            "-kernel", str(kernel), "-display", "none", "-nic", "none",
            "-serial", "none", "-monitor", "none", "-qmp", "stdio", "-no-reboot",
        ],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=error_log,
        encoding="utf-8", bufsize=1,
    ) as process:
        messages = Queue()
        Thread(target=read_messages, args=(process.stdout, messages), daemon=True).start()
        try:
            greeting = next_message(messages, timeout=45)
            version = greeting["QMP"]["version"]["qemu"]
            version_string = "{major}.{minor}.{micro}".format(**version)
            command(process, messages, "qmp_capabilities")
            deadline = monotonic() + 12
            while monotonic() < deadline:
                command(process, messages, "pmemsave", val=0xB8000, size=4000, filename=str(snapshot))
                vga = snapshot.read_bytes()
                if vga[:len(expected) * 2:2] == expected and vga[160:188:2] == b"SimpleOS ready":
                    command(process, messages, "screendump", filename=str(screenshot))
                    result = f"QEMU {version_string} boot passed. VGA text: {expected.decode()}"
                    (output / "simpleos-boot.txt").write_text(result + "\n", encoding="utf-8")
                    print(result)
                    print(f"Screenshot: {screenshot}")
                    command(process, messages, "quit")
                    return
                sleep(0.2)
            raise RuntimeError("SimpleOS greeting did not appear in the emulated VGA buffer.")
        finally:
            if process.poll() is None:
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()


def main():
    project = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Boot the SimpleOS kernel in QEMU and verify its VGA output.")
    parser.add_argument("--qemu", default="qemu-system-i386")
    parser.add_argument("--kernel", type=Path, default=project / "build" / "simpleos.elf")
    parser.add_argument("--output", type=Path, default=project / "build")
    args = parser.parse_args()
    boot_test(args.qemu, args.kernel.resolve(strict=True), args.output)


if __name__ == "__main__":
    main()
