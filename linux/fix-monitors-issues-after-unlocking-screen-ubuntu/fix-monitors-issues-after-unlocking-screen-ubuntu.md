# Multi-Monitor Fix for Ubuntu 22.04+ 

## Quick Setup (Automated)

This repository contains scripts to automatically fix multi-monitor detection issues that occur after screen lock/unlock cycles on Ubuntu systems with NVIDIA graphics. For example after lock/unlock screen these issues can happen:
- Can not detect monitor
- Monitor's layout is changed automatically
- Monitor Shows "No Signal" After Unlock (BadMatch Error)

### 🚀 One-Line Installation

```bash
# Download and run the setup script
wget https://raw.githubusercontent.com/your-repo/monitor-fix/main/setup-monitor-fix.sh && chmod +x setup-monitor-fix.sh && ./setup-monitor-fix.sh
```

Or if you have the files locally:

```bash
# Make executable and run
chmod +x setup-monitor-fix.sh && ./setup-monitor-fix.sh
```

### 📋 What the Script Does

1. **System Check**: Verifies NVIDIA GPU, driver status, and session type
2. **Monitor Detection**: Automatically detects your current monitor configuration
3. **Script Generation**: Creates a custom monitor fix script for your specific setup
4. **Service Installation**: Sets up a systemd user service to run automatically
5. **monitors.xml Cleanup**: Removes stale monitor configurations that confuse Mutter
6. **Configuration Sync**: Synchronizes monitor settings between user and GDM3
7. **Testing Tools**: Creates test scripts for troubleshooting

### 🎯 Features

- ✅ **Automatic Detection**: Analyzes your current monitor setup
- ✅ **Zero Configuration**: No manual editing of monitor positions required
- ✅ **Polling Detection**: Polls layout for 5 seconds after unlock to catch delayed Mutter resets (prevents race conditions)
- ✅ **Fast Path Fix**: Tries direct xrandr positioning first (~3s), falls back to `--auto` CRTC initialization only if needed
- ✅ **monitors.xml Cleanup**: Removes stale configurations with old connector names that confuse Mutter
- ✅ **USB-C Hub Signal Fix**: Cycles NVIDIA MetaMode to force DP-to-HDMI signal re-negotiation on USB-C hubs (fixes "HDMI no signal" after DPMS wake)
- ✅ **DPMS Wake**: Forces monitors to wake from power-saving before configuration
- ✅ **Retry Logic**: Up to 5 attempts with progressive backoff for reliable recovery
- ✅ **Layout Verification**: Confirms the fix was actually applied correctly
- ✅ **Cooldown Protection**: Prevents double-triggering from rapid D-Bus signals (30s cooldown)
- ✅ **Service Management**: Full systemd integration with auto-restart
- ✅ **Logging**: Comprehensive logging for troubleshooting
- ✅ **Testing Tools**: Built-in test scripts and diagnostics
- ✅ **Safety Checks**: Validates system requirements before installation

### 🖥️ System Requirements

- Ubuntu 22.04+ (or similar Linux distribution)
- NVIDIA Graphics Card with proprietary drivers
- X11 session (recommended over Wayland)
- Multi-monitor setup

### 📁 Files Created

After running the setup script, the following files will be created:

```
~/.local/bin/fix-monitors-auto.sh           # Main monitor fix script (auto, triggered by screen unlock)
/usr/local/bin/fix-monitors-manual          # Manual fix command (install separately from fix-monitors-manual.sh)
~/.config/systemd/user/monitor-fix.service  # Systemd service
~/.local/bin/test-monitor-fix.sh       # Test and diagnostic script
~/monitor-fix-setup.log                # Installation log
~/.local/share/monitor-fix.log         # Runtime logs
```

### 🔧 Manual Installation Steps

If you prefer to understand what's happening or need to customize:

1. **Download the setup script**:
   ```bash
   wget setup-monitor-fix.sh
   chmod +x setup-monitor-fix.sh
   ```

2. **Run the setup**:
   ```bash
   ./setup-monitor-fix.sh
   ```

3. **Follow the prompts** and review the detected configuration

4. **Test the setup**:
   ```bash
   ~/.local/bin/test-monitor-fix.sh
   ```

### 🧪 Testing the Fix

1. **Lock your screen**: `Super+L` or via the system menu
2. **Unlock your screen** and verify all monitors are detected
3. **Check the logs**:
   ```bash
   # View recent monitor fix activity
   tail -f ~/.local/share/monitor-fix.log
   
   # Check service status
   systemctl --user status monitor-fix.service
   
   # View service logs
   journalctl --user -u monitor-fix.service -f
   ```

### 🛠️ Troubleshooting

#### Service Not Running
```bash
# Check service status
systemctl --user status monitor-fix.service

# Restart the service
systemctl --user restart monitor-fix.service

# Check for errors
journalctl --user -u monitor-fix.service --since "10 minutes ago"
```

#### Monitors Not Restoring
```bash
# Test the xrandr command manually
~/.local/bin/test-monitor-fix.sh

# Check if X11 session is active
echo $XDG_SESSION_TYPE

# Verify monitor names haven't changed
xrandr --query | grep connected
```

#### After System Updates
```bash
# Re-run the setup script to update configuration
./setup-monitor-fix.sh
```

#### Monitor Layout Changes
If you've rearranged your physical monitors or changed display settings:

**🚀 Option 1: Automatic (Recommended)**
```bash
# Re-run the setup script to auto-detect and update configuration
./setup-monitor-fix.sh
```

