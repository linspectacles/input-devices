#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# LinSpectacles - Linux Inspection Suite
# Copyright (C) 2026 brunonlinespace
# GPL-3.0-or-later

APPLET_ID = "linspectacles-input-devices"
APPLET_NAME = "Input Devices"
APPLET_VERSION = "0.0.3"
APPLET_AUTHOR = "brunonlinespace"
APPLET_EDITOR = "brunonlinespace"

import os
import re
import stat
import struct
from pathlib import Path

from PyQt6.QtCore import QSettings, Qt, QUrl
from PyQt6.QtGui import QColor, QKeySequence, QPixmap, QShortcut, QTextCharFormat, QTextCursor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ._support import BaseInspectorTab, export_records_dialog, metadata_font_qss


_SYS_INPUT = Path("/sys/class/input")
_DEV_INPUT = Path("/dev/input")
_INPUT_ID_RE = re.compile(r"^input\d+$")
_EVENT_ID_RE = re.compile(r"^event\d+$")

_BUS_NAMES = {
    0x01: "PCI",
    0x02: "ISA PnP",
    0x03: "USB",
    0x04: "HIL",
    0x05: "Bluetooth",
    0x06: "Virtual",
    0x10: "ISA",
    0x11: "i8042",
    0x12: "XT keyboard",
    0x13: "RS-232",
    0x14: "Gameport",
    0x15: "Parallel port",
    0x16: "Amiga",
    0x17: "ADB",
    0x18: "I2C",
    0x19: "Host",
    0x1A: "GSC",
    0x1B: "Atari",
    0x1C: "SPI",
    0x1D: "RMI",
    0x1E: "CEC",
    0x1F: "Intel ISHTP",
    0x20: "AMD SFH",
}

_EVENT_TYPES = {
    0x00: "EV_SYN",
    0x01: "EV_KEY",
    0x02: "EV_REL",
    0x03: "EV_ABS",
    0x04: "EV_MSC",
    0x05: "EV_SW",
    0x11: "EV_LED",
    0x12: "EV_SND",
    0x14: "EV_REP",
    0x15: "EV_FF",
    0x16: "EV_PWR",
    0x17: "EV_FF_STATUS",
}

_REL_CODES = {
    0x00: "REL_X",
    0x01: "REL_Y",
    0x02: "REL_Z",
    0x03: "REL_RX",
    0x04: "REL_RY",
    0x05: "REL_RZ",
    0x06: "REL_HWHEEL",
    0x07: "REL_DIAL",
    0x08: "REL_WHEEL",
    0x09: "REL_MISC",
    0x0B: "REL_WHEEL_HI_RES",
    0x0C: "REL_HWHEEL_HI_RES",
}

_ABS_CODES = {
    0x00: "ABS_X",
    0x01: "ABS_Y",
    0x02: "ABS_Z",
    0x03: "ABS_RX",
    0x04: "ABS_RY",
    0x05: "ABS_RZ",
    0x06: "ABS_THROTTLE",
    0x07: "ABS_RUDDER",
    0x08: "ABS_WHEEL",
    0x09: "ABS_GAS",
    0x0A: "ABS_BRAKE",
    0x10: "ABS_HAT0X",
    0x11: "ABS_HAT0Y",
    0x12: "ABS_HAT1X",
    0x13: "ABS_HAT1Y",
    0x14: "ABS_HAT2X",
    0x15: "ABS_HAT2Y",
    0x16: "ABS_HAT3X",
    0x17: "ABS_HAT3Y",
    0x18: "ABS_PRESSURE",
    0x19: "ABS_DISTANCE",
    0x1A: "ABS_TILT_X",
    0x1B: "ABS_TILT_Y",
    0x1C: "ABS_TOOL_WIDTH",
    0x20: "ABS_VOLUME",
    0x28: "ABS_MISC",
}

_MSC_CODES = {
    0x00: "MSC_SERIAL",
    0x01: "MSC_PULSELED",
    0x02: "MSC_GESTURE",
    0x03: "MSC_RAW",
    0x04: "MSC_SCAN",
    0x05: "MSC_TIMESTAMP",
}

_SW_CODES = {
    0x00: "SW_LID",
    0x01: "SW_TABLET_MODE",
    0x02: "SW_HEADPHONE_INSERT",
    0x03: "SW_RFKILL_ALL",
    0x04: "SW_MICROPHONE_INSERT",
    0x05: "SW_DOCK",
    0x06: "SW_LINEOUT_INSERT",
    0x07: "SW_JACK_PHYSICAL_INSERT",
    0x08: "SW_VIDEOOUT_INSERT",
    0x09: "SW_CAMERA_LENS_COVER",
    0x0A: "SW_KEYPAD_SLIDE",
    0x0B: "SW_FRONT_PROXIMITY",
    0x0C: "SW_ROTATE_LOCK",
    0x0D: "SW_LINEIN_INSERT",
    0x0E: "SW_MUTE_DEVICE",
    0x0F: "SW_PEN_INSERTED",
    0x10: "SW_MACHINE_COVER",
}

_LED_CODES = {
    0x00: "LED_NUML",
    0x01: "LED_CAPSL",
    0x02: "LED_SCROLLL",
    0x03: "LED_COMPOSE",
    0x04: "LED_KANA",
    0x05: "LED_SLEEP",
    0x06: "LED_SUSPEND",
    0x07: "LED_MUTE",
    0x08: "LED_MISC",
    0x09: "LED_MAIL",
    0x0A: "LED_CHARGING",
}

_SND_CODES = {
    0x00: "SND_CLICK",
    0x01: "SND_BELL",
    0x02: "SND_TONE",
}

_FF_CODES = {
    0x50: "FF_RUMBLE",
    0x51: "FF_PERIODIC",
    0x52: "FF_CONSTANT",
    0x53: "FF_SPRING",
    0x54: "FF_FRICTION",
    0x55: "FF_DAMPER",
    0x56: "FF_INERTIA",
    0x57: "FF_RAMP",
    0x58: "FF_SQUARE",
    0x59: "FF_TRIANGLE",
    0x5A: "FF_SINE",
    0x5B: "FF_SAW_UP",
    0x5C: "FF_SAW_DOWN",
    0x5D: "FF_CUSTOM",
    0x60: "FF_GAIN",
    0x61: "FF_AUTOCENTER",
}

_PROPERTY_CODES = {
    0x00: "INPUT_PROP_POINTER",
    0x01: "INPUT_PROP_DIRECT",
    0x02: "INPUT_PROP_BUTTONPAD",
    0x03: "INPUT_PROP_SEMI_MT",
    0x04: "INPUT_PROP_TOPBUTTONPAD",
    0x05: "INPUT_PROP_POINTING_STICK",
    0x06: "INPUT_PROP_ACCELEROMETER",
}

