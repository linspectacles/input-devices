# Input Devices

**Expose. Explore. Explain.**

Input Devices is a read-only Linux input-subsystem inspector for input devices, event-node metadata, kernel-exposed capabilities, and hardware/driver relationships without capturing live input events.

Current release: **0.0.3**

Repository: <https://github.com/linspectacles/input-devices>

<p align="center">
  <a href="https://github.com/linspectacles/linspectacles/blob/main/screenshots/applets/input-devices.png">
    <img
      src="https://raw.githubusercontent.com/linspectacles/linspectacles/main/screenshots/applets/input-devices.png"
      alt="Input Devices screenshot"
      width="900"
    >
  </a>
</p>

## Overview

Input Devices answers a focused question: **what input devices does Linux expose, what event interfaces and capabilities do they report, and how are those devices related to kernel drivers and hardware?**

The applet inspects metadata and capability bitmaps only. It never opens event nodes to record live user input.

## Highlights

- Four views: **Devices**, **Event Nodes**, **Capabilities**, and **Relationships**.
- Identity, physical path, bus/vendor/product/version evidence from sysfs.
- Kernel capability bitmaps for event/key/relative/absolute/misc/LED/sound/force-feedback/switch families.
- Decoded capability names supplement rather than replace raw bitmaps.
- Event-node major/minor and filesystem metadata without opening the node.
- Driver/module and underlying device relationships through sysfs.
- Presentation classification derived from reported capabilities/properties, explicitly not a kernel-authoritative class.
- Potentially persistent `uniq` data omitted from the main inventory and labelled in Metadata Details.

## Data sources and acquisition

- `/sys/class/input/`
- `/sys/class/input/input*/name`
- `/sys/class/input/input*/phys`
- `/sys/class/input/input*/uniq`
- `/sys/class/input/input*/id/{bustype,vendor,product,version}`
- `/sys/class/input/input*/properties`
- `/sys/class/input/input*/capabilities/{ev,key,rel,abs,msc,led,snd,ff,sw}`
- `/sys/class/input/event*/dev`
- `/dev/input/event*` for presence/permissions/stat fallback only.
- sysfs device/driver/module relationships.

Event nodes are never opened or read.

## Interface

The View selector provides **Devices**, **Event Nodes**, **Capabilities**, and **Relationships**.

Metadata Details preserves raw capability evidence and source relationships. Search/filtering operates on the current inventory.

## Read-only and scope boundaries

Input Devices does not capture live input, inject events through uinput, remap keys, change calibration/libinput/XKB state, control LEDs/force feedback, modify udev/hwdb, or rebind drivers.

**Hardware Topology** remains the broader hardware-topology authority.

## Useful keyboard shortcuts

| Command | Shortcut |
| --- | --- |
| Toggle Metadata Details | `F3` |
| Toggle Metadata Details layout | `Ctrl+L` |
| Refresh inventory | `Shift+F5` |
| Options | `Ctrl+/` |

## Running from source

The standalone launcher imports the `linspectacles_input_devices` package. If your extracted source folder has a different name (for example, `input-devices-main` after downloading from GitHub), rename it to `linspectacles_input_devices` first. Run the following commands from its parent directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install PyQt6
python3 linspectacles_input_devices/standalone.py
```

No input-capture package is required.

## LinSpectacles Hub

This applet can run independently, but it can also be installed and used inside **[LinSpectacles Hub](https://github.com/linspectacles/linspectacles-hub)**.

LinSpectacles Hub is the optional workbench for the LinSpectacles applet family. It provides shared applet discovery, navigation and management while each inspector remains independently runnable.

To install a portable or user applet through the Hub, open **Configuration... → Applets** and add the applet ZIP. Once discovered, the applet can be enabled and opened from the Hub navigation.

System-installed applets are discovered by the Hub from its system applet store and remain managed by the system package manager.

## Source layout and LinSpectacles integration

```text
linspectacles_input_devices/
├── __init__.py
├── applet.json
├── LICENSE
├── README.md
├── standalone.py
└── input_devices/
    ├── __init__.py
    ├── _support.py
    ├── applet.py
    └── icon.png
```

## Configuration

Input Devices saves per-view hidden-column preferences and Metadata Details visibility and layout.

Those settings do not alter input devices.

## Scope

Input Devices owns **Linux input-device identity, event-node metadata, capability evidence and driver/device relationships**. **Hardware Topology** remains authoritative for broader machine topology.

## License

GNU General Public License v3.0 or later. See [`LICENSE`](LICENSE).

## Links

- LinSpectacles organisation: <https://github.com/linspectacles/>
- LinSpectacles Hub: <https://github.com/linspectacles/linspectacles-hub>
- LinSpectacles Fedora COPR: <https://copr.fedorainfracloud.org/coprs/brunonlinespace/linspectacles/>
- Repository: <https://github.com/linspectacles/input-devices>
- Issues: <https://github.com/linspectacles/input-devices/issues>

<p align="center">
  <a href="https://github.com/linspectacles/input-devices">
    <img
      src="input_devices/icon.png"
      alt="Input Devices"
      width="256"
    >
  </a>
</p>
