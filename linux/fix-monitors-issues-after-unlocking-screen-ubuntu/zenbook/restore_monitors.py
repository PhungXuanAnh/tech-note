#!/usr/bin/python3
"""Keep the ZenBook's three monitors in the layout saved in monitors.xml."""

import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from gi.repository import Gio, GLib

MONITORS_XML = Path.home() / ".config/monitors.xml"
MONITOR_COUNT = 3

# The USB-C adapter sometimes drops to a bandwidth too low for the standard
# 148.5 MHz 1080p mode. These need less: 60 Hz first, then 50 Hz if that fails.
# Its output is DP-1, DP-2, ... depending on the USB-C port it is plugged into.
ADAPTER_PREFIX = "DP-"
ADAPTER_SIZE = "1920x1080"
ADAPTER_MODELINES = {
    "1080rb": "138.50 1920 1968 2000 2080 1080 1083 1088 1111 +hsync -vsync",
    "1080p50": "115.50 1920 1968 2000 2080 1080 1083 1088 1111 +hsync -vsync",
}

# GNOME rearranges the monitors in several steps. Changing them before it has been
# quiet this long makes both sides undo each other.
SETTLE_MS = 2000
WAKE_POLL_MS = 300
BLANK_DELAY_MS = 5000
LINK_CHECK_SECONDS = 1
ADAPTER_OFF_SECONDS = 4
POSITION_CHECK_SECONDS = 30
MAX_FAILED_FIXES = 3


def log(message):
    print(message, flush=True)


def xrandr(*args):
    return subprocess.run(
        ["xrandr", "--current", *args], capture_output=True, text=True, timeout=15
    )


def find_adapter(layout):
    """Return the output the USB-C adapter is on, or None."""
    for output in layout:
        if output.startswith(ADAPTER_PREFIX):
            return output
    return None


def saved_layout(monitors, adapter, adapter_size):
    """Return ({output: "WxH+X+Y"}, primary output) saved for these monitors, or None.

    monitors holds (output, serial) pairs: the same outputs are saved once per way
    the two external monitors were plugged in.
    """
    for configuration in ET.parse(MONITORS_XML).iter("configuration"):
        layout = {}
        saved_monitors = set()
        primary = None
        for logical_monitor in configuration.iter("logicalmonitor"):
            output = logical_monitor.findtext("monitor/monitorspec/connector")
            serial = logical_monitor.findtext("monitor/monitorspec/serial")
            saved_monitors.add((output, serial))
            width = logical_monitor.findtext("monitor/mode/width")
            height = logical_monitor.findtext("monitor/mode/height")
            size = f"{width}x{height}"
            if output == adapter:
                size = adapter_size
            layout[output] = f"{size}+{logical_monitor.findtext('x')}+{logical_monitor.findtext('y')}"
            if logical_monitor.findtext("primary") == "yes":
                primary = output
        if saved_monitors == monitors:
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


def adapter_status(xrandr_output, adapter):
    """Return (whether the link is good, modes the driver offers, largest first)."""
    link_good = True
    modes = []
    in_adapter_section = False
    for line in xrandr_output.splitlines():
        if re.match(r"\S", line):
            in_adapter_section = line.startswith(f"{adapter} ")
        elif in_adapter_section and "link-status:" in line:
            link_good = line.split()[1] == "Good"
        elif in_adapter_section and "MHz" in line:
            mode = line.split()[0]
            if mode not in ADAPTER_MODELINES:
                modes.append(mode)
    return link_good, modes


def adapter_has_size(layout, adapter, size):
    geometry = layout[adapter]
    return geometry is not None and geometry.startswith(f"{size}+")


def monitors_awake():
    [dpms_file] = Path("/sys/class/drm").glob("card*-eDP-1/dpms")
    return dpms_file.read_text().strip() == "On"


def gnome_blanked_monitors():
    """Tell whether X still counts the monitors as off, even if a modeset lit them up."""
    screen_state = subprocess.run(["xset", "q"], capture_output=True, text=True, timeout=15).stdout
    return "Monitor is Off" in screen_state


def add_adapter_modes(xrandr_output, adapter):
    for mode, modeline in ADAPTER_MODELINES.items():
        if mode not in xrandr_output:
            xrandr("--newmode", mode, *modeline.split())
        xrandr("--addmode", adapter, mode)


def apply_layout(layout, primary, adapter, adapter_mode):
    args = []
    for output, geometry in layout.items():
        size, x, y = geometry.split("+")
        mode = adapter_mode if output == adapter else size
        args += ["--output", output, "--mode", mode, "--pos", f"{x}x{y}"]
        if output == primary:
            args.append("--primary")
    return xrandr(*args)