_KEY_CODES = {
    1: "KEY_ESC",
    14: "KEY_BACKSPACE",
    15: "KEY_TAB",
    16: "KEY_Q",
    17: "KEY_W",
    18: "KEY_E",
    19: "KEY_R",
    20: "KEY_T",
    21: "KEY_Y",
    22: "KEY_U",
    23: "KEY_I",
    24: "KEY_O",
    25: "KEY_P",
    28: "KEY_ENTER",
    29: "KEY_LEFTCTRL",
    30: "KEY_A",
    31: "KEY_S",
    32: "KEY_D",
    33: "KEY_F",
    34: "KEY_G",
    35: "KEY_H",
    36: "KEY_J",
    37: "KEY_K",
    38: "KEY_L",
    42: "KEY_LEFTSHIFT",
    44: "KEY_Z",
    45: "KEY_X",
    46: "KEY_C",
    47: "KEY_V",
    48: "KEY_B",
    49: "KEY_N",
    50: "KEY_M",
    54: "KEY_RIGHTSHIFT",
    56: "KEY_LEFTALT",
    57: "KEY_SPACE",
    58: "KEY_CAPSLOCK",
    59: "KEY_F1",
    60: "KEY_F2",
    61: "KEY_F3",
    62: "KEY_F4",
    63: "KEY_F5",
    64: "KEY_F6",
    65: "KEY_F7",
    66: "KEY_F8",
    67: "KEY_F9",
    68: "KEY_F10",
    87: "KEY_F11",
    88: "KEY_F12",
    103: "KEY_UP",
    105: "KEY_LEFT",
    106: "KEY_RIGHT",
    108: "KEY_DOWN",
    116: "KEY_POWER",
    142: "KEY_SLEEP",
    143: "KEY_WAKEUP",
    0x110: "BTN_LEFT",
    0x111: "BTN_RIGHT",
    0x112: "BTN_MIDDLE",
    0x113: "BTN_SIDE",
    0x114: "BTN_EXTRA",
    0x115: "BTN_FORWARD",
    0x116: "BTN_BACK",
    0x117: "BTN_TASK",
    0x120: "BTN_TRIGGER",
    0x121: "BTN_THUMB",
    0x122: "BTN_THUMB2",
    0x123: "BTN_TOP",
    0x124: "BTN_TOP2",
    0x125: "BTN_PINKIE",
    0x130: "BTN_GAMEPAD/BTN_SOUTH",
    0x131: "BTN_EAST",
    0x133: "BTN_NORTH",
    0x134: "BTN_WEST",
    0x136: "BTN_TL",
    0x137: "BTN_TR",
    0x138: "BTN_TL2",
    0x139: "BTN_TR2",
    0x13A: "BTN_SELECT",
    0x13B: "BTN_START",
    0x13C: "BTN_MODE",
    0x13D: "BTN_THUMBL",
    0x13E: "BTN_THUMBR",
    0x140: "BTN_TOOL_PEN",
    0x141: "BTN_TOOL_RUBBER",
    0x142: "BTN_TOOL_BRUSH",
    0x143: "BTN_TOOL_PENCIL",
    0x144: "BTN_TOOL_AIRBRUSH",
    0x145: "BTN_TOOL_FINGER",
    0x146: "BTN_TOOL_MOUSE",
    0x147: "BTN_TOOL_LENS",
    0x14A: "BTN_TOUCH",
    0x14B: "BTN_STYLUS",
    0x14C: "BTN_STYLUS2",
}

_CAPABILITY_FAMILIES = (
    ("ev", "Event Types", _EVENT_TYPES),
    ("key", "Keys / Buttons", _KEY_CODES),
    ("rel", "Relative Axes", _REL_CODES),
    ("abs", "Absolute Axes", _ABS_CODES),
    ("msc", "Miscellaneous", _MSC_CODES),
    ("sw", "Switches", _SW_CODES),
    ("led", "LEDs", _LED_CODES),
    ("snd", "Sound", _SND_CODES),
    ("ff", "Force Feedback", _FF_CODES),
    ("properties", "Properties", _PROPERTY_CODES),
)

_VIEW_COLUMNS = {
    "Devices": [
        ("device", "Device", 190, "left"),
        ("classification", "Type / Classification", 170, "left"),
        ("event_nodes", "Event Node(s)", 150, "left"),
        ("bus", "Bus", 105, "left"),
        ("vendor_product", "Vendor:Product", 120, "left"),
        ("driver", "Driver", 135, "left"),
        ("physical_path", "Physical Path", 250, "left"),
    ],
    "Event Nodes": [
        ("event_node", "Event Node", 125, "left"),
        ("device", "Device", 200, "left"),
        ("major_minor", "Major:Minor", 100, "left"),
        ("permissions", "Permissions", 115, "left"),
        ("driver", "Driver", 140, "left"),
        ("physical_path", "Physical Path", 280, "left"),
    ],
    "Capabilities": [
        ("device", "Device", 200, "left"),
        ("capability", "Capability", 150, "left"),
        ("raw_bitmap", "Raw Bitmap", 260, "left"),
        ("decoded", "Decoded", 420, "left"),
    ],
    "Relationships": [
        ("input_device", "Input Device", 210, "left"),
        ("bus_parent", "Bus / Parent", 190, "left"),
        ("driver", "Driver", 150, "left"),
        ("relationship", "Relationship", 190, "left"),
        ("hardware_path", "Hardware Path", 430, "left"),
    ],
}

_DEVICE_TYPES = [
    "All Types",
    "Keyboard",
    "Pointer",
    "Touchpad",
    "Touchscreen",
    "Tablet",
    "Gamepad",
    "Switch / Sensor",
    "Mixed",
    "Other",
]


def _read_text(path):
    path = Path(path)
    try:
        return "observed", path.read_text(encoding="utf-8", errors="replace").strip()
    except PermissionError:
        return "restricted", ""
    except FileNotFoundError:
        return "unavailable", ""
    except OSError as exc:
        return "error", str(exc)


def _read_hex_id(path):
    state, raw = _read_text(path)
    if state != "observed" or not raw:
        return state, None, raw
    try:
        return state, int(raw, 16), raw
    except ValueError:
        return "error", None, raw


def _bitmap_bits(raw):
    text = str(raw or "").strip()
    if not text or text in {"Unavailable", "Restricted"} or text.startswith("Error:"):
        return []

    # Linux sysfs input bitmaps are emitted as space-separated unsigned-long
    # words, highest word first. Individual words are not zero-padded, so the
    # groups must be decoded at native unsigned-long width rather than simply
    # concatenated as hex text.
    word_bits = struct.calcsize("L") * 8
    groups = text.split()
    bits = []
    try:
        for word_index, group in enumerate(reversed(groups)):
            value = int(group, 16)
            while value:
                low = value & -value
                bit = low.bit_length() - 1
                bits.append(word_index * word_bits + bit)
                value ^= low
    except ValueError:
        return []
    return bits


def _decode_bitmap(raw, mapping):
    bits = _bitmap_bits(raw)
    names = [mapping[bit] for bit in bits if bit in mapping]
    unknown = [bit for bit in bits if bit not in mapping]
    if not bits:
        return "None reported", names, unknown, bits
    summary = ", ".join(names)
    if unknown:
        suffix = f"+{len(unknown)} unmapped bit(s)"
        summary = f"{summary}; {suffix}" if summary else suffix
    return summary, names, unknown, bits


def _display_read_state(state, raw):
    if state == "observed":
        return raw if raw != "" else "(empty)"
    if state == "restricted":
        return "Restricted"
    if state == "unavailable":
        return "Unavailable"
    return f"Error: {raw}" if raw else "Error"


def _bus_name(value):
    if value is None:
        return "Not reported"
    return _BUS_NAMES.get(value, f"0x{value:04x}")


def _format_hex_id(value):
    if value is None:
        return "----"
    return f"{value:04x}"


def _input_id_from_resolved_path(path):
    for part in reversed(Path(path).parts):
        if _INPUT_ID_RE.match(part):
            return part
    return ""