**🔧 Option 2: Manual Update**
```bash
# Check current monitor configuration
xrandr --query | grep connected

# Manually edit the fix script
nano ~/.local/bin/fix-monitors-auto.sh

# Update the xrandr command, then restart service
systemctl --user restart monitor-fix.service
```

**🧪 Option 3: Test First**
```bash
# Test current xrandr command to see if it still works
~/.local/bin/test-monitor-fix.sh
```

**🔧 Option 4: Manual Fix**
```bash
# Run the manual fix script
fix-monitors-manual
```

#### Overlapping Monitor Coordinates
If monitors have conflicting positions (common after layout changes):
```bash
# Check for overlapping coordinates
xrandr --query | grep -E "connected.*[0-9]+x[0-9]+\+[0-9]+\+[0-9]+"

# Fix by re-running setup or manually editing the script
vim ~/.local/bin/fix-monitors-auto.sh
systemctl --user restart monitor-fix.service
```

### 🔄 Service Management

```bash
# Start service
systemctl --user start monitor-fix.service

# Stop service
systemctl --user stop monitor-fix.service

# Restart service
systemctl --user restart monitor-fix.service

# Enable service (auto-start)
systemctl --user enable monitor-fix.service

# Disable service
systemctl --user disable monitor-fix.service

# View logs
journalctl --user -u monitor-fix.service -f
```

### 📊 Monitoring and Logs

The system creates several log files for monitoring:

- **Setup Log**: `~/monitor-fix-setup.log` - Installation and configuration details
- **Runtime Log**: `~/.local/share/monitor-fix.log` - Monitor fix events and errors
- **Service Log**: Via `journalctl --user -u monitor-fix.service` - Systemd service logs

### 🔍 Advanced Configuration

#### Diagnosing Monitor Configuration Issues
```bash
# Check current monitor layout for conflicts
xrandr --query | grep -E "(Screen 0|connected)"

# Verify monitor fix script configuration
cat ~/.local/bin/fix-monitors-auto.sh | grep -A5 -B5 xrandr

# Compare with actual current layout
echo "=== Current Layout ===" && xrandr --query | grep connected
echo "=== Script Configuration ===" && grep -A3 "Execute the xrandr command" ~/.local/bin/fix-monitors-auto.sh
```

#### Custom Monitor Layout
If you need to modify the monitor layout after installation:

1. Edit the script: `vim ~/.local/bin/fix-monitors-auto.sh`
2. Update the xrandr command in the script
3. Restart the service: `systemctl --user restart monitor-fix.service`

#### Different Display Arrangement
To change your display arrangement:

1. Configure displays in Settings → Displays
2. Re-run the setup script: `./setup-monitor-fix.sh`
3. Choose to update the existing configuration

### 🆘 Common Issues

**Issue**: Script doesn't detect monitors correctly
**Solution**: Ensure you're in an X11 session and monitors are properly connected

**Issue**: Service fails to start
**Solution**: Check that dbus-monitor is available and X11 session is active

**Issue**: Monitors restore but in wrong positions
**Solution**: Re-run setup script after configuring displays in System Settings

**Issue**: Script works manually but not automatically
**Solution**: Check service logs for D-Bus permission issues

**Issue**: Monitor fix service running but monitors still not restoring correctly
**Solution**: Check if monitor layout has changed since initial setup. Monitor positions may have shifted causing overlapping coordinates. Use `xrandr --query | grep connected` to verify current layout matches the script configuration.

**Issue**: Service running but no log entries or activity detected
**Solution**: The monitor fix script may have syntax errors. Common issues:
- Missing `done` statement in while loop
- Incorrect D-Bus parsing (looking for multi-line output on single line)
Check script syntax: `bash -n ~/.local/bin/fix-monitors-auto.sh`

**Issue**: D-Bus events not being detected by the service
**Solution**: The script may be using incorrect pattern matching for D-Bus output. D-Bus signals put `member=ActiveChanged` and `boolean false` on separate lines. The script needs to use state-based parsing, not single-line pattern matching.

**Issue**: Overlapping monitor coordinates (e.g., multiple monitors at position 0,0)
**Solution**: This is a common cause of display conflicts. Re-run the setup script or manually edit `~/.local/bin/fix-monitors-auto.sh` to fix monitor positioning. Ensure each monitor has unique, non-overlapping coordinates.

**Issue**: `BadMatch (invalid parameter attributes)` error on `RRSetCrtcConfig` after unlock
**Solution**: This occurs when NVIDIA CRTCs aren't properly re-initialized after DPMS wake. The updated fix script handles this by running `xrandr --auto` for each output before applying specific positions. Re-run `./setup-monitor-fix.sh` to get the updated script.

**Issue**: Monitor shows "No Signal" after unlock but is detected in Display Settings  
**Solution**: The GPU knows the monitor is connected (via EDID) but isn't sending video signal because the CRTC wasn't initialized. The fix script's `xrandr --auto` step forces CRTC initialization. If using an older version of the fix script, re-run `./setup-monitor-fix.sh`.

**Issue**: Monitor connected via USB-C hub shows "HDMI no signal" after unlock, but is detected in Display Settings  
**Solution**: The USB-C hub's internal DP-to-HDMI converter chip fails to re-initialize after DPMS wake. The fix script cycles the NVIDIA MetaMode (removes the display, waits 15 seconds for the hub to fully reset, then re-adds it). This forces full DP link re-training. If using an older version, re-run `./setup-monitor-fix.sh`. For manual recovery, run `fix-monitors-manual`.

