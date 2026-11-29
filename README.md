# SwitchPatchConverter

## Download Link
https://github.com/mysterypaintwo/SwitchPatchConverter/archive/refs/heads/main.zip

## About

Convert supported Atmosphère cheat files (`cheats.txt`) into IPS patches compatible with kaiHEN's ExeFS LayeredFS patch system.

The converter automatically extracts the game's build ID from its `main` NSO, converts supported cheat instructions into IPS patches, and generates the directory structure needed for your SD card.

**Supported platforms:**
- Windows
- Linux
- macOS

## Features

- Automatically extracts the NSO build ID.
- Parses Atmosphère `cheats.txt` files.
- Converts supported 32-bit memory writes into IPS patches.
- Generates separate IPS patches for each cheat section.
- Automatically creates kaiHEN's `exefs_patches` directory structure.
- No external Python packages required.
- Uses the same conversion engine across Windows, Linux, and macOS.

## Requirements

- Python 3.8 or newer.
- An extracted game `main` NSO.
- An Atmosphère `cheats.txt` file.

### Installing Python

**Windows**

Download Python from:

https://www.python.org/downloads/

During installation, enable **Add Python to PATH**.

**Ubuntu / Debian**

```bash
sudo apt install python3
```

**Fedora**

```bash
sudo dnf install python3
```

**macOS (Homebrew)**

```bash
brew install python
```

## Installation

Download or clone this repository:

```bash
git clone https://github.com/mysterypaintwo/Atmosphere-to-kaiHEN.git
```

Alternatively, [download the repository as a ZIP](https://github.com/mysterypaintwo/SwitchPatchConverter/archive/refs/heads/main.zip) and extract it.

The directory structure should look like this:

```text
Atmosphere-to-kaiHEN/
│
├── BuildPatches.bat
├── BuildPatches.sh
├── build_patches.py
├── README.md
│
├── input/
│   ├── main
│   └── cheats.txt
│
└── output/
```

## Usage

### Step 1: Obtain the game's main NSO

Extract the game's `main` executable from its ExeFS.

Copy it into the repository's `input` directory.

The filename must be:

```text
input/main
```

Do not add a file extension.

Make sure the NSO corresponds to the game version targeted by your Atmosphère cheats.

### Step 2: Add your cheats.txt

Copy your Atmosphère cheat file into the same `input` directory.

The filename must be:

```text
input/cheats.txt
```

Example:

```ini
[60 FPS]
04000000 00706FA4 321E0FE1
04000000 00667904 BD483508

[30 FPS]
04000000 00706FA4 321F0FE1
04000000 00667904 BD46ED08
```

Each section becomes a separate IPS patch folder.

### Step 3: Generate the patches

**Windows**

Double-click:

```text
BuildPatches.bat
```

**Linux**

Open a terminal in the repository directory:

```bash
chmod +x BuildPatches.sh
./BuildPatches.sh
```

Alternatively:

```bash
bash BuildPatches.sh
```

**macOS**

Open Terminal in the repository directory:

```bash
chmod +x BuildPatches.sh
./BuildPatches.sh
```

The script automatically detects Python 3 and launches the converter.

### Step 4: Copy the generated files to your SD card

After successful conversion, the output directory will look similar to:

```text
output/
└── kaihen/
    └── exefs_patches/
        ├── 60 FPS/
        │   └── YOUR_BUILD_ID.ips
        │
        └── 30 FPS/
            └── YOUR_BUILD_ID.ips
```

Copy the generated `kaihen` directory into the root of your SD card.

Your final SD card structure should look like:

```text
sdmc:/
└── kaihen/
    └── exefs_patches/
        ├── 60 FPS/
        │   └── YOUR_BUILD_ID.ips
        │
        └── 30 FPS/
            └── YOUR_BUILD_ID.ips
```

## Switching between patches

IPS patches are static executable modifications.

Unlike Atmosphère's runtime cheat engine, kaiHEN's ExeFS IPS patches do not provide an in-game toggle.

To switch between FPS configurations:

- Keep the `60 FPS` patch to use 60 FPS.
- Keep the `30 FPS` patch to use 30 FPS.
- Do not enable both simultaneously if they modify the same addresses.

Close the game completely and launch it again after changing patches.

kaiHEN reads ExeFS patches when the game's executable is mounted.

## Supported cheat commands

Currently, the converter supports:

| Atmosphère command | Description |
|---|---|
| `04000000` | 32-bit memory write |

Example:

```text
04000000 00706FA4 321E0FE1
```

Other Atmosphère cheat commands are currently unsupported.

The converter will report an error rather than silently ignoring unsupported commands.

## How the conversion works

The converter performs the following operations:

1. Reads the game's `main` NSO.
2. Extracts its build ID from the NSO header.
3. Parses the supplied `cheats.txt`.
4. Reads the 32-bit write instructions.
5. Maps the supplied addresses to NSO file offsets using the NSO segment descriptors.
6. Converts the values into little-endian byte sequences.
7. Writes standard IPS patch files.
8. Creates the kaiHEN-compatible output directory structure.

### Address mapping considerations

The converter assumes cheat addresses correspond to offsets in the main module's NSO address space.

It uses the NSO segment descriptors to translate those addresses into file offsets.

This mapping must be validated against kaiHEN's virtual uncompressed NSO layout, particularly when dealing with compressed NSO segments.

A successful conversion does not independently guarantee that a patch will work in-game.

## Troubleshooting

### Python not found

Install Python 3 and ensure it is available through your system's PATH.

### Invalid NSO

Ensure that you copied the actual `main` NSO from ExeFS, rather than an ExeFS package or a RomFS file.

### Address does not fit inside any declared NSO segment

The cheat may use a different address base, target another executable, or belong to a different game version.

### Unsupported command

Only `04000000` 32-bit writes are currently supported.

### Patch does not work in-game

Check the following:

- The NSO belongs to the correct game version.
- The build ID matches the intended executable.
- The correct FPS patch is installed.
- Conflicting patches are not enabled simultaneously.
- kaiHEN LayeredFS is enabled.
- The IPS address mapping has been validated.

You can check LayeredFS status here:

```text
sdmc:/kaihen/layeredfs/status.txt
```

## Limitations

- Only `04000000` cheat commands are supported.
- Patches target the executable, not runtime memory.
- The converter does not modify the original NSO.
- The converter does not automatically identify the correct game executable.
- Address mapping must be appropriate for the target NSO and kaiHEN implementation.

## Disclaimer

This project is an independent conversion utility and is not affiliated with Atmosphère or kaiHEN.

Generated patches are provided as-is. Always retain backups of your original files and verify generated patches before using them.

---

**SwitchPatchConverter**