class MonitorRestorer:
    def __init__(self):
        self.locked = False
        self.check_positions_until = 0
        self.failed_fixes = 0
        self.untried_modes = list(ADAPTER_MODELINES)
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

    def connected_monitors(self):
        """Return the (output, serial) pairs of the connected monitors."""
        state = self.session_bus.call_sync(
            "org.gnome.Mutter.DisplayConfig",
            "/org/gnome/Mutter/DisplayConfig",
            "org.gnome.Mutter.DisplayConfig",
            "GetCurrentState",
            None,
            None,
            Gio.DBusCallFlags.NONE,
            -1,
            None,
        )
        monitors = set()
        for (output, _vendor, _product, serial), _modes, _properties in state.unpack()[1]:
            monitors.add((output, serial))
        return monitors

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
        self.schedule_check(SETTLE_MS)

    def choose_adapter_mode(self, offered_modes):
        # The driver offers the standard 1080p mode again once the link recovers.
        if ADAPTER_SIZE in offered_modes:
            self.untried_modes = list(ADAPTER_MODELINES)
        if self.untried_modes:
            return self.untried_modes[0]
        return offered_modes[0]

    def needs_fix(self, layout, primary, saved, adapter, adapter_size):
        # Later than this, a moved monitor is the user rearranging them in Settings.
        if time.monotonic() < self.check_positions_until:
            return (layout, primary) != saved
        return not adapter_has_size(layout, adapter, adapter_size)

    def check(self):
        # HDMI-1 keeps reconnecting while the monitors sleep. Fixing the layout each time
        # weakens the adapter's link, so wait for the unlock.
        if self.locked or self.failed_fixes >= MAX_FAILED_FIXES:
            return
        # A modeset would switch sleeping monitors back on.
        if not monitors_awake():
            self.schedule_check(WAKE_POLL_MS)
            return
        xrandr_output = xrandr("--verbose").stdout
        layout, primary = current_layout(xrandr_output)
        adapter = find_adapter(layout)
        if adapter is None or len(layout) != MONITOR_COUNT:
            return
        link_good, offered_modes = adapter_status(xrandr_output, adapter)
        adapter_mode = self.choose_adapter_mode(offered_modes)
        adapter_size = ADAPTER_SIZE if adapter_mode in ADAPTER_MODELINES else adapter_mode
        monitors = self.connected_monitors()
        saved = saved_layout(monitors, adapter, adapter_size)
        if saved is None:
            log(f"no layout for {sorted(monitors)} in {MONITORS_XML}")
            return
        if link_good and not self.needs_fix(layout, primary, saved, adapter, adapter_size):
            return

        started = time.monotonic()
        add_adapter_modes(xrandr_output, adapter)
        if not link_good or not adapter_has_size(layout, adapter, adapter_size):
            # Right after GNOME changes the mode, another change can leave the adapter
            # without a picture while its link still looks good. A pause in between avoids it.
            xrandr("--output", adapter, "--off")
            time.sleep(ADAPTER_OFF_SECONDS)
        applied = apply_layout(*saved, adapter, adapter_mode)
        time.sleep(LINK_CHECK_SECONDS)
        xrandr_output = xrandr("--verbose").stdout
        link_good, _ = adapter_status(xrandr_output, adapter)
        if link_good and current_layout(xrandr_output) == saved:
            self.failed_fixes = 0
            seconds = time.monotonic() - started
            log(f"layout restored with {adapter_mode} in {seconds:.1f}s, was {layout}")
            return

        self.failed_fixes += 1
        if not link_good:
            reason = "bad link"
        elif applied.returncode != 0:
            reason = applied.stderr.strip()
        else:
            reason = "GNOME changed the layout meanwhile"
        log(f"{adapter_mode} failed ({self.failed_fixes}/{MAX_FAILED_FIXES}): {reason}")
        # Every modeset the link can't carry weakens it further, so never repeat this one.
        link_too_weak = not link_good or applied.returncode != 0
        if link_too_weak and adapter_mode in self.untried_modes:
            self.untried_modes.remove(adapter_mode)
        # Without --current, xrandr refreshes the modes the driver offers.
        subprocess.run(["xrandr"], capture_output=True, timeout=15)
        self.schedule_check(SETTLE_MS)


def main():
    # GNOME can restore the saved layout by itself only while the 60 Hz mode exists.
    xrandr_output = xrandr().stdout
    layout, _ = current_layout(xrandr_output)
    adapter = find_adapter(layout)
    if adapter is not None:
        add_adapter_modes(xrandr_output, adapter)
    restorer = MonitorRestorer()
    restorer.check_with_positions()
    log("watching monitors")
    GLib.MainLoop().run()


if __name__ == "__main__":
    main()
