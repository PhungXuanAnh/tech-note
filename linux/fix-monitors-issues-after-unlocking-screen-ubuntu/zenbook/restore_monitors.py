#!/usr/bin/python3
"""Keep the ZenBook's three monitors in the layout saved in monitors.xml."""

import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from gi.repository import Gio, GLib

MONITORS_XML = Path.home() / ".config/monitors.xml"
OUTPUTS = {"eDP-1", "HDMI-1", "DP-1"}

# The USB-C adapter sometimes drops to a bandwidth too low for the standard
# 148.5 MHz 1080p mode. This reduced-blanking mode needs only 138.5 MHz.
ADAPTER_OUTPUT = "DP-1"
ADAPTER_SIZE = "1920x1080"
ADAPTER_MODE = "1080rb"
ADAPTER_MODELINE = "138.50 1920 1968 2000 2080 1080 1083 1088 1111 +hsync -vsync"

SETTLE_MS = 250
WAKE_POLL_MS = 300
BLANK_DELAY_MS = 5000
POSITION_CHECK_SECONDS = 30
MAX_FAILED_FIXES = 3


def log(message):
    print(message, flush=True)


def xrandr(*args):
    return subprocess.run(
        ["xrandr", "--current", *args], capture_output=True, text=True, timeout=15
    )


def saved_layout():
    """Return ({output: "WxH+X+Y"}, primary output) from monitors.xml, or None."""
    for configuration in ET.parse(MONITORS_XML).iter("configuration"):
        layout = {}
        primary = None
        for logical_monitor in configuration.iter("logicalmonitor"):
            output = logical_monitor.findtext("monitor/monitorspec/connector")
            width = logical_monitor.findtext("monitor/mode/width")
            height = logical_monitor.findtext("monitor/mode/height")
            size = f"{width}x{height}"
            if output == ADAPTER_OUTPUT:
                size = ADAPTER_SIZE
            layout[output] = f"{size}+{logical_monitor.findtext('x')}+{logical_monitor.findtext('y')}"
            if logical_monitor.findtext("primary") == "yes":
                primary = output
        if set(layout) == OUTPUTS:
            return layout, primary
    return None


def current_layout(xrandr_output):
    """Return ({output: "WxH+X+Y"}, primary output); a dark output has geometry None."""
    layout = {}
    primary = None
    for line in xrandr_output.splitlines():
        connected = re.match(r"(\S+) connected (primary )?(\d+x\d+\+\d+\+\d+)?", line)
        if not connected:
            continue
        output, is_primary, geometry = connected.groups()
        layout[output] = geometry
        if is_primary:
            primary = output
    return layout, primary


def monitors_awake():
    [dpms_file] = Path("/sys/class/drm").glob("card*-eDP-1/dpms")
    return dpms_file.read_text().strip() == "On"


def gnome_blanked_monitors():
    """Tell whether X still counts the monitors as off, even if a modeset lit them up."""
    screen_state = subprocess.run(["xset", "q"], capture_output=True, text=True, timeout=15).stdout
    return "Monitor is Off" in screen_state


def add_adapter_mode(xrandr_output):
    if ADAPTER_MODE not in xrandr_output:
        xrandr("--newmode", ADAPTER_MODE, *ADAPTER_MODELINE.split())
    xrandr("--addmode", ADAPTER_OUTPUT, ADAPTER_MODE)


def apply_layout(layout, primary):
    args = []
    for output, geometry in layout.items():
        size, x, y = geometry.split("+")
        mode = ADAPTER_MODE if output == ADAPTER_OUTPUT else size
        args += ["--output", output, "--mode", mode, "--pos", f"{x}x{y}"]
        if output == primary:
            args.append("--primary")
    return xrandr(*args)


class MonitorRestorer:
    def __init__(self):
        self.locked = False
        self.check_positions_until = 0
        self.failed_fixes = 0
        self.pending_check = None
        self.pending_blank = None
        self.blanked_again = False

        self.session_bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        self.subscribe("org.gnome.Mutter.DisplayConfig", "MonitorsChanged", self.on_monitors_changed)
        self.subscribe("org.gnome.ScreenSaver", "ActiveChanged", self.on_lock_changed)

    def subscribe(self, interface, signal, callback):
        self.session_bus.signal_subscribe(
            None, interface, signal, None, None, Gio.DBusSignalFlags.NONE, callback
        )

    def on_monitors_changed(self, *_):
        self.schedule_check(SETTLE_MS)

    def on_lock_changed(self, _connection, _sender, _path, _interface, _signal, parameters):
        self.locked = parameters.unpack()[0]
        self.failed_fixes = 0
        self.blanked_again = False
        log("locked" if self.locked else "unlocked")
        if not self.locked:
            self.check_with_positions()

    def schedule_check(self, delay_ms):
        if self.pending_check:
            GLib.source_remove(self.pending_check)
        self.pending_check = GLib.timeout_add(delay_ms, self.run_pending_check)

    def run_pending_check(self):
        self.pending_check = None
        self.check()
        if self.locked:
            self.schedule_blank()
        return GLib.SOURCE_REMOVE

    def schedule_blank(self):
        if self.pending_blank:
            GLib.source_remove(self.pending_blank)
        self.pending_blank = GLib.timeout_add(BLANK_DELAY_MS, self.blank_again)

    def blank_again(self):
        self.pending_blank = None
        # Blanking can make a monitor reconnect and light up again, so doing it
        # more than once per lock could blink all night.
        if self.locked and not self.blanked_again and monitors_awake() and gnome_blanked_monitors():
            self.blanked_again = True
            log("monitors lit up while locked, blanking them again")
            subprocess.run(["xset", "dpms", "force", "off"], timeout=15)
        return GLib.SOURCE_REMOVE

    def check_with_positions(self):
        self.check_positions_until = time.monotonic() + POSITION_CHECK_SECONDS
        self.check()

    def needs_fix(self, layout, primary, saved):
        # Later than this, a moved monitor is the user rearranging them in Settings.
        if self.locked or time.monotonic() < self.check_positions_until:
            return (layout, primary) != saved
        geometry = layout[ADAPTER_OUTPUT]
        return geometry is None or not geometry.startswith(f"{ADAPTER_SIZE}+")

    def check(self):
        if self.failed_fixes >= MAX_FAILED_FIXES:
            return
        # A modeset would switch sleeping monitors back on.
        if not monitors_awake():
            self.schedule_check(WAKE_POLL_MS)
            return
        xrandr_output = xrandr().stdout
        layout, primary = current_layout(xrandr_output)
        if set(layout) != OUTPUTS:
            return
        saved = saved_layout()
        if saved is None:
            log(f"no layout for {sorted(OUTPUTS)} in {MONITORS_XML}")
            return
        if not self.needs_fix(layout, primary, saved):
            return

        started = time.monotonic()
        add_adapter_mode(xrandr_output)
        applied = apply_layout(*saved)
        seconds = time.monotonic() - started
        if current_layout(xrandr().stdout) == saved:
            self.failed_fixes = 0
            log(f"layout restored in {seconds:.1f}s, was {layout}")
            return
        self.failed_fixes += 1
        log(f"restore failed ({self.failed_fixes}/{MAX_FAILED_FIXES}): {applied.stderr.strip()}")


def main():
    # GNOME can restore the saved layout by itself only while this mode exists.
    add_adapter_mode(xrandr().stdout)
    restorer = MonitorRestorer()
    restorer.check_with_positions()
    log("watching monitors")
    GLib.MainLoop().run()


if __name__ == "__main__":
    main()