def _input_parent(resolved_input_path):
    path = Path(resolved_input_path)
    if path.parent.name == "input":
        return path.parent.parent
    return path.parent


def _find_driver(path):
    current = Path(path)
    candidates = [current, *current.parents]
    for candidate in candidates:
        if str(candidate) in {"/", "/sys", "/sys/devices"}:
            continue
        driver_link = candidate / "driver"
        try:
            if driver_link.exists() or driver_link.is_symlink():
                return driver_link.resolve(strict=False).name
        except OSError:
            continue
    return "Not reported"


def _relationship_label(bus, parent_path):
    # Use actual kernel subsystem symlinks, not substring matches on names.
    # A name like "usbcontroller" or "hidbutton" is not bus evidence.
    subsystems = []
    path = Path(parent_path)
    for candidate in (path, *path.parents):
        if str(candidate) in {"/", "/sys", "/sys/devices"}:
            break
        subsystem = candidate / "subsystem"
        try:
            if subsystem.is_symlink():
                subsystems.append(subsystem.resolve(strict=False).name.lower())
        except OSError:
            continue

    reported_bus = bus not in {"Not reported", "Unavailable", "Restricted"} and not bus.startswith("Error:")
    if "hid" in subsystems:
        return f"HID / {bus}" if reported_bus else "HID"
    if reported_bus:
        return bus
    for subsystem, label in (
        ("usb", "USB"), ("i2c", "I2C"), ("bluetooth", "Bluetooth"),
        ("spi", "SPI"), ("platform", "Platform"), ("pci", "PCI"),
    ):
        if subsystem in subsystems:
            return label
    return bus if bus != "Not reported" else "Kernel device"


def _find_driver_module(path):
    # A modular driver's module symlink is kernel evidence; an absent link
    # does not prove that the driver is built in.
    current = Path(path)
    for candidate in (current, *current.parents):
        if str(candidate) in {"/", "/sys", "/sys/devices"}:
            break
        driver_link = candidate / "driver"
        try:
            module_link = driver_link / "module"
            if driver_link.is_symlink() and module_link.is_symlink():
                return module_link.resolve(strict=False).name
        except OSError:
            continue
    return "Not reported"


def _classify_device(name, capabilities):
    key_bits = set(capabilities.get("key", {}).get("bits", []))
    rel_bits = set(capabilities.get("rel", {}).get("bits", []))
    abs_bits = set(capabilities.get("abs", {}).get("bits", []))
    sw_bits = set(capabilities.get("sw", {}).get("bits", []))
    prop_bits = set(capabilities.get("properties", {}).get("bits", []))
    lower_name = str(name or "").lower()

    keyboard = 30 in key_bits and 28 in key_bits
    touchpad = (
        (2 in prop_bits or 3 in prop_bits or "touchpad" in lower_name)
        and 0 in abs_bits
        and 1 in abs_bits
    )
    touchscreen = (
        (1 in prop_bits or "touchscreen" in lower_name)
        and 0 in abs_bits
        and 1 in abs_bits
        and 0x14A in key_bits
    )
    tablet = (
        any(code in key_bits for code in (0x140, 0x141, 0x142, 0x143, 0x144))
        or "tablet" in lower_name
    )
    gamepad = 0x130 in key_bits or "gamepad" in lower_name or "joystick" in lower_name
    pointer = (
        0 in rel_bits
        and 1 in rel_bits
        and (any(code in key_bits for code in range(0x110, 0x118)) or 0 in prop_bits)
    )
    sensor = bool(sw_bits) or 6 in prop_bits

    tags = []
    if keyboard:
        tags.append("Keyboard")
    if touchpad:
        tags.append("Touchpad")
    if touchscreen:
        tags.append("Touchscreen")
    if tablet:
        tags.append("Tablet")
    if gamepad:
        tags.append("Gamepad")
    if pointer:
        tags.append("Pointer")
    if sensor:
        tags.append("Switch / Sensor")

    # Keep classification explicitly presentation-derived; never coerce a mixed
    # capability set into one supposedly kernel-authoritative class.
    tags = list(dict.fromkeys(tags))
    if not tags:
        return "Other", ["Other"]
    if len(tags) == 1:
        return tags[0], tags
    return "Mixed: " + " + ".join(tags), tags


def _collect_event_nodes_raw():
    rows = []
    if not _SYS_INPUT.is_dir():
        raise FileNotFoundError(f"Linux input sysfs inventory is unavailable: {_SYS_INPUT}")
    for entry in sorted(_SYS_INPUT.iterdir(), key=lambda item: item.name):
        if not _EVENT_ID_RE.match(entry.name):
            continue
        try:
            resolved = entry.resolve(strict=False)
        except OSError:
            # Hot-unplug can remove a sysfs symlink during enumeration.
            continue
        if not entry.exists():
            continue
        input_id = _input_id_from_resolved_path(resolved)
        node_path = _DEV_INPUT / entry.name
        dev_path = entry / "dev"
        dev_state, dev_raw = _read_text(dev_path)
        if dev_state == "observed" and re.fullmatch(r"\d+:\d+", dev_raw):
            major_minor = dev_raw
            major_minor_source = str(dev_path)
        elif dev_state == "observed":
            major_minor = "Error: invalid sysfs device number"
            major_minor_source = str(dev_path)
        else:
            major_minor = _display_read_state(dev_state, dev_raw)
            major_minor_source = str(dev_path)
        permissions = "Unavailable"
        presence = "Not present"
        try:
            info = node_path.stat()  # stat metadata only: the event device is never opened.
            presence = "Present" if stat.S_ISCHR(info.st_mode) else "Present (not a character device)"
            permissions = stat.filemode(info.st_mode)
            if dev_state != "observed" and stat.S_ISCHR(info.st_mode):
                major_minor = f"{os.major(info.st_rdev)}:{os.minor(info.st_rdev)}"
                major_minor_source = f"{node_path} (stat)"
        except PermissionError:
            presence = "Restricted"
            permissions = "Restricted"
        except FileNotFoundError:
            pass
        except OSError as exc:
            presence = f"Error: {exc}"

        rows.append({
            "event_node": entry.name,
            "event_path": str(node_path),
            "input_id": input_id,
            "sysfs_path": str(resolved),
            "major_minor": major_minor,
            "major_minor_source": major_minor_source,
            "permissions": permissions,
            "presence": presence,
        })
    return rows