**Issue**: Fix script logs "Layout is already correct, no fix needed" but monitors are wrong  
**Solution**: This is a race condition — the script checked too early (before Mutter reset the layout). The updated script uses polling (checks every 1s for 5s) instead of a single check. Re-run `./setup-monitor-fix.sh` to get the updated script.

**Issue**: Stale `monitors.xml` with old connector names causing recurring layout resets  
**Solution**: `~/.config/monitors.xml` accumulates old configurations. Check for stale connectors: `grep '<connector>' ~/.config/monitors.xml` and compare with `xrandr --query | grep connected`. Re-run `./setup-monitor-fix.sh` — it now automatically cleans stale configs.

### 📚 Understanding the Solution

This fix addresses a common issue where NVIDIA drivers fail to properly restore multi-monitor configurations after screen lock/unlock cycles. The solution:

1. **Monitors D-Bus Events**: Listens for screen unlock signals via `org.gnome.ScreenSaver` `ActiveChanged` signals
2. **DPMS Wake**: Forces DPMS on (`xset dpms force on`) to wake monitors from power-saving state
3. **USB-C Hub Signal Fix**: Cycles NVIDIA MetaMode — removes DP monitors from the active configuration, turns them off via xrandr, waits 15 seconds for the USB-C hub's DP-to-HDMI converter to fully reset, then re-adds them. This forces the NVIDIA driver to do full DP link training, which re-establishes the signal through the hub.
4. **Polls for Issues**: After the MetaMode cycle, polls the layout every 1 second for 5 seconds to catch delayed resets from Mutter
5. **Fast Path Fix**: Tries applying the exact xrandr positioning command directly first (~3s), without the slower `--auto` CRTC initialization
6. **Fallback CRTC Initialization**: If the fast path fails (BadMatch error), initializes CRTCs with `xrandr --auto` and retries
7. **Verification**: Confirms the layout was actually applied correctly by checking xrandr output
8. **Cooldown**: Uses timestamp-based cooldown (30s) to prevent double-triggering from rapid D-Bus signals
9. **monitors.xml Cleanup**: The setup script removes stale configurations from `~/.config/monitors.xml` that use old connector names
10. **Provides Logging**: Tracks all events for troubleshooting

#### What is Mutter?

**Mutter** is GNOME's window manager and compositor. It handles window placement, desktop effects, and **monitor configuration**. When you lock/unlock your screen, Mutter re-reads `~/.config/monitors.xml` to determine where to place each monitor. If `monitors.xml` contains stale configurations with old connector names (e.g., `eDP-1` instead of `DP-4`), Mutter picks the wrong configuration and falls back to default positioning (all monitors at 0,0), causing "No Signal" on displaced monitors.

#### USB-C Hub Signal Drop — Root Cause and Fix Investigation

**Problem**: A monitor connected via **HDMI → USB-C hub → USB-C port on laptop** shows "HDMI no signal" after screen unlock, even though `xrandr` reports it as connected with the correct resolution. The monitor appears active in Display Settings and NVIDIA thinks it's outputting signal, but the physical screen is black.

**Root Cause**: The USB-C hub contains an internal DP-to-HDMI converter chip. When DPMS puts the display to sleep, the NVIDIA GPU stops sending DisplayPort signal over USB-C Alt Mode. The hub's converter chip detects no signal and enters standby. When DPMS wakes up and the GPU resumes sending DP signal, the converter chip sometimes fails to re-initialize. The GPU successfully does link training and believes it's outputting frames, but the hub's converter isn't forwarding them to the HDMI output.

**Why `xrandr` shows everything "ok"**: `xrandr` queries the GPU's state, not the hub's state. Since the GPU successfully completed DP link training and has EDID data from the monitor (obtained before the hub went to sleep), xrandr reports the monitor as connected and active. The signal break is between the hub's DP input and its HDMI output — invisible to the GPU.

**Approaches tried and results**:

| Approach | Delay | Result |
|----------|-------|--------|
| `xrandr --output DP-1 --off` then `--mode 1920x1080` | N/A | ❌ Did not work — xrandr on/off doesn't force NVIDIA to tear down/recreate the full DP pipeline |
| DPMS force off/on + `xrandr --auto` | N/A | ❌ Did not work — DPMS toggle alone doesn't reset the hub |
| `nvidia-settings` MetaMode remove/add (3s delay) | 3s | ⚠️ Worked once manually on an already-stuck display, but failed after real lock/unlock |
| `nvidia-settings` MetaMode remove/add (5s delay) | 5s | ⚠️ Intermittent — worked several lock/unlock cycles, then failed |
| MetaMode remove + `xrandr --off` + MetaMode add (8s) | 8s | ⚠️ Worked manually in stuck state, but failed in auto-fix right after unlock |
| MetaMode remove + `xrandr --off` + MetaMode add (15s) | 15s | ✅ **Reliable** — works consistently across multiple lock/unlock cycles |

**Key findings**:
- `xrandr` off/on alone is insufficient — it tells X11 about the display but doesn't force NVIDIA to fully tear down the DP pipeline
- `nvidia-settings` MetaMode cycling forces NVIDIA to completely remove/recreate the display pipeline, including full DP link training
- The USB-C hub's converter chip needs **at least 15 seconds** after signal teardown to fully power down and reset
- Adding `xrandr --output DP-1 --off` alongside MetaMode removal provides a more thorough teardown (GPU-level + X11-level)
- The hub's behavior is probabilistic with shorter delays — sometimes it resets in 5s, sometimes it needs 15s

