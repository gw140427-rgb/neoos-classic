#!/usr/bin/env python3
"""Legacy installer-screen demo only; it never installs an OS or writes to disks."""

import time


def main():
    print("=" * 58)
    print("NeoOS Legacy Installer Demo")
    print("=" * 58)
    print()
    print("NOTICE: This is only a terminal UI demonstration.")
    print("It does NOT boot a kernel, partition a disk, create an account,")
    print("install files, or produce an ISO.")
    print()
    try:
        input("Press Enter to preview the demo, or Ctrl+C to cancel...")
    except (EOFError, KeyboardInterrupt):
        print("\nDemo cancelled; no system changes were made.")
        return

    for percent in range(0, 101, 5):
        filled = percent // 5
        bar = "#" * filled + "-" * (20 - filled)
        print(f"\r[{bar}] {percent:3d}% (demo only)", end="", flush=True)
        time.sleep(0.04)

    print("\n\nDemo complete. No system changes were made.")
    try:
        choice = input("Launch the legacy NeoOS Python CLI? [y/N] ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        choice = ""

    if choice == "y":
        import Neoos
        Neoos.run_shell()


if __name__ == "__main__":
    main()