def _collect_input_devices():
    events = _collect_event_nodes_raw()
    events_by_input = {}
    for row in events:
        events_by_input.setdefault(row.get("input_id", ""), []).append(row)

    devices = []

    for entry in sorted(_SYS_INPUT.iterdir(), key=lambda item: item.name):
        if not _INPUT_ID_RE.match(entry.name):
            continue

        try:
            resolved = entry.resolve(strict=False)
        except OSError:
            # A disappearing inputN entry must not discard other devices.
            continue
        if not entry.exists():
            continue
        parent_path = _input_parent(resolved)
        name_state, name_raw = _read_text(entry / "name")
        name = name_raw if name_state == "observed" and name_raw else entry.name
        phys_state, phys_raw = _read_text(entry / "phys")
        uniq_state, uniq_raw = _read_text(entry / "uniq")

        bus_state, bus_value, bus_raw = _read_hex_id(entry / "id" / "bustype")
        vendor_state, vendor_value, vendor_raw = _read_hex_id(entry / "id" / "vendor")
        product_state, product_value, product_raw = _read_hex_id(entry / "id" / "product")
        version_state, version_value, version_raw = _read_hex_id(entry / "id" / "version")
        bus = _bus_name(bus_value) if bus_state == "observed" else _display_read_state(bus_state, bus_raw)

        capabilities = {}
        for family_key, family_label, mapping in _CAPABILITY_FAMILIES:
            path = entry / "properties" if family_key == "properties" else entry / "capabilities" / family_key
            state, raw = _read_text(path)
            shown_raw = _display_read_state(state, raw)
            summary, names, unknown, bits = _decode_bitmap(raw if state == "observed" else "", mapping)
            if state != "observed":
                summary = shown_raw
            capabilities[family_key] = {
                "label": family_label,
                "state": state,
                "raw": shown_raw,
                "decoded": summary,
                "names": names,
                "unknown": unknown,
                "bits": bits,
                "source": str(path),
            }

        classification, type_tags = _classify_device(name, capabilities)
        event_names = [item["event_node"] for item in events_by_input.get(entry.name, [])]
        driver = _find_driver(parent_path)
        kernel_module = _find_driver_module(parent_path)
        physical_path = _display_read_state(phys_state, phys_raw)
        if physical_path == "(empty)":
            physical_path = "Not reported"

        devices.append({
            "device": name,
            "input_id": entry.name,
            "classification": classification,
            "_type_tags": type_tags,
            "event_nodes": ", ".join(event_names) if event_names else "None reported",
            "_event_node_names": event_names,
            "bus": bus,
            "bus_raw": _display_read_state(bus_state, bus_raw),
            "vendor_product": f"{_format_hex_id(vendor_value)}:{_format_hex_id(product_value)}",
            "vendor_raw": _display_read_state(vendor_state, vendor_raw),
            "product_raw": _display_read_state(product_state, product_raw),
            "version_raw": _display_read_state(version_state, version_raw),
            "driver": driver,
            "kernel_module": kernel_module,
            "physical_path": physical_path,
            "uniq": uniq_raw if uniq_state == "observed" else "",
            "uniq_state": uniq_state,
            "sysfs_path": str(resolved),
            "parent_path": str(parent_path),
            "parent_name": parent_path.name or "Not reported",
            "relationship": _relationship_label(bus, parent_path),
            "capabilities": capabilities,
        })

    devices.sort(key=lambda record: (record.get("device", "").lower(), record.get("input_id", "")))
    return devices, events


def _build_views():
    devices, raw_events = _collect_input_devices()
    by_input = {device["input_id"]: device for device in devices}

    event_rows = []
    for event in raw_events:
        device = by_input.get(event.get("input_id"), {})
        event_rows.append({
            "event_node": event["event_node"],
            "event_path": event["event_path"],
            "device": device.get("device", event.get("input_id") or "Not reported"),
            "input_id": event.get("input_id") or "Not reported",
            "major_minor": event["major_minor"],
            "major_minor_source": event["major_minor_source"],
            "permissions": event["permissions"],
            "presence": event["presence"],
            "driver": device.get("driver", "Not reported"),
            "kernel_module": device.get("kernel_module", "Not reported"),
            "physical_path": device.get("physical_path", "Not reported"),
            "sysfs_path": event.get("sysfs_path", ""),
            "device_sysfs_path": device.get("sysfs_path", ""),
        })
    event_rows.sort(key=lambda record: record.get("event_node", ""))

    capability_rows = []
    for device in devices:
        for family_key, family_label, _mapping in _CAPABILITY_FAMILIES:
            cap = device["capabilities"][family_key]
            capability_rows.append({
                "device": device["device"],
                "input_id": device["input_id"],
                "capability": family_label,
                "family_key": family_key,
                "raw_bitmap": cap["raw"],
                "decoded": cap["decoded"],
                "state": cap["state"],
                "source": cap["source"],
                "_decoded_names": cap["names"],
                "_unknown_bits": cap["unknown"],
                "_set_bits": cap["bits"],
            })

    relationship_rows = []
    for device in devices:
        relationship_rows.append({
            "input_device": device["device"],
            "input_id": device["input_id"],
            "bus_parent": f"{device['bus']} / {device['parent_name']}",
            "bus": device["bus"],
            "parent": device["parent_name"],
            "driver": device["driver"],
            "kernel_module": device["kernel_module"],
            "relationship": device["relationship"],
            "hardware_path": device["parent_path"],
            "input_sysfs_path": device["sysfs_path"],
            "physical_path": device["physical_path"],
        })

    return {
        "Devices": devices,
        "Event Nodes": event_rows,
        "Capabilities": capability_rows,
        "Relationships": relationship_rows,
    }