**Final working fix sequence**:
1. Remove DP monitor from NVIDIA MetaMode (GPU stops DP signal)
2. Turn off DP output via xrandr (X11 deactivates output)
3. Wait 15 seconds (hub's converter chip fully resets)
4. Re-add DP monitor to NVIDIA MetaMode (GPU does full DP link training, hub detects signal and starts converting)
5. Wait 2 seconds (link stabilization)
6. Apply xrandr layout (fix any position changes caused by MetaMode cycling)

#### Understanding monitors.xml

`~/.config/monitors.xml` is where GNOME stores your monitor layout configurations. **Important behavior**: GNOME **appends** a new configuration block every time you change display settings, but **never removes old ones**. Over time, stale configs accumulate with outdated connector names (e.g., from before switching to NVIDIA drivers, or from previous monitor arrangements). Since Mutter uses the **first matching** configuration, stale entries at the top can override the correct layout.

**To avoid stale configs**: Always run `./setup-monitor-fix.sh` after changing your monitor setup. The setup script now includes automatic monitors.xml cleanup that:
1. Detects current connected monitors and their connector names
2. Removes all configuration blocks that reference non-existent connectors
3. Keeps only the most recent valid configuration
4. Syncs the cleaned config to GDM3

You can also manually clean monitors.xml:
```bash
# View current configs  
grep '<connector>' ~/.config/monitors.xml

# Check current connectors
xrandr --query | grep " connected "

# If they don't match, re-run setup
./setup-monitor-fix.sh
```

### 🤝 Contributing

If you encounter issues or have improvements:

1. Check existing logs and test scripts
2. Run the diagnostic tools provided
3. Submit issues with log files and system information

### 📄 License

This script is provided as-is for solving multi-monitor issues on Ubuntu systems. Use at your own discretion.

---

**Quick Commands Reference:**
```bash
# Install
./setup-monitor-fix.sh

# Test
~/.local/bin/test-monitor-fix.sh

# Check status
systemctl --user status monitor-fix.service

# View logs
tail -f ~/.local/share/monitor-fix.log
```

# Tested laptops

- Lenovo Legion 5 (RTX 4070 Laptop GPU)

## Real-World Issue Resolution

### Case Study: Service Running But Not Working
**Detected Issue**: Monitor fix service was running but monitors weren't restoring correctly after unlock, with overlapping coordinates persisting.

**Root Cause**: Two critical script errors were preventing automatic functionality:
1. **Missing `done` statement**: The monitor fix script was missing the closing `done` for the while loop, causing script malfunction
2. **Incorrect D-Bus parsing**: Script was looking for both `member=ActiveChanged` and `boolean false` on the same line, but D-Bus output puts them on separate lines

**Resolution Steps**:
1. Identified overlapping monitors using `xrandr --query | grep connected`
2. Discovered script syntax error - missing `done` statement in while loop
3. Found D-Bus parsing issue - single-line pattern matching failed for multi-line D-Bus output
4. Fixed script with proper while loop closure and state machine for D-Bus parsing
5. Updated monitor fix script with correct xrandr command
6. Restarted service to apply changes

**Technical Details**:
- **Before**: `dbus-monitor | while read line; do ... fi` (missing `done`)
- **After**: Added proper `done` statement and improved D-Bus parsing with state tracking
- **D-Bus Fix**: Used flag-based approach to handle `ActiveChanged` and `boolean false` on separate lines

**Key Lesson**: The service may appear to be running correctly but fail silently due to script syntax errors or incorrect D-Bus event parsing. Always verify the actual script logic, not just service status.

---

## Available Scripts Summary

### 📦 `setup-monitor-fix.sh`
**Main installation and update script**
- Detects current monitor layout automatically  
- Generates optimized xrandr commands
- Creates and configures systemd service
- Updates existing installations intelligently
- **Use for**: Fresh installs, major layout changes, reliable updates

### ⚡ `fix-monitors-manual`
**Manual fix tool** (created by setup or install separately)
- Forces DPMS on and applies the correct xrandr layout
- Run when the auto service didn't catch the issue
- Safe to run multiple times
- **Use for**: Quick manual recovery when monitors are wrong

### 🧪 `test-monitor-fix.sh`
**Diagnostic and testing tool** (created automatically)
- Shows current service status
- Displays recent logs  
- Tests monitor configuration
- **Use for**: Troubleshooting, verifying setup

### 🔧 Manual Files
- `~/.local/bin/fix-monitors-auto.sh` - Main monitor restoration script
- `~/.config/systemd/user/monitor-fix.service` - Service configuration  
- `~/.local/share/monitor-fix.log` - Activity logs

---

### Case Study: User Rearranged Physical Monitors
**Situation**: User physically rearranged monitors and asked what to do next.

**Previous Layout**:
- DP-1: 1920×1080 at (0,0) - Left monitor
- HDMI-0: 1920×1080 at (1920,0) - Right monitor  
- DP-4: 2560×1600 at (605,1080) - Primary (bottom center)

**Current Layout After Rearrangement (October 20, 2025)**:
- HDMI-0: 1920×1080 at (0,0) - Left monitor (swapped with DP-1)
- DP-1: 1920×1080 at (1920,0) - Right monitor (swapped with HDMI-0)
- DP-4: 2560×1600 at (746,1080) - Primary (bottom center, repositioned)

**Resolution**: Updated the fix script configuration to match new layout and restarted service.

**Recommendation**: When rearranging monitors, always run `./setup-monitor-fix.sh` to automatically detect and update the configuration.

---

### Case Study: Monitor Shows "No Signal" After Unlock (BadMatch Error)
**Situation**: After lock/unlock, one external monitor shows "No Signal" despite being detected in Display Settings. The fix service was running but the xrandr command was failing.

**Date**: March 13, 2026

**System**: Lenovo Legion 5 (RTX 4070 Laptop GPU), NVIDIA driver 590.48.01

**Layout**:
- HDMI-0: 1920×1080 at (0,0) - Left monitor
- DP-1: 1920×1080 at (1920,0) - Right monitor
- DP-4: 2560×1600 at (741,1080) - Primary (laptop screen, centered below)

**Symptoms**:
1. After lock/unlock, one monitor shows "No Signal" (no video output)
2. Display Settings still detects all monitors as connected
3. Service logs show `BadMatch (invalid parameter attributes)` error on `RRSetCrtcConfig`
4. Even when xrandr succeeds on retry, double-triggering corrupts the layout (DP-4 ends up at 0+0, overlapping other monitors)

**Root Cause**: After screen lock, NVIDIA DPMS (Display Power Management Signaling) powers down all monitor outputs. When unlocking:
1. **CRTC not re-initialized**: The NVIDIA driver doesn't fully re-initialize the CRTC (display controller) for all outputs when waking from DPMS. This causes `BadMatch` when xrandr tries to configure a CRTC that isn't ready.
2. **Position reset**: NVIDIA/Mutter resets DP-4's position to 0+0 instead of the configured 741+1080, causing overlapping monitors.
3. **Double D-Bus signals**: The `ActiveChanged` signal fires twice during unlock, causing the fix to run twice — the second run can corrupt the layout that the first run fixed.

**Resolution**:
The fix script was completely rewritten with four key improvements:

1. **Layout-aware fixing**: Instead of blindly applying xrandr on every unlock, the script first checks if the current layout matches the expected configuration. If the layout is already correct (no issue detected), it skips the fix entirely — making unlock instant when there's no problem.

2. **CRTC pre-initialization**: Before applying specific positioning, the script runs `xrandr --output <name> --auto` for each monitor. This forces the NVIDIA driver to auto-detect and initialize all CRTCs, ensuring they're ready for configuration.

3. **DPMS force wake**: Runs `xset dpms force on` to explicitly wake all monitors from power-saving before any xrandr operations.

4. **Timestamp-based cooldown**: Uses a timestamp file (`/tmp/monitor-fix-last-<uid>`) with a 30-second cooldown window. When the second D-Bus signal fires, the cooldown check prevents the second fix from running, avoiding layout corruption.

**Before (broken flow)**:
```
unlock → sleep 2 → xrandr (BadMatch!) → retry → xrandr OK → 
second trigger → xrandr (cannot find mode!) → retry → xrandr (wrong positions) → CORRUPT
```

**After (fixed flow)**:
```
unlock → sleep 2 → check layout → issue detected → DPMS on → xrandr --auto → 
xrandr positions → verify OK → DONE
second trigger → cooldown check → SKIP
```

**Key Lesson**: The `BadMatch` error on `RRSetCrtcConfig` with NVIDIA drivers after DPMS is caused by uninitialized CRTCs. Running `xrandr --auto` before applying specific positions forces CRTC initialization and resolves the issue. Always use a cooldown mechanism to prevent double-triggering from rapid D-Bus signals.

---

### Case Study: Stale monitors.xml Causing Recurring Layout Resets (Race Condition)
**Situation**: Despite the fix service running and logging successful restores, the monitor "No Signal" issue kept recurring on every lock/unlock cycle. The fix script sometimes reported "Layout is already correct, no fix needed" — but then the layout would reset seconds later.

**Date**: March 16, 2026

**System**: Lenovo Legion 5 (RTX 4070 Laptop GPU), NVIDIA driver 590.48.01

**Root Causes**: Two combined issues:

**1. Stale `~/.config/monitors.xml`** (primary cause):
The file had 5 configuration blocks accumulated over time from different setups. The first-matched configuration used old connector names (`eDP-1`, `HDMI-1-0`, `DP-1-1`) from before switching to NVIDIA drivers. The current NVIDIA connector names are (`DP-4`, `HDMI-0`, `DP-1`). When Mutter (GNOME's window manager) tried to apply the old config after unlock, it couldn't match connectors and fell back to default positioning — putting DP-4 at position 0+0, overlapping with HDMI-0, causing "No Signal" on displaced monitors.

**2. Race condition in layout check** (secondary cause):
The fix script checked the layout only once, 1-2 seconds after unlock. At that point, the layout was still momentarily correct (Mutter hadn't reset it yet). The script declared "no fix needed" and exited. Mutter then applied the stale config, resetting the layout — but the fix script had already finished.

**Resolution**:

1. **Cleaned `monitors.xml`**: Removed all 4 stale configuration blocks, keeping only the one with correct NVIDIA connector names. Reduced from 287 lines (5 configs) to 59 lines (1 config).

2. **Synced to GDM3**: Copied cleaned config to `/var/lib/gdm3/.config/monitors.xml` (GDM3 had a different x-position: 605 vs correct 741).

3. **Added polling detection**: Instead of a single layout check, the script now polls every 1 second for up to 5 seconds. If any poll detects an issue, it starts the fix. This catches delayed Mutter resets.

4. **Added fast path**: The fix tries applying the xrandr position command directly first (0.5s) without the slower `--auto` CRTC initialization (which takes 3-5s). Falls back to `--auto` only if the direct command fails.

5. **Added `clean_monitors_xml()` to setup script**: Automatically removes stale config blocks when running `./setup-monitor-fix.sh`.

**Before (broken flow)**:
```
unlock → sleep 1 → check layout → "OK" (false positive) → DONE
              ... 3 seconds later → Mutter resets DP-4 to 0+0 → No Signal!
```

**After (fixed flow)**:
```
unlock → poll 1s → poll 2s → poll detects DP-4 at 0+0 → DPMS on →
direct xrandr 0.5s → layout OK → verified → DONE (total ~3-6s)
```

**Key Lesson**: GNOME's `monitors.xml` accumulates stale configurations over time. When connector names change (e.g., switching graphics drivers, rearranging cables), old configs with wrong connector names cause Mutter to fail and fall back to default positioning. Always run `./setup-monitor-fix.sh` after system changes — it now includes automatic monitors.xml cleanup. For the fix script, a single layout check after unlock is insufficient due to timing; polling is required to catch delayed resets.

---

## Cập nhật 2026-09-10: giữ refresh rate

### Vấn đề

Bộ script này sinh ra để khôi phục **vị trí** và **độ phân giải** sau khi mở khoá màn hình. Refresh rate chưa bao giờ nằm trong phạm vi — không có trong `layout.env`, không có trong code, không có trong tài liệu.

Hệ quả: hàm `apply_exact_layout()` gọi `xrandr --output DP-4 --mode 2560x1600` **không kèm `--rate`**, mà xrandr khi đó chọn rate ưu tiên theo EDID. Với panel BOE NE160QDM-NZB, preferred là 60Hz (240Hz nằm trong DisplayID extension). Kết quả là **màn 240Hz bị âm thầm kéo về 60Hz sau mỗi lần mở khoá**.

Đường thứ hai cũng dính: bước cycle MetaMode dùng `nvidia-auto-select`, cũng chọn preferred. Và `check_layout()` chỉ so `WxH+X+Y` nên không phát hiện được sai lệch này.

Đây là loại lỗi khó thấy: script chạy đúng những gì nó được viết ra để làm, chỉ là nó âm thầm vứt đi một thuộc tính mà nó không biết là mình cần giữ.

### Đã sửa

**`monitor-fix-resync.sh`** — thêm hàm `current_rate()` đọc rate đang chạy từ `xrandr --query` (token có dấu `*`), rồi ghi thêm dòng `RATE=<output> <rate>` vào `layout.env`:

```
LAYOUT=DP-4 2560x1600+651+1080
RATE=DP-4 240.00               ← mới
```

Lưu ý ca khó: với `2560x1600  60.00 + 240.00*` thì `60.00` mang dấu `+` (preferred) còn `240.00` mang dấu `*` (đang dùng). Phải bắt theo `*`, không phải `+`.

**`fix-monitors-auto.sh`** — ba chỗ:

1. `load_layout_config()` đọc `RATE=` vào mảng `EXPECTED_RATE`
2. `check_layout()` so cả rate, trả về `wrong_rate:<output>:current=X:expected=Y`
3. `apply_exact_layout()` truyền `--rate` khi có

Nhờ (2), sai lệch rate sau bước MetaMode được luồng sửa lỗi sẵn có phát hiện và khắc phục — không phải thêm code path mới.

**Tương thích ngược:** `layout.env` cũ không có dòng `RATE=` thì không ép rate, hành vi y như trước.

**Lợi ích ngoài dự kiến:** sau khi panel được đặt rate tường minh, `nvidia-settings -q CurrentMetaMode` trả về `DPY-5: 2560x1600_240` thay vì `nvidia-auto-select`, nên `METAMODE_FULL`/`METAMODE_REDUCED` trong `layout.env` cũng tự khoá đúng 240Hz.

### Kiểm thử

```
check_layout       -> wrong_rate:DP-4:current=60.00:expected=240.00
apply_exact_layout -> rc=0, không lỗi
check_layout       -> ok
xrandr             -> 2560x1600  60.00 +  240.00*
```

### Liên quan

Xem `linux/fix-edp-edid-flicker/` — lỗi đọc EDID panel lúc boot. Khác gốc rễ nhưng cùng triệu chứng bề mặt (mất layout), vì mutter khớp cấu hình bằng danh tính `vendor + product + serial`.

## Cập nhật 2026-10-26: bỏ bước reset hub USB-C tự động khi mở khoá

### Triệu chứng

Mỗi lần mở khoá: màn laptop sáng, rồi màn HDMI-0, màn DP-1 (qua hub USB-C) vẫn đen; sau đó cả 3 màn đen; chờ thêm một lúc cả 3 mới sáng lại. Tổng cộng 1–2 phút.

### Nguyên nhân: chính bước "USB-C Hub Signal Fix" của script

`fix-monitors-auto.sh` chạy bước cycle MetaMode **vô điều kiện** sau mỗi lần mở khoá: gỡ DP-1 khỏi MetaMode, chờ 15s, gắn lại. Timeline journal lần mở khoá lúc 09:18 (lọc `DFP-1: disconnected`, `Setting mode`, `gkr-pam`):

```
09:17:34  đánh thức màn hình  -> hub TỰ ngắt DP-1 (HPD drop), 3s sau cắm lại, Mutter modeset x6
09:18:07  nhập mật khẩu xong
09:18:09  script gỡ DP-1 khỏi MetaMode               -> màn 3 đen
09:18:19  hub hết tín hiệu 10s, ngắt DP-1 (HPD drop)
09:18:20  Mutter thấy mất màn, cấu hình lại (DP-4 về +0+0)  -> cả 3 màn mất đồng bộ
09:18:23  DP-1 quay lại, Mutter modeset tiếp
09:18:26  Mutter khôi phục layout +651+1080
09:18:28  script gắn lại MetaMode FULL -> modeset nữa
09:18:34  ổn định
```

Tức là ~25s sau khi nhập mật khẩu có **8 lần modeset**; mỗi lần màn ASUS VY249 phải đồng bộ lại tín hiệu vài giây, nên người dùng thấy đen nhiều lần và lâu hơn nhiều so với log.

Log 3 ngày (23–26/10) cho thấy cùng một mẫu: hub **tự** reset DP-1 (ngắt rồi cắm lại) ngay khi màn hình thức dậy từ DPMS, trước cả khi nhập mật khẩu. Lần reset thứ hai do script ép là thừa.

Không phát hiện được trạng thái "hub kẹt" một cách tự động: DP-1 không trả lời DDC/CI qua hub (`ddcutil getvcp d6` báo `DDC communication failed`), và phía GPU vẫn thấy link DP bình thường.

### Đã sửa

- **`fix-monitors-auto.sh`**: bỏ bước cycle MetaMode. Sau khi mở khoá chỉ kiểm tra layout (poll 5s, vì Mutter có thể reset trễ) và chỉ chạy `xrandr` khi layout sai. Layout đúng thì không có modeset nào.
- **`fix-monitors-manual.sh`**: vẫn giữ bước reset hub, giờ là đường dự phòng khi DP-1 thật sự kẹt "no signal". Thêm đọc `RATE=` từ `layout.env` và truyền `--rate`, nếu không lệnh này sẽ kéo màn 240Hz về 60Hz (cùng lỗi đã sửa cho script auto ngày 2026-09-10).
- **Phím tắt `Ctrl+Super+M`** chạy `/usr/local/bin/fix-monitors-manual` (GNOME custom keybinding `custom5`).
- `~/.local/bin/fix-monitors-auto.sh` đổi lại thành symlink về repo, đúng như `setup-monitor-fix.sh` cài; trước đó nó là bản copy nên sửa repo không có tác dụng.

### Nếu DP-1 vẫn đen sau khi mở khoá

Nhấn `Ctrl+Super+M`, chờ ~20s. Nếu chuyện này xảy ra thường xuyên thì cần tìm cách phát hiện tự động thay vì quay lại cycle vô điều kiện.

### Bổ sung: `monitors.xml` lưu màn laptop ở 60Hz

Lần mở khoá đầu tiên sau khi sửa (09:41) chỉ mất ~7s, nhưng script vẫn phải sửa `wrong_rate:DP-4:current=60.00:expected=240.00` (3 modeset, màn 1 và 3 đen ~4s). Nguyên nhân: trong `~/.config/monitors.xml`, cấu hình 3 màn lưu DP-4 `<rate>60</rate>`, nên mỗi lần Mutter áp lại cấu hình đã lưu thì màn laptop về 60Hz.

Settings → Displays **không** cho thấy lỗi này: nó hiện trạng thái đang chạy (240Hz, do script đã sửa), không hiện cấu hình đã lưu.

Sửa bằng cách gọi `org.gnome.Mutter.DisplayConfig.ApplyMonitorsConfig` với method `2` (persistent), cùng layout và mode `2560x1600@240`. Đây là cách Settings ghi `monitors.xml` khi bấm Apply. Backup: `~/.config/monitors.xml.bak-20261026`.

### Bổ sung: sửa layout ngay trên màn hình khoá

Lần mở khoá 10:03 tần số đã đúng, nhưng script vẫn phải sửa `wrong_layout:DP-4:current=2560x1600+0+0` (3 modeset, ~4s). Journal lúc đang khoá:

```
09:59:16  màn thức dậy -> hub ngắt DP-1 -> Mutter áp cấu hình 2 màn (DP-4 +0+0, HDMI-0 +2560+0)
09:59:30  DP-1 quay lại -> Mutter thêm DP-1, HDMI-0 về +0+0
09:59:33  Mutter đưa DP-4 về +651+1080            <- lần này đúng
10:00:33  (lần thức dậy sau) dừng ở DP-4 +0+0      <- thiếu bước cuối, giữ nguyên tới lúc mở khoá
```

Mutter không ổn định ở bước cuối khi hub cắm lại DP-1 trong lúc khoá. Script giờ nghe thêm tín hiệu `org.gnome.Mutter.DisplayConfig.MonitorsChanged`. Khi **đang khoá** và màn hình đang bật (`xset q` → `Monitor is On`), sau 3s không còn thay đổi nào thì gọi `check_layout`, và nếu `wrong_layout`/`wrong_rate` thì áp layout bằng `xrandr` ngay trên màn hình khoá. Lúc mở khoá không còn gì phải sửa.

Chỉ chạy khi đang khoá, vì lúc không khoá `MonitorsChanged` cũng bắn khi người dùng đổi Display Settings, và khi đó không được kéo layout về bản cũ (việc cập nhật `layout.env` là của `monitor-fix-resync`). Bỏ qua khi màn hình tắt, để không đánh thức màn hình lúc đang ngủ.

### Bổ sung: sửa lúc màn hình thức dậy, chờ hub, sửa bằng 1 modeset

Thử tự động bằng `loginctl lock-session` → `xset dpms force off` (150s) → `xset dpms force on` → `sudo loginctl unlock-session` cho thấy thêm 3 điều:

1. **Hub ngắt DP-1 lúc màn hình đang tắt** (~15s sau DPMS off), không chỉ lúc thức dậy. Mutter cấu hình lại khi màn tắt và có lúc để DP-4 ở `+0+0`. Lúc màn hình thức dậy không có `MonitorsChanged` nào, nên phải bắt chính thời điểm thức dậy: khi đang khoá, vòng lặp đọc `xset q` mỗi giây, thấy `Monitor is On` chuyển từ tắt sang bật thì sau 2s kiểm tra layout.
2. **Không được sửa khi hub đang reset.** Lần mở khoá 10:15 script gọi `xrandr` lúc DP-1 chưa được Mutter bật lại, làm hub ngắt DP-1 thêm lần nữa (~19s). Giờ cả hai đường (khoá và mở khoá) đều chờ `all_outputs_active` (mọi output có geometry) rồi mới sửa. Sau khi mở khoá, nếu output đã bật sẵn thì sửa ngay, chỉ chờ thêm 3s khi Mutter đang dở tay.
3. **`nvidia-settings --assign CurrentMetaMode=<METAMODE_FULL>` sửa layout bằng 1 modeset (~1,5s)**, còn `xrandr` mất 3 modeset (~4s, mỗi output một lần). MetaMode đã khoá sẵn `2560x1600_240`. Giờ MetaMode là cách sửa chính, `xrandr` là dự phòng.

Kết quả đo:

| Trường hợp | Trước | Sau |
|---|---|---|
| Mở khoá 4s sau khi thức, layout bị Mutter làm sai lúc màn tắt | sửa sau khi mở khoá, 3 modeset | sửa trên màn hình khoá (10:29:18, 1 modeset); sau khi mở khoá: không modeset |
| Mở khoá 1s sau khi thức | — | layout đúng, không modeset |
| Khoá ngắn (40s, hub không ngắt) | — | không modeset |

### Log để debug

`~/.local/share/monitor-fix.log` giờ ghi đủ mốc để dựng lại timeline của một lần khoá/mở khoá:

```
11:31:27: Screen locked
11:31:35: Locked: monitors went to sleep
11:31:48: Locked: monitors woke up
11:31:52: Locked: layout issue: wrong_layout:DP-4:current=2560x1600+0+0:... — applying MetaMode...
11:31:53: Locked: layout restored via MetaMode
11:31:53: Locked: monitors changed
11:31:56: Locked: layout ok
11:34:11: Screen unlocked, starting monitor restore...
11:34:11: Layout correct (poll 1/1)
```

Đối chiếu với log của X server để thấy hub ngắt DP-1 và các lần modeset:

```bash
journalctl --since "<giờ>" -o short-iso | grep -E "DFP-1: disconnected|Setting mode|gkr-pam"
```

`gkr-pam: unlocked login keyring` là lúc nhập mật khẩu đúng; `Setting mode` là mỗi lần modeset (mỗi lần màn chớp đen).

## Cập nhật 2026-12-21: bỏ qua khi không cắm màn ngoài

### Triệu chứng

Dùng laptop không cắm màn ngoài, mở khoá xong thì chữ toàn desktop to gấp đôi (`xrdb -query` → `Xft.dpi: 317`).

### Nguyên nhân

Script luôn coi như đủ 3 màn. Log lần mở khoá 09:32:

```
09:32:09: Screen unlocked, starting monitor restore...
09:32:29: WARNING: not all outputs active after 20s, trying anyway
09:32:32: Layout issue: not_connected:HDMI-0 — applying MetaMode...
09:32:34: Attempt 1 failed (rc=1): /usr/bin/xrandr: cannot find mode 1920x1080
...
09:32:50: WARNING: All 5 attempts failed. Final state:
```

MetaMode 3 màn gồm 2 màn không tồn tại, X bỏ nó và chỉ giữ `DP-4`. Mutter dựng lại cấu hình, nhưng `monitors.xml` không có cấu hình chỉ-laptop nên tự chọn scale 200%. Nhân với `text-scaling-factor` 1.65: 96 × 2 × 1.65 ≈ 317 DPI.

### Đã sửa

Sau bước chờ hub, nếu output nào trong `EXPECTED_LAYOUT` không ở trạng thái `connected` trong `xrandr --query` thì ghi `Skipping restore: <output> is not plugged in` và dừng, không modeset. Output đã cắm nhưng chưa bật (`no_active_mode`) vẫn được sửa như trước. Đường sửa lúc đang khoá đã dừng sẵn khi `all_outputs_active` sai nên không cần đổi.

`monitor-fix-resync.sh` cũng bỏ qua khi chỉ có 1 output. Lưu Display Settings lúc chỉ có laptop (ghi cấu hình chỉ-`DP-4` vào `monitors.xml`) từng làm resync ghi đè `layout.env` thành `LAYOUT=DP-4 2560x1600+0+0`. Khi cắm lại 3 màn, script mở khoá sẽ kéo panel về `+0+0`, chồng lên `HDMI-0`.
