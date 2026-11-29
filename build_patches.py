
#!/usr/bin/env python3

import re
import struct
import sys
from pathlib import Path

# --------------------------------------------------
# Configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output" / "kaihen" / "exefs_patches"

NSO_FILE = INPUT_DIR / "main"
CHEATS_FILE = INPUT_DIR / "cheats.txt"

NSO_MAGIC = b"NSO0"
IPS_HEADER = b"PATCH"
IPS_EOF = b"EOF"

# NSO segment descriptor locations
SEGMENTS = {
    "text": 0x10,
    "ro":   0x20,
    "data": 0x30,
}

# --------------------------------------------------
# Helpers
# --------------------------------------------------

def fail(message):
    print(f"\nERROR: {message}")
    input("\nPress Enter to exit...")
    sys.exit(1)


def read_nso(path):
    if not path.exists():
        fail(f"Missing NSO file: {path}\n"
             "Copy your game's main NSO into the input folder.")

    data = path.read_bytes()

    if len(data) < 0x60:
        fail("The NSO file is too small or invalid.")

    if data[:4] != NSO_MAGIC:
        fail("Invalid NSO file. Expected NSO0 magic.")

    build_id = data[0x40:0x60].hex().upper()

    if not build_id or set(build_id) == {"0"}:
        fail("Could not extract a valid build ID.")

    flags = struct.unpack_from("<I", data, 0x0C)[0]

    segments = {}

    for name, offset in SEGMENTS.items():
        file_offset, memory_offset, size = struct.unpack_from(
            "<III", data, offset
        )

        if size == 0:
            continue

        segments[name] = {
            "file_offset": file_offset,
            "memory_offset": memory_offset,
            "size": size,
        }

    print(f"NSO detected successfully.")
    print(f"Build ID: {build_id}")
    print(f"File size: {len(data):,} bytes")
    print(f"NSO compression flags: 0x{flags:08X}")

    return data, build_id, segments


def parse_cheats(path):
    if not path.exists():
        fail(f"Missing cheats file: {path}")

    sections = {}
    current_section = None

    lines = path.read_text(encoding="utf-8-sig").splitlines()

    for line_number, original_line in enumerate(lines, 1):
        line = original_line.strip()

        if not line or line.startswith(("#", "//", ";")):
            continue

        section_match = re.fullmatch(r"\[(.+)\]", line)

        if section_match:
            current_section = section_match.group(1).strip()

            if not current_section:
                fail(f"Empty section name at line {line_number}.")

            if current_section in sections:
                fail(f"Duplicate section: {current_section}")

            sections[current_section] = []
            continue

        if current_section is None:
            fail(f"Command outside a section at line {line_number}.")

        parts = line.split()

        if len(parts) != 3:
            fail(f"Invalid command at line {line_number}: {line}")

        command, address_str, value_str = parts

        if command.upper() != "04000000":
            fail(
                f"Unsupported command at line {line_number}: "
                f"{command}\n"
                "Only 04000000 (32-bit writes) are supported."
            )

        try:
            address = int(address_str, 16)
            value = int(value_str, 16)
        except ValueError:
            fail(f"Invalid hexadecimal value at line {line_number}.")

        if not 0 <= address <= 0xFFFFFFFF:
            fail(f"Invalid address at line {line_number}.")

        if not 0 <= value <= 0xFFFFFFFF:
            fail(f"Invalid value at line {line_number}.")

        sections[current_section].append((address, value))

    if not sections:
        fail("No valid cheat sections were found.")

    for name, patches in sections.items():
        if not patches:
            fail(f"Section '{name}' contains no patches.")

        addresses = [address for address, _ in patches]

        if len(addresses) != len(set(addresses)):
            fail(f"Duplicate patch address in section '{name}'.")

    return sections


# --------------------------------------------------
# Address mapping
# --------------------------------------------------

def map_address(address, segments):
    """
    Map a main-module address to its NSO segment file offset.

    This uses the segment memory offsets and file offsets
    from the NSO header.
    """

    for name, segment in segments.items():
        start = segment["memory_offset"]
        end = start + segment["size"]

        if start <= address and address + 4 <= end:
            return (
                segment["file_offset"] + address - start
            )

    fail(
        f"Address 0x{address:08X} does not fit inside "
        "any declared NSO segment.\n"
        "The cheat may use a different address base."
    )


# --------------------------------------------------
# IPS generation
# --------------------------------------------------

def create_ips(patches, segments, build_id, section_name):
    records = []

    for address, value in patches:
        offset = map_address(address, segments)

        if offset > 0xFFFFFF:
            fail(
                f"IPS offset 0x{offset:X} exceeds "
                "the standard IPS address limit."
            )

        # Atmosphere stores 32-bit values in little-endian order.
        patch_bytes = struct.pack("<I", value)

        records.append((offset, patch_bytes))

        print(
            f"  {address:08X} -> {offset:06X} : "
            f"{value:08X} ({patch_bytes.hex(' ').upper()})"
        )

    records.sort(key=lambda item: item[0])

    # Prevent overlapping IPS records.
    previous_end = -1

    for offset, patch_bytes in records:
        if offset < previous_end:
            fail("Overlapping IPS patch records detected.")

        previous_end = offset + len(patch_bytes)

    ips = bytearray(IPS_HEADER)

    for offset, patch_bytes in records:
        ips.extend(offset.to_bytes(3, "big"))
        ips.extend(len(patch_bytes).to_bytes(2, "big"))
        ips.extend(patch_bytes)

    ips.extend(IPS_EOF)

    output_folder = OUTPUT_DIR / section_name
    output_folder.mkdir(parents=True, exist_ok=True)

    output_file = output_folder / f"{build_id}.ips"

    output_file.write_bytes(ips)

    print(f"\nCreated: {output_file.relative_to(ROOT)}")


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():
    print("=" * 55)
    print(" Atmosphere Cheats -> kaiHEN IPS Converter")
    print("=" * 55)

    print("\n[1/4] Reading NSO...")
    nso_data, build_id, segments = read_nso(NSO_FILE)

    print("\n[2/4] Reading cheats...")
    sections = parse_cheats(CHEATS_FILE)

    print(f"Found {len(sections)} cheat sections.")

    print("\n[3/4] Generating IPS patches...")

    for section_name, patches in sections.items():
        print(f"\n[{section_name}]")

        create_ips(
            patches,
            segments,
            build_id,
            section_name
        )

    print("\n[4/4] Finished!")

    print("\nOutput directory:")
    print(OUTPUT_DIR)

    print("\nCopy the generated kaihen folder to your SD card.")

    input("\nPress Enter to exit...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled.")
        sys.exit(1)
    except Exception as error:
        print(f"\nUnexpected error: {error}")
        input("\nPress Enter to exit...")
        sys.exit(1)