class InputDevicesOptionsDialog(QDialog):
    """Kernel-Modules-authoritative Options shell adapted only to this applet's domain."""

    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.setWindowTitle("Options — Input Devices")
        self.resize(980, 720)

        root = QVBoxLayout(self)
        tabs = QTabWidget()
        root.addWidget(tabs, 1)

        appearance_page = QWidget()
        appearance_layout = QVBoxLayout(appearance_page)
        appearance_layout.setContentsMargins(12, 12, 12, 12)
        appearance_layout.setSpacing(10)

        appearance_heading = QLabel("Metadata display")
        heading_font = appearance_heading.font()
        heading_font.setBold(True)
        appearance_heading.setFont(heading_font)
        appearance_layout.addWidget(appearance_heading)

        appearance_note = QLabel(
            "Choose how the inventory and Metadata Details panes are arranged. "
            "This Input Devices setting is remembered."
        )
        appearance_note.setWordWrap(True)
        appearance_layout.addWidget(appearance_note)

        layout_row = QHBoxLayout()
        layout_row.addWidget(QLabel("Record details layout:"))
        self.layout_combo = QComboBox()
        self.layout_combo.addItems(["Horizontal", "Vertical"])
        self.layout_combo.setCurrentText(
            "Vertical" if owner.details_orientation == "vertical" else "Horizontal"
        )
        self.layout_combo.currentTextChanged.connect(self._layout_changed)
        layout_row.addWidget(self.layout_combo)
        layout_row.addStretch(1)
        appearance_layout.addLayout(layout_row)

        self.show_metadata_panel = QCheckBox("Show Metadata Details panel (F3)")
        self.show_metadata_panel.setChecked(owner.metadata_panel_visible)
        self.show_metadata_panel.toggled.connect(self._metadata_panel_changed)
        appearance_layout.addWidget(self.show_metadata_panel)

        shortcut_note = QLabel(
            "F3 hides/restores Metadata Details. Shift+F5 refreshes the active inventory. "
            "Ctrl+L toggles Horizontal/Vertical layout. Ctrl+/ opens Options."
        )
        shortcut_note.setWordWrap(True)
        appearance_layout.addWidget(shortcut_note)
        appearance_layout.addStretch(1)
        tabs.addTab(appearance_page, "Appearance")

        sources_page = QWidget()
        sources_layout = QVBoxLayout(sources_page)
        sources_layout.setContentsMargins(12, 12, 12, 12)
        sources_layout.setSpacing(10)

        sources_heading = QLabel("Data Sources")
        sources_heading_font = sources_heading.font()
        sources_heading_font.setBold(True)
        sources_heading_font.setPointSize(max(sources_heading_font.pointSize(), 11))
        sources_heading.setFont(sources_heading_font)
        sources_layout.addWidget(sources_heading)

        sources_note = QLabel("Linux interfaces used by this read-only input-subsystem inspector.")
        sources_note.setWordWrap(True)
        sources_layout.addWidget(sources_note)

        sources_text = QTextEdit()
        sources_text.setReadOnly(True)
        sources_text.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        chosen_font = getattr(owner, "_metadata_font", None)
        if chosen_font is not None:
            sources_text.setFont(chosen_font)
            sources_text.document().setDefaultFont(chosen_font)
            sources_text.setCurrentFont(chosen_font)
            font_rule = metadata_font_qss(chosen_font)
        else:
            font_rule = ""
        sources_text.setStyleSheet(
            "QTextEdit { "
            + font_rule
            + " background-color: #151719; color: #dcdcdc; "
              "border: 1px solid #333333; }"
        )

        source_key_format = QTextCharFormat()
        source_key_format.setForeground(QColor("#9cdcfe"))
        source_key_format.setFontWeight(600)
        source_value_format = QTextCharFormat()
        source_value_format.setForeground(QColor("#dcdcdc"))

        cursor = sources_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        for line in owner.sources_text().splitlines():
            if line and not line[:1].isspace():
                cursor.insertText(line + "\n", source_key_format)
            else:
                cursor.insertText(line + "\n", source_value_format)
        sources_text.setTextCursor(cursor)
        sources_text.moveCursor(QTextCursor.MoveOperation.Start)
        sources_layout.addWidget(sources_text, 1)
        tabs.addTab(sources_page, "Sources")

        export_page = QWidget()
        export_layout = QVBoxLayout(export_page)
        export_layout.setContentsMargins(12, 12, 12, 12)
        export_layout.setSpacing(10)

        export_heading = QLabel("Export details")
        export_heading_font = export_heading.font()
        export_heading_font.setBold(True)
        export_heading.setFont(export_heading_font)
        export_layout.addWidget(export_heading)

        export_note = QLabel(
            f"Select the {owner.active_view} details to include in the export."
        )
        export_note.setWordWrap(True)
        export_layout.addWidget(export_note)

        self.export_checks = []
        for column_id, label, _width, _alignment in owner.columns:
            checkbox = QCheckBox(label)
            checkbox.setChecked(True)
            export_layout.addWidget(checkbox)
            self.export_checks.append((column_id, label, checkbox))

        self.export_metadata = QCheckBox("Metadata Details")
        self.export_metadata.setChecked(False)
        export_layout.addWidget(self.export_metadata)

        export_layout.addStretch(1)
        export_row = QHBoxLayout()
        export_row.addStretch(1)
        export_button = QPushButton("Export...")
        export_button.clicked.connect(self._export_selected)
        export_row.addWidget(export_button)
        export_layout.addLayout(export_row)
        tabs.addTab(export_page, "Export")

        about_page = QWidget()
        about_layout = QVBoxLayout(about_page)
        about_layout.setContentsMargins(24, 20, 24, 18)
        about_layout.setSpacing(8)

        icon_label = QLabel()
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFixedSize(112, 112)
        icon_path = Path(__file__).resolve().parent / "icon.png"
        if icon_path.is_file():
            pixmap = QPixmap(str(icon_path))
            if not pixmap.isNull():
                icon_label.setPixmap(
                    pixmap.scaled(
                        112,
                        112,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
        about_layout.addWidget(icon_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        name = QLabel("<h2 style='margin:0'>Input Devices</h2>")
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(name)

        version = QLabel(f"Version {APPLET_VERSION}")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(version)

        slogan = QLabel("<b>Expose. Explore. Explain.</b>")
        slogan.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(slogan)

        description = QLabel(
            "A read-only LinSpectacles applet for inspecting Linux input devices, "
            "event-node metadata, kernel-exposed capabilities and hardware/driver relationships "
            "without capturing live input events."
        )
        description.setWordWrap(True)
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(description)

        details = QLabel(
            "<b>Build:</b> Standalone LinSpectacles applet<br>"
            "<b>Organisation ID:</b> "
            "<a href='https://github.com/linspectacles/'>linspectacles</a><br>"
            f"<b>Applet ID:</b> {APPLET_ID}"
        )
        details.setWordWrap(True)
        details.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextBrowserInteraction
            | Qt.TextInteractionFlag.TextSelectableByMouse
        )
        details.setOpenExternalLinks(True)
        details.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(details)

        copyright_label = QLabel(
            "Copyright © 2026 "
            "<a href='https://github.com/brunonlinespace'>brunonlinespace</a>"
        )
        copyright_label.setOpenExternalLinks(True)
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(copyright_label)

        license_label = QLabel("Licensed under GNU GPLv3 or later.")
        license_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(license_label)

        root_path = Path(__file__).resolve().parent.parent
        readme_url = QUrl.fromLocalFile(str(root_path / "README.md")).toString()
        license_url = QUrl.fromLocalFile(str(root_path / "LICENSE")).toString()
        links = QLabel(
            f"<a href='{readme_url}'>README</a> "
            "&nbsp;·&nbsp; "
            f"<a href='{license_url}'>License</a> "
            "&nbsp;·&nbsp; "
            "<a href='https://github.com/linspectacles/input-devices'>Repository</a>"
        )
        links.setOpenExternalLinks(True)
        links.setAlignment(Qt.AlignmentFlag.AlignCenter)
        about_layout.addWidget(links)
        about_layout.addStretch(1)
        tabs.addTab(about_page, "About")

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _layout_changed(self, text):
        self.owner.set_details_orientation(text.lower(), persist=True)

    def _metadata_panel_changed(self, visible):
        self.owner.set_metadata_panel_visible(visible, persist=True)

    def _export_selected(self):
        selected = []
        for column_id, label, checkbox in self.export_checks:
            if checkbox.isChecked():
                selected.append((column_id, label, 120, "left"))

        include_metadata = self.export_metadata.isChecked()
        if not selected and not include_metadata:
            QMessageBox.information(self, "Export", "Select at least one detail to export.")
            return

        if not self.owner.get_export_records():
            QMessageBox.information(self, "Export", "There is no collected data to export yet.")
            return

        records = []
        for source_record in self.owner.get_export_records():
            record = dict(source_record)
            if include_metadata:
                record["metadata_details"] = self.owner.metadata_details_for_export(source_record)
            records.append(record)

        if include_metadata:
            selected.append(("metadata_details", "Metadata Details", 300, "left"))

        path = export_records_dialog(
            self,
            f"{APPLET_NAME} — {self.owner.active_view}",
            records,
            columns=selected,
        )
        if path is not None:
            self.owner.set_status(f"Exported data to {path}")


class InputDevicesTab(BaseInspectorTab):
    NUMERIC_COLUMNS = set()

    def __init__(self, parent=None):
        self.active_view = "Devices"
        super().__init__(
            "Total Input Devices",
            _VIEW_COLUMNS["Devices"],
            _DEVICE_TYPES,
            parent,
        )
        self.export_title = APPLET_NAME
        self._view_data = {view: [] for view in _VIEW_COLUMNS}
        self._view_hidden_columns = self._load_view_hidden_columns()
        self._columns_configured = False
        self._host_column_visibility_callback = None
        self._event_filter_ids = {}
        self.column_visibility.set_changed_callback(self._columns_changed)

        # Kernel Modules authoritative compact top row, with the one domain-required
        # addition: a view selector for the four inventories defined by the handoff.
        self.view_label = QLabel("View:")
        self.view_label.setStyleSheet("font-weight: 600;")
        self.view_combo = QComboBox()
        self.view_combo.addItems(list(_VIEW_COLUMNS))
        self.view_combo.setMinimumWidth(145)
        self.view_combo.currentTextChanged.connect(self._view_changed)
        refresh_index = self.dash_layout.indexOf(self.refresh_btn)
        self.dash_layout.insertWidget(refresh_index, self.view_label)
        self.dash_layout.insertWidget(refresh_index + 1, self.view_combo)

        self.details_orientation = "horizontal"
        self._load_details_orientation()
        self.metadata_panel_visible = True
        self._load_metadata_panel_visibility()

        self.export_btn.setText("Options...")
        try:
            self.export_btn.clicked.disconnect()
        except TypeError:
            pass
        self.export_btn.clicked.connect(self.show_options)
        self.export_btn.setEnabled(True)

        self._shortcuts = []
        self._install_shortcuts()
        self._configure_view("Devices", filter_now=False)
        self.load_modules()

    @staticmethod
    def _view_columns_key(view):
        return f"hidden_columns/{view.lower().replace(' ', '_')}"

    def _load_view_hidden_columns(self):
        settings = QSettings("brunonlinespace", "Input Devices")
        result = {}
        for view, columns in _VIEW_COLUMNS.items():
            raw = settings.value(self._view_columns_key(view), [])
            values = raw if isinstance(raw, (list, tuple)) else ([raw] if raw else [])
            known = {column[0] for column in columns}
            result[view] = [str(value) for value in values if str(value) in known]
        return result

    def _columns_changed(self, hidden):
        hidden = list(hidden)
        self._view_hidden_columns[self.active_view] = hidden
        settings = QSettings("brunonlinespace", "Input Devices")
        settings.setValue(self._view_columns_key(self.active_view), hidden)
        settings.sync()
        # The host's legacy hidden_columns setting is one list per applet,
        # so only the initial Devices view should update that setting.
        if self.active_view == "Devices" and callable(self._host_column_visibility_callback):
            self._host_column_visibility_callback(hidden)

    def apply_host_settings(self, settings=None, column_visibility_callback=None):
        settings = dict(settings or {})
        self._host_column_visibility_callback = column_visibility_callback
        if "hidden_columns" not in settings:
            settings["hidden_columns"] = self._view_hidden_columns[self.active_view]
        super().apply_host_settings(settings, self._columns_changed)
        self._view_hidden_columns[self.active_view] = self.column_visibility.hidden_columns()

    def _view_changed(self, view):
        if view in _VIEW_COLUMNS:
            self._configure_view(view, filter_now=True)

    def _configure_view(self, view, *, filter_now=True, search_text=None, selected_filter=None):
        if self._columns_configured:
            self._view_hidden_columns[self.active_view] = self.column_visibility.hidden_columns()
        self.active_view = view
        self.columns = list(_VIEW_COLUMNS[view])
        self.table.setSortingEnabled(False)
        self.table.setColumnCount(len(self.columns))
        self.table.setHorizontalHeaderLabels([column[1] for column in self.columns])
        for index, (_column_id, _label, width, _alignment) in enumerate(self.columns):
            self.table.setColumnWidth(index, width)

        self.column_visibility.columns = list(self.columns)
        self.column_visibility.apply_hidden(self._view_hidden_columns[view])
        self._columns_configured = True

        if view == "Devices":
            self.total_label_text = "Total Input Devices"
            filter_label = "Type:"
            filter_values = list(_DEVICE_TYPES)
            placeholder = "Search input devices..."
        elif view == "Event Nodes":
            self.total_label_text = "Total Event Nodes"
            filter_label = "Device:"
            self._event_filter_ids = {
                f"{record['device']} [{record['input_id']}]": record["input_id"]
                for record in self._view_data.get(view, [])
                if record.get("input_id") and record["input_id"] != "Not reported"
            }
            filter_values = ["All Devices", *sorted(self._event_filter_ids, key=str.lower)]
            placeholder = "Search event nodes..."
        elif view == "Capabilities":
            self.total_label_text = "Total Capability Records"
            filter_label = "Capability:"
            filter_values = ["All", *[label for _key, label, _mapping in _CAPABILITY_FAMILIES]]
            placeholder = "Search capabilities..."
        else:
            self.total_label_text = "Total Relationships"
            filter_label = "Bus:"
            buses = sorted(
                {record.get("bus", "") for record in self._view_data.get(view, []) if record.get("bus")},
                key=str.lower,
            )
            filter_values = ["All Buses", *buses]
            placeholder = "Search relationships..."

        self.category_label.setText(filter_label)
        blocked = self.category_dropdown.blockSignals(True)
        self.category_dropdown.clear()
        self.category_dropdown.addItems(filter_values)
        if selected_filter in filter_values:
            self.category_dropdown.setCurrentText(selected_filter)
        else:
            self.category_dropdown.setCurrentIndex(0)
        self.category_dropdown.blockSignals(blocked)

        search_blocked = self.search_entry.blockSignals(True)
        self.search_entry.setText(search_text or "")
        self.search_entry.setPlaceholderText(placeholder)
        self.search_entry.blockSignals(search_blocked)

        self.modules_data = self._view_data.get(view, [])
        self.stats_label.setText(f"{self.total_label_text}: {len(self.modules_data)}")
        if filter_now:
            self.filter_modules()

    def load_modules(self):
        search_text = self.search_entry.text() if hasattr(self, "search_entry") else ""
        selected_filter = (
            self.category_dropdown.currentText()
            if hasattr(self, "category_dropdown")
            else None
        )
        try:
            self._view_data = _build_views()
            self._configure_view(
                self.active_view,
                filter_now=False,
                search_text=search_text,
                selected_filter=selected_filter,
            )
            self.filter_modules()
            device_count = len(self._view_data["Devices"])
            event_count = len(self._view_data["Event Nodes"])
            self.set_status(
                f"Refreshed Linux input inventory: {device_count} device(s), {event_count} event node(s)."
            )
        except Exception as exc:
            # Keep the last completed snapshot if sysfs changes or cannot be
            # enumerated during refresh. Never present it as a fresh scan.
            had_previous = any(self._view_data.values())
            self.set_status(
                f"Refresh failed; showing previous inventory: {exc}"
                if had_previous else f"Error reading Linux input subsystem: {exc}"
            )

    def _record_matches_filter(self, record, selected):
        if self.active_view == "Devices":
            if selected == "All Types":
                return True
            if selected == "Mixed":
                return str(record.get("classification", "")).startswith("Mixed:")
            return selected in record.get("_type_tags", [])
        if self.active_view == "Event Nodes":
            return selected == "All Devices" or record.get("input_id") == self._event_filter_ids.get(selected)
        if self.active_view == "Capabilities":
            return selected == "All" or record.get("capability") == selected
        return selected == "All Buses" or record.get("bus") == selected

    def filter_modules(self, *_):
        query = self.search_entry.text().strip().lower()
        selected_filter = self.category_dropdown.currentText()

        matches = []
        for record in self.modules_data:
            match_filter = self._record_matches_filter(record, selected_filter)
            # Search the fields presented in the active inventory only:
            # never search private uniq values or nested capability objects.
            match_query = not query or any(
                query in str(record.get(column_id, "")).lower()
                for column_id, _label, _width, _alignment in self.columns
            )
            if match_filter and match_query:
                matches.append(record)

        blocked = self.table.blockSignals(True)
        try:
            self.clear_info()
            self.table.clearSelection()
            self.table.setCurrentCell(-1, -1)
            self.table.setSortingEnabled(False)
            self.table.setRowCount(len(matches))

            for row, record in enumerate(matches):
                for column_index, (column_id, _label, _width, alignment) in enumerate(self.columns):
                    display = str(record.get(column_id, ""))
                    item = QTableWidgetItem(display)
                    if column_index == 0:
                        item.setData(Qt.ItemDataRole.UserRole, record)
                    item.setTextAlignment(
                        (Qt.AlignmentFlag.AlignRight if alignment == "right" else Qt.AlignmentFlag.AlignLeft)
                        | Qt.AlignmentFlag.AlignVCenter
                    )
                    self.style_table_item(item, column_id, record)
                    self.table.setItem(row, column_index, item)

            if matches:
                self.table.setCurrentCell(0, 0)
                self.table.selectRow(0)
        finally:
            self.table.blockSignals(blocked)

        if matches:
            self.on_module_select()
        else:
            self.clear_info()
            self.set_status(f"No {self.active_view.lower()} match the current filter.")

        # Show a count whenever search is active or a non-default selector is selected.
        defaults = {
            "Devices": "All Types",
            "Event Nodes": "All Devices",
            "Capabilities": "All",
            "Relationships": "All Buses",
        }
        if query or selected_filter != defaults[self.active_view]:
            self.filter_status_lbl.setText(
                f"(Showing {len(matches)} of {len(self.modules_data)} items)"
            )
        else:
            self.filter_status_lbl.clear()

    def on_module_select(self):
        record = self.current_record()
        if not record:
            return
        self._render_record_details(record)
        if self.active_view == "Devices":
            self.set_status(f"Inspecting input device [{record.get('device', '')}].")
        elif self.active_view == "Event Nodes":
            self.set_status(f"Inspecting event-node metadata [{record.get('event_node', '')}] without opening it.")
        elif self.active_view == "Capabilities":
            self.set_status(
                f"Inspecting {record.get('capability', '').lower()} for [{record.get('device', '')}]."
            )
        else:
            self.set_status(f"Inspecting hardware/driver relationship for [{record.get('input_device', '')}].")

    def _render_record_details(self, record):
        self.clear_info()
        if self.active_view == "Devices":
            self._render_device_details(record)
        elif self.active_view == "Event Nodes":
            self._render_event_details(record)
        elif self.active_view == "Capabilities":
            self._render_capability_details(record)
        else:
            self._render_relationship_details(record)
        self.info_text.moveCursor(QTextCursor.MoveOperation.Start)
        self.info_text.verticalScrollBar().setValue(0)

    def _render_device_details(self, record):
        self.append_info("--- Input Device ---\n")
        self.append_key_value("Device", record.get("device", "Not reported"))
        self.append_key_value("Kernel Input ID", record.get("input_id", "Not reported"))
        self.append_key_value("Type / Classification", record.get("classification", "Other"))
        self.append_info(
            "Classification note: this is a LinSpectacles presentation aid derived from reported input capabilities/properties; it is not presented as a kernel-authoritative device class.\n"
        )

        self.append_info("\n--- Identity ---\n")
        self.append_key_value("Bus", record.get("bus", "Not reported"))
        self.append_key_value("Bus Type (raw)", record.get("bus_raw", "Unavailable"))
        self.append_key_value("Vendor:Product", record.get("vendor_product", "----:----"))
        self.append_key_value("Vendor ID (raw)", record.get("vendor_raw", "Unavailable"))
        self.append_key_value("Product ID (raw)", record.get("product_raw", "Unavailable"))
        self.append_key_value("Version (raw)", record.get("version_raw", "Unavailable"))
        if record.get("uniq"):
            self.append_key_value("Unique Identifier", record["uniq"])
            self.append_info(
                "Privacy note: this field can persistently identify some hardware and is intentionally omitted from the main inventory.\n"
            )

        self.append_info("\n--- Event Interfaces ---\n")
        self.append_key_value("Event Node(s)", record.get("event_nodes", "None reported"))
        self.append_info(
            "Safety note: event nodes are inventoried by sysfs relationship and filesystem stat metadata only; Input Devices never opens them to capture input events.\n"
        )

        self.append_info("\n--- Capabilities ---\n")
        for family_key, family_label, _mapping in _CAPABILITY_FAMILIES:
            cap = record.get("capabilities", {}).get(family_key, {})
            self.append_key_value(f"{family_label} (raw)", cap.get("raw", "Unavailable"))

        self.append_info("\n--- Paths / Relationships ---\n")
        self.append_key_value("Physical Path", record.get("physical_path", "Not reported"))
        self.append_key_value("Driver", record.get("driver", "Not reported"))
        self.append_key_value("Kernel Module", record.get("kernel_module", "Not reported"))
        self.append_key_value("Relationship", record.get("relationship", "Not reported"))
        self.append_key_value("Input sysfs Path", record.get("sysfs_path", "Not reported"))
        self.append_key_value("Underlying Hardware Path", record.get("parent_path", "Not reported"))
        self.append_info(
            "Topology note: this applet exposes only the context needed to explain the input relationship; Hardware Topology remains authoritative for broader machine topology.\n"
        )

    def _render_event_details(self, record):
        self.append_info("--- Event Node ---\n")
        self.append_key_value("Event Node", record.get("event_node", "Not reported"))
        self.append_key_value("Device Path", record.get("event_path", "Not reported"))
        self.append_key_value("Presence", record.get("presence", "Not reported"))
        self.append_key_value("Major:Minor", record.get("major_minor", "Unavailable"))
        self.append_key_value("Major:Minor Source", record.get("major_minor_source", "Not reported"))
        self.append_key_value("Permissions", record.get("permissions", "Unavailable"))
        self.append_info(
            "Acquisition note: /dev/input is queried only for node presence and stat metadata. No event node is opened or read.\n"
        )

        self.append_info("\n--- Input Relationship ---\n")
        self.append_key_value("Device", record.get("device", "Not reported"))
        self.append_key_value("Kernel Input ID", record.get("input_id", "Not reported"))
        self.append_key_value("Driver", record.get("driver", "Not reported"))
        self.append_key_value("Kernel Module", record.get("kernel_module", "Not reported"))
        self.append_key_value("Physical Path", record.get("physical_path", "Not reported"))
        self.append_key_value("Event sysfs Path", record.get("sysfs_path", "Not reported"))
        self.append_key_value("Input sysfs Path", record.get("device_sysfs_path", "Not reported"))

    def _render_capability_details(self, record):
        self.append_info("--- Capability Evidence ---\n")
        self.append_key_value("Device", record.get("device", "Not reported"))
        self.append_key_value("Kernel Input ID", record.get("input_id", "Not reported"))
        self.append_key_value("Capability Family", record.get("capability", "Not reported"))
        self.append_key_value("Source", record.get("source", "Not reported"))
        self.append_key_value("Acquisition State", record.get("state", "Not reported"))
        self.append_key_value("Raw Bitmap", record.get("raw_bitmap", "Unavailable"))

        self.append_info("\n--- Decoded Well-known Codes ---\n")
        names = record.get("_decoded_names", [])
        unknown = record.get("_unknown_bits", [])
        set_bits = record.get("_set_bits", [])
        if names:
            for name in names:
                self.append_info(name + "\n")
        elif record.get("state") == "observed" and not set_bits:
            self.append_info("No capability bits reported.\n")
        else:
            self.append_info("No mapped well-known codes decoded.\n")
        if unknown:
            self.append_key_value("Unmapped Set Bit Indices", ", ".join(str(bit) for bit in unknown))
        if set_bits:
            self.append_key_value("All Set Bit Indices", ", ".join(str(bit) for bit in set_bits))
        self.append_info(
            "Evidence note: decoded names are explanatory only. The raw kernel-exposed bitmap above is retained as the primary evidence and is never replaced by the decoded presentation.\n"
        )

    def _render_relationship_details(self, record):
        self.append_info("--- Input Relationship ---\n")
        self.append_key_value("Input Device", record.get("input_device", "Not reported"))
        self.append_key_value("Kernel Input ID", record.get("input_id", "Not reported"))
        self.append_key_value("Bus", record.get("bus", "Not reported"))
        self.append_key_value("Parent", record.get("parent", "Not reported"))
        self.append_key_value("Driver", record.get("driver", "Not reported"))
        self.append_key_value("Kernel Module", record.get("kernel_module", "Not reported"))
        self.append_key_value("Relationship", record.get("relationship", "Not reported"))
        self.append_key_value("Physical Path", record.get("physical_path", "Not reported"))
        self.append_key_value("Input sysfs Path", record.get("input_sysfs_path", "Not reported"))
        self.append_key_value("Hardware Path", record.get("hardware_path", "Not reported"))
        self.append_info(
            "Boundary note: this is contextual input-to-driver/hardware mapping only. Hardware Topology remains authoritative for broader USB/PCI/platform topology.\n"
        )

    @staticmethod
    def sources_text():
        return (
            "Input Devices is read-only. It does not capture live keyboard, pointer, touch, tablet or gamepad events.\n\n"
            "Input-device inventory, identity, properties and capability bitmaps\n"
            "  /sys/class/input/\n"
            "  /sys/class/input/input*/name\n"
            "  /sys/class/input/input*/phys\n"
            "  /sys/class/input/input*/uniq\n"
            "  /sys/class/input/input*/id/{bustype,vendor,product,version}\n"
            "  /sys/class/input/input*/properties\n"
            "  /sys/class/input/input*/capabilities/{ev,key,rel,abs,msc,led,snd,ff,sw}\n\n"
            "Event-node device identity and filesystem metadata\n"
            "  /sys/class/input/event*/dev (kernel major:minor)\n"
            "  /dev/input/event* (presence/permissions and stat fallback only)\n"
            "  event nodes are never opened or read\n\n"
            "Driver/device relationships\n"
            "  sysfs input/device/driver and driver/module symlinks\n"
            "  actual sysfs subsystem symlinks and resolved device paths\n\n"
            "Important distinctions\n"
            "  Classification is a presentation aid derived from reported capabilities/properties, not a kernel-authoritative device class.\n"
            "  Decoded capability names supplement rather than replace the raw sysfs bitmaps.\n"
            "  The uniq field can persistently identify some hardware; it is omitted from the main inventory and labelled in Metadata Details.\n"
            "  Hardware Topology remains authoritative for broader hardware topology.\n"
            "  Input Devices never writes uinput, remaps keys, changes calibration/libinput/XKB settings, controls LEDs/force feedback, modifies udev/hwdb, or rebinds drivers."
        )

    def show_options(self):
        dialog = InputDevicesOptionsDialog(self)
        dialog.exec()

    def _add_shortcut(self, sequence, callback):
        shortcut = QShortcut(QKeySequence(sequence), self)
        shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        shortcut.activated.connect(callback)
        self._shortcuts.append(shortcut)
        return shortcut

    def _install_shortcuts(self):
        self._add_shortcut("F3", self.toggle_metadata_panel)
        self._add_shortcut("Ctrl+L", self.toggle_details_orientation)
        self._add_shortcut("Shift+F5", self.load_modules)
        self._add_shortcut("Ctrl+/", self.show_options)

    def toggle_details_orientation(self):
        target = "vertical" if self.details_orientation == "horizontal" else "horizontal"
        self.set_details_orientation(target, persist=True)

    def _load_metadata_panel_visibility(self):
        settings = QSettings("brunonlinespace", "Input Devices")
        value = settings.value("metadata_panel_visible", True)
        if isinstance(value, str):
            visible = value.strip().lower() not in {"0", "false", "no", "off"}
        else:
            visible = bool(value)
        self.set_metadata_panel_visible(visible, persist=False)

    def set_metadata_panel_visible(self, visible, *, persist=True):
        self.metadata_panel_visible = bool(visible)
        details_panel = self.splitter.widget(1)
        if details_panel is not None:
            details_panel.setVisible(self.metadata_panel_visible)
        if self.metadata_panel_visible:
            self.set_details_orientation(self.details_orientation, persist=False)
        if persist:
            settings = QSettings("brunonlinespace", "Input Devices")
            settings.setValue("metadata_panel_visible", self.metadata_panel_visible)
            settings.sync()

    def toggle_metadata_panel(self):
        self.set_metadata_panel_visible(not self.metadata_panel_visible, persist=True)

    def _load_details_orientation(self):
        settings = QSettings("brunonlinespace", "Input Devices")
        orientation = str(settings.value("details_orientation", "horizontal") or "horizontal").lower()
        if orientation not in {"horizontal", "vertical"}:
            orientation = "horizontal"
        self.set_details_orientation(orientation, persist=False)

    def set_details_orientation(self, orientation, *, persist=True):
        orientation = str(orientation or "horizontal").lower()
        if orientation not in {"horizontal", "vertical"}:
            orientation = "horizontal"
        self.details_orientation = orientation

        details_panel = self.splitter.widget(1)
        details_layout = details_panel.layout() if details_panel is not None else None
        if orientation == "vertical":
            self.splitter.setOrientation(Qt.Orientation.Vertical)
            if details_layout is not None:
                details_layout.setContentsMargins(0, 8, 0, 0)
            self.splitter.setSizes([430, 330])
        else:
            self.splitter.setOrientation(Qt.Orientation.Horizontal)
            if details_layout is not None:
                details_layout.setContentsMargins(8, 0, 0, 0)
            self.splitter.setSizes([480, 700])

        if persist:
            settings = QSettings("brunonlinespace", "Input Devices")
            settings.setValue("details_orientation", orientation)
            settings.sync()

    def get_export_records(self):
        return list(self.modules_data)

    def metadata_details_for_export(self, record):
        original_info = self.info_text
        temp = QTextEdit()
        self.info_text = temp
        try:
            self._render_record_details(record)
            return temp.toPlainText()
        finally:
            self.info_text = original_info


def create_applet(parent=None):
    return InputDevicesTab(parent=parent)


def run_standalone():
    import sys
    from PyQt6.QtGui import QIcon
    from PyQt6.QtWidgets import QApplication, QMainWindow
    from ._support import STANDALONE_STYLESHEET

    app = QApplication(sys.argv)
    app.setApplicationName(APPLET_NAME)
    app.setOrganizationName(APPLET_AUTHOR)
    icon_path = Path(__file__).resolve().parent / "icon.png"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))
    app.setStyleSheet(STANDALONE_STYLESHEET)
    window = QMainWindow()
    if icon_path.is_file():
        window.setWindowIcon(QIcon(str(icon_path)))
    window.setWindowTitle(f"{APPLET_NAME} {APPLET_VERSION} — LinSpectacles Applet")
    window.resize(1200, 780)
    window.setCentralWidget(create_applet())
    window.show()
    return app.exec()
