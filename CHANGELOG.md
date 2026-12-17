# Changelog

All notable changes to [tsOS-vhf](https://github.com/trackIT-Systems/tsOS-vhf) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses calendar-based release tags (`YYYY.M.P`).

tsOS-vhf images are built on [tsOS-base](https://github.com/trackIT-Systems/tsOS-base). Base-image changes that ship in a vhf release are listed here and attributed to the corresponding tsOS-base version.

This repository was previously published as **tRackIT OS** (and, for a period, also built **BatRack OS** images). Those historical tags are included below. 

## [Unreleased]

### Added

- The image adds its release and its services to `/usr/lib/tsos/versions.json` (`tsos-write-versions`), which tsconfig's telemetry collector `services` publishes; servers write each station's configs for these versions (trackIT-Systems/tsconfig#31). Each release has the file as an asset (`tsOS-vhf-arm64-<tag>.versions.json`). Needs a tsOS-base that writes the file (the release after 2027.0.19)
- A release build fails if a pinned service (pyradiotracking) is not a release: its tag must equal `version` in its pyproject.toml and point at the pinned commit (`.github/check-release-tags.py`)

### Changed

- pyradiotracking 0.5.2, the release of the pinned code (trackIT-Systems/tsconfig#31)

**Built on tsOS-base 2027.0.10. Its 2027.0.3 changes the root/pi privilege model (see [tsOS-base docs/security.md](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/security.md)). This is a reflash boundary: no delta update is published into it, and every device is reinstalled.**

### Changed
- The 2027 codename is **Cnephaeus**, as in tsOS-base (trackIT-Systems/tsOS-base#46)
- Build with pimod v0.11.0 (Docker image, GitHub Action, and pidiff; from v0.9.3)
- Local builds keep apt's and pip's downloads and the librtlsdr release packages in pimod's cache (`CACHE`, and `INSTALL` from a URL on the build host instead of `curl` in the image), shared with tsOS-base and the other variants in `~/.cache/pimod` on the host, so a rebuild only downloads what changed
- `radiotracking` runs only while `/data` is mounted: it starts when the data volume appears (`datafs`, or a USB disk that devmon bind-mounts) and stop when it goes away (`BindsTo=data.mount`, `WantedBy=data.mount`). Without a data volume it doesn't start, so nothing is written into the root overlay. See tsOS-base [docs/architecture.md](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/architecture.md#without-a-data-volume)

- Based on tsOS-base 2027.0.10 (from 2027.0.1)
- radiotracking sends the levels of each SDR's whole band in its state messages again, every `levels_interval_s` (300 s): peak, RMS, noise level and SNR (peak over noise). The per-bin spectrum stays optional and is not forwarded by the recommended bridge
- radiotracking logs to the journal through `python3-systemd`'s `JournalHandler` with a priority, `SYSLOG_IDENTIFIER=radiotracking` and the source location, following the [tsOS logging convention](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/logging.md), and logs nothing periodic above DEBUG; its warnings and errors reach `<host>/tsconfig/journal/radiotracking/<level>/…`. The docs show the bridge topics for them. A `schedule` entry in `radiotracking.ini` (tsconfig writes `schedule = ['']`) is ignored without a warning
- `radiotracking.service` runs as `pi` in a systemd sandbox (`ProtectSystem=strict`, writes only to `/data`, USB devices allowed) instead of root, and starts `/usr/local/bin/radiotracking` by absolute path
- usbfs memory limit is removed at boot via `/etc/tmpfiles.d/usbfs.conf` instead of in `radiotracking.service`
- `radiotracking.service` requires the `/boot/firmware` and `/data` mounts and only starts if `/boot/firmware/radiotracking.ini` exists
- pyrtlsdr v0.5.0 (from v0.4.0)
- `/usr/local/src` is root-owned (like in tsOS-base)
- librtlsdr is installed from the release packages of the [trackIT-Systems/librtlsdr](https://github.com/trackIT-Systems/librtlsdr) fork (v0.9.1, pinned by checksum) instead of being built from a submodule in the image, so no build toolchain is installed any more. The library moves to `/usr/lib/aarch64-linux-gnu`, the `rtl_*` tools to `/usr/bin`, the udev rules to `/usr/lib/udev/rules.d`. The release adds a usbfs mmap workaround and a fix for hangs on USB transfer errors
- radiotracking publishes `<host>/radiotracking/gain/<device>/…` without the retain flag, as tsOS-base retains nothing: a consumer that stamps on arrival stored the retained message as new after every reconnect. The record carries its time. The first gain message of each SDR clears the topic retained by earlier images
- `pi` and tsconfig control `radiotracking.service` through this image's polkit drop-in `25-tsos-vhf-systemctl.rules`, and the Pifile adds `radiotracking` to tsconfig's service list; tsOS-base 2027.0.9 lists neither any more
- The docs recommend a bridge that forwards only `matched/cbor` and `state/cbor` of radiotracking, with the outage a full queue covers
- Delta updates (pidiff) are only generated from releases at or after `DELTA_BASELINE`; pidiff pinned to v0.11.0

### Removed

- radiotracking web dashboard (`dashboard = False` in `radiotracking.ini`, no `--dashboard*` options), together with its Dash, Flask and plotly packages
- vhf's own Caddyfile and the `/radiotracking/` route; the tsOS-base Caddyfile applies unchanged
- uhubctl status published to `<host>/radiotracking/log/csv` on radiotracking start
- `wlan1.conf` boot-partition config and the optional `wlan1` extra Wi-Fi client it configured; no longer required
- librtlsdr submodule (`/usr/local/src/librtlsdr`) and the librtlsdr build in the image
- `/home/pi` helper files: `rtl_reflash.sh` with its `RTL2838UHIDIR.bin` EEPROM image, and the `relocate.py` lost+found recovery script
- `flash.sh`: flash images with [tsflash](https://github.com/trackIT-Systems/tsflash) instead

### Changed (via tsOS-base 2027.0.2–2027.0.10)

- Operator authentication: tsconfig and `/data` require a login with the `pi` password; `pi` has no `sudo` (polkit for allowed actions); `root` is reachable via SSH key only; `/boot/firmware` is root-owned
- Optional HTTPS on port 443 with a per-device certificate
- Samba removed; `/data` is reached via HTTP(S), WebDAV (`/data/dav/data/`) or SSH/SFTP
- Hotspot is WPA2-only; Avahi publishes over IPv4 only
- Huawei / Brovi E3372 sticks run in modem mode; Teltonika TRM200 and Quectel EC200A supported
- WittyPi RTC driver installed prebuilt from `wittypi4` 0.2.0
- mqttutil is replaced by tsconfig's telemetry daemon `tstelemetry`
- Services log to the journal with priority, identifier and source location, and are quiet at the default level `WARNING` ([logging convention](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/logging.md))
- `tsconfig.yml` is installed to `/etc/tsconfig` instead of the boot partition; the smartsolar and solarlife configs move to `/etc`
- One trusted clock: a clock is trusted once chrony has a source. The WittyPi RTC that passed tsschedule's check is one of chrony's sources (`refid RTC`, behind NTP and GNSS), so a station without network and GNSS reaches `time-sync.target` from its RTC and starts radiotracking ([time](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/time.md))
- Mosquitto keeps the bridge's queue through outages and power cuts: up to 100000 QoS 1 messages per client, saved every 5 minutes ([MQTT](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/mqtt.md)). Station services publish at QoS 0 without a time and retain nothing
- `/etc/geolocation` links to `/run/tslocation/geolocation`, the effective position from `tslocation`
- No envsense sensors are configured by default; `tstelemetry` records the onboard temperatures
- The polkit unit allowlist lists only tsOS-base's units, and tsconfig's default service list only its services
- sshd reads pi's server keys from the boot partition instead of copying them
- tsconfig shows the reset reason of the last boot on the status page, and `tstelemetry` publishes it (`rsts` collector)

### Added (via tsOS-base 2027.0.2–2027.0.10)

- `smartsolar.service` (Victron SmartSolar) and `solarlife.service` (SolarLife MPPT) readout daemons
- Per-install Bluetooth address
- `tstelemetry` publishes journal entries per unit and level to `<host>/tsconfig/journal/<unit>/<level>/{csv,json,cbor}`, rate-limited, and counts to `<host>/tsconfig/journalstats/…`
- Local MQTT broker over WebSockets at `/mqtt`, behind the login
- tsconfig live dashboard, with the charge controller on the status page
- Location service `tslocation` (tslocationd): measures the station's position (`/run/tslocation/location.json`), and records a GNSS-timed track in `mobile` mode to `<host>/tslocation/track/…` and `/data/<host>/tslocation/track/` ([location](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/location.md))
- `python3-systemd`, through which tsOS services and radiotracking log to the journal
- Kernel crash logs in `/data`: after a panic or oops, the end of the kernel log survives the reboot (ramoops) and is moved to `/data/<host>/pstore/` once the clock is trusted ([watchdog](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/watchdog.md#crash-logs))
- Caddy imports route drop-ins from `/etc/caddy/tsos.d/*.caddy` into the shared site block; vhf ships none

### Fixed (via tsOS-base 2027.0.7–2027.0.10)

- A station that runs out of memory recovers instead of thrashing for hours: `systemd-oomd` (with `psi=1`) kills the unit whose memory pressure stays above 60% for 20 s, and systemd restarts it. radiotracking restarts after 60 s; 10 restarts within 15 minutes reboot the station ([memory](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/memory.md))
- A kernel oops, storage that stops answering for 300 s (`hung_task_panic`) and an RCU stall now reboot the station through `panic=10`, instead of leaving it hung while systemd keeps feeding the watchdog ([watchdog](https://github.com/trackIT-Systems/tsOS-base/blob/main/docs/watchdog.md))
- `hostname-config.service` runs at boot again (since 2026.9.1 it never started), so a station is named after `systemd.hostname=` in `cmdline.txt`, or `tsos-vhf-<serial>` while that is `tsos-default-name`, instead of `raspberrypi`. radiotracking uses the hostname as its station name in topics and file names
- gpsd runs on stations with an LTE modem (the modem's NMEA port is added after `gpsd.socket`; gpsd runs read-only)
- First boot no longer enables `caddy-api.service`, `systemd-networkd`, `nftables.service` and other units by Debian's presets
- tsconfig no longer answers some requests with 502 after idle keep-alive connections
- VE.Direct cables are matched by their USB strings, not every FTDI chip; the Raspberry Pi 4 hotspot drops WPA-PSK-SHA256

## [2027.0.1] - 2026-09-23

Built on [tsOS-base 2027.0.1](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2027.0.1). Major platform upgrade to Debian Trixie (kernel 6.18); arm64-only; application sources relocated to `/usr/local/src`.

### Changed

- Based on tsOS-base 2027.0.1 (from 2026.9.1)
- `librtlsdr`, `pyrtlsdr`, and `pyradiotracking` source trees moved to `/usr/local/src` (matching tsOS-base convention)
- Build uses pimod v0.9.3 (from v0.9.1)
- Install radiotracking pip dependencies `janus`, `comm`, `nest-asyncio`, and `retrying` alongside `dash` (required because packages are installed with `--no-deps`)
- Caddy `/data` proxy updated for FileBrowser Quantum (via tsOS-base 2027.0.1)
- `libusb-1.0-0-dev` added as a librtlsdr build dependency (required on tsOS-base 2027.0.1 / Trixie)

### Removed

- armhf image builds and `tsOS-vhf-armhf.Pifile` (tsOS-base 2027.0.1 is arm64-only)

### Added (via tsOS-base 2027.0.1)

- FileBrowser Quantum v1.5.6-stable at `/data/` (replaces File Browser; same URLs, no-auth)

### Changed (via tsOS-base 2027.0.1)

- Raspberry Pi OS Lite base image updated to 2026-09-15 (Trixie, kernel 6.18)
- Application git submodules in base live under `/usr/local/src` instead of `/home/pi`
- `uhubctl` installed from apt instead of built from source
- WittyPi RTC DKMS module and overlay installed from `wittypi4` (`tsschedule` no longer ships the kernel driver)
- Updated `tsconfig` (saving configuration no longer deploys automatically; save and deploy are separate actions)
- Default `pi` password, zsh login shell, and passwordless `sudo` set in the image; first-boot `userconfig.service` disabled

## [2026.9.1] - 2026-09-17

Built on [tsOS-base 2026.9.1](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2026.9.1). Recovers radiotracking analyzers that stall before the first USB sample, and picks up platform fixes since 2026.4.1 (hostname at boot, Wi-Fi reconnect, environmental sensors).

### Changed

- Tag releases use the matching `CHANGELOG.md` section as the GitHub release body (fall back to generated notes if that heading is missing)
- Based on tsOS-base 2026.9.1 (from 2026.4.1)

### Added (via tsOS-base 2026.6.1–2026.9.1)

- `pyenvsense` environmental sensor daemon (`envsensed`), default config at `/boot/firmware/envsense.yml` (SoC temperature)
- Second I2C bus (`dtparam=i2c_vc=on`)
- `wificheck` service for automatic Wi-Fi reconnection
- `mqttutil` reporting of `vcgencmd` firmware metrics (clocks, voltages, PMIC, throttling) and RP1/PMIC thermals
- Avahi restricted to `eth0` and `wlan0` (excludes macvlan and other virtual interfaces)

### Changed (via tsOS-base 2026.6.1–2026.9.1)

- ARM I2C bus 1 baud rate set to 400 kHz
- `hostname-config` runs as a `network-pre.target` service before Avahi and NetworkManager (hostname/timezone via files, not D-Bus)
- Updated `tsconfig` and `tsschedule` (mqttutil.conf, brownout recovery, `huaweicheck` / `wificheck`, fixed maintenance clock times)
- `tsupdate` rsync behaviour improved

### Fixed

- Restart radiotracking analyzers that hang before the first USB sample (libusb stall after device open was never recovered)
- `hostname-config` systemd ordering cycle with `sockets.target` that skipped the unit at boot (via tsOS-base 2026.9.1)
- `tsupdate` preserves `cmdline.txt` mtime/atime during tryboot so tsconfig does not treat it as newer than the source config (via tsOS-base 2026.7.2)

## [2026.5.1] - 2026-05-08

Field Release III / 2026. Adds an explicit tuner-bandwidth setting and SDR metrics for configuration in challenging RF environments.

### Added

- `tuner-bandwidth` parameter for radiotracking (defaults to twice the sample rate)
- SDR metrics reporting (`peak`, `rms`, `snr`) for local configuration

## [2026.4.1] - 2026-04-15

Field Release II / 2026. Tested with 1.2 MHz sampling rate and 1024 FFT size on Raspberry Pi 4-based vhf:trackers. Setting the signal threshold too low increases load and can exhaust station resources.

### Added

- Ringbuffer for SDR data to decouple I/O from CPU
- Update artifacts for both the previous release and the previous stable release

### Changed

- radiotracking runs without a bash wrapper and at higher priority (`Nice=-10`)
- Smaller image by removing `*.pyc` files during build
- Based on [tsOS-base 2026.4.1](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2026.4.1) (WiFi priority-based station/hotspot mode, dedicated tsconfig feature flags, background services at `Nice=10`, updates applied by default)

### Fixed

- Hang-ups that could occur during SDR termination

## [2026.3.2] - 2026-03-03

Field Release I / 2026. Mission-critical fixes and improvements for the 2026 field season; most of them come from tsOS-base.

### Changed

- Based on [tsOS-base 2026.3.2](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2026.3.2)
- GitHub image builds run only on tags

### Added (via tsOS-base 2026.3.2)

- Default reporting to `tsos.trackit-system.de`
- Solarlife solar charger readout
- tsconfig reset / wipe option
- Reporting of tsOS version and modem status to the backend

### Changed (via tsOS-base 2026.3.2)

- Using `wpa_supplicant` as the WiFi backend

### Fixed (via tsOS-base 2026.3.2)

- WittyPi 4 power readout
- VE.Direct serial readout
- Memory leak in Solarlife mqttutil usage

## [2026.1.2] - 2026-01-28

Field Candidate III. Further improvements after the first 2026 field candidate.

### Added

- pidiff-based update tarball between consecutive images (`.pidiffignore` for `*.pyc`, shadow files, and `.DS_Store`)

### Changed

- Based on [tsOS-base 2026.1.2](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2026.1.2)
- tsconfig pyradiotracking summary

### Fixed

- Correct termination of radiotracking, allowing lower power consumption
- tsschedule support for Raspberry Pi 5 Compute Module (via tsOS-base)
- Install `rpiboot` for tsflash support (via tsOS-base)

## [2026.1.1] - 2026-01-21

Field Candidate II. Git tag only; no GitHub Releases page was published for this version.

### Changed

- Based on [tsOS-base 2026.1.1](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2026.1.1)

### Added (via tsOS-base 2026.1.1)

- tsflash SD-card flashing tool

### Changed (via tsOS-base 2026.1.1)

- `chronyd-restricted.service` removed in favor of `chrony.service`
- tsconfig updated for tsupdate support
- filebrowser serves `/data` instead of `/media`

### Fixed (via tsOS-base 2026.1.1)

- Network configuration via NetworkManager connection files (instead of netplan)
- Continue `devmon` mounting after `fsck` error (`errors=continue`)

## [2025.12.6] - 2026-01-05

Field Candidate I. Core radiotracking behavior is unchanged; the image picks up the tsOS-base field-candidate platform (5-partition layout, overlayroot, updates).

### Changed

- Based on [tsOS-base 2025.12.6](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.12.6)

### Added (via tsOS-base 2025.12.6)

- Samba file sharing
- 5-partition boot layout
- overlayroot booting
- Persistent systemd journal

### Changed (via tsOS-base 2025.12.6)

- Upgrade to Raspberry Pi OS trixie
- Bluetooth enabled on all hardware revisions

### Fixed (via tsOS-base 2025.12.6)

- Reduced image size
- WPA2 authentication with iwd

## [2025.11.4] - 2025-11-14

Pre-release. tsOS-base version bump.

### Changed

- Based on [tsOS-base 2025.11.4](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.11.4)

## [2025.11.3] - 2025-11-13

Pre-release.

### Changed

- Based on [tsOS-base 2025.11.3](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.11.3)
- `os-release` version codename now follows the configured Debian suite (`trixie`) instead of a leftover `bookworm`/`trixie` mismatch
- radiotracking systemd description set to a full service summary
- radiotracking now `Requires=time-sync.target`

### Removed

- Embedded SSH keys from `home/pi/.ssh/` (authorized keys and a baked-in ed25519 identity)

## [2024.10.4] - 2025-10-29

Pre-release, despite the `2024.10.4` tag name. Renovates the image for Raspberry Pi OS trixie and tsconfig-based configuration.

### Changed

- Based on [tsOS-base 2025.10.4](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.10.4)
- Build uses a newer pimod and runs the GitHub workflow on ARM
- radiotracking is installed with `--no-deps` pip flags aligned with the trixie image

### Removed

- `radiotracking-config.service` (configuration moves to tsconfig)
- Bundled bootstrap / Font Awesome assets from the local HTML tree

## [2025.6.1] - 2025-06-10

Field Release III / 2025.

### Added

- Submodule git directories installed into the image (`librtlsdr`, `pyradiotracking`, `pyrtlsdr`) so the shipped sources match the build
- Third `datafs` exFAT partition created on first boot (via [tsOS-base 2025.6.2](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.6.2))

### Changed

- Based on tsOS-base 2025.6.2
- Updated pyradiotracking
- Fixed CPU frequency pinning disabled; default scheduler remains in use (via tsOS-base)

### Fixed

- Boot time reduced from ~130 s to ~20 s (via tsOS-base)
- `vedirect_dump` bugfixes (via tsOS-base)

## [2025.4.1] - 2025-04-09

Field Release II / 2025 (with `vga_gain` fix). First field release published under the tsOS-vhf name.

### Changed

- Based on [tsOS-base 2025.3.3](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.3.3)
- Default `vga_gain` is now `7`
- Default `signal_threshold_dbw` is now `-95.0`
- New GitHub releases are created as prereleases until promoted

### Fixed

- Termination status used a timezone-naive timestamp, which could produce a CBOR error (fix completed in 2025.3.2; defaults corrected here)

## [2025.3.2] - 2025-03-28

Field Release I / 2025 (with termination fix).

### Fixed

- radiotracking termination status no longer writes a timezone-naive timestamp (avoids CBOR errors on shutdown)

## [2025.3.1] - 2025-03-18

Field Release I / 2025.

### Added

- Timezone configuration via bootfs, WittyPi update, and `authorized_keys` via bootfs (via [tsOS-base 2025.3.2](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.3.2))

### Changed

- Based on tsOS-base 2025.3.2
- pyrtlsdr v0.3.0 (compatible with librtlsdr 0.6.0–0.9.0)
- Default `vga_gain` set to `3`
- Default `signal_threshold_dbw` lowered to `-100.0`
- Default `snr_threshold_db` lowered to `3.0`
- radiotracking timestamps are timezone-aware

## [2025.1.dev2] - 2025-01-28

### Changed

- Based on [tsOS-base 2025.1.2](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2025.1.2)
- Default RTL-SDR mixer stages: `lna_gain = 15`, `mixer_gain = 14`, `vga_gain = 15`
- tsOS-base repository rename reflected in the build `FROM` URL

### Added

- GitHub release badge on the project readme

## [2025.1.dev1] - 2025-01-23

### Changed

- Rebranded tRackIT OS to **tsOS-vhf**
- Based on tsOS-Base 2025.1.1
- Updated pimod

### Removed

- BatRack OS image and related build/configuration files

## [2024.10.1] - 2024-10-25

Last tRackIT OS-branded image.

### Changed

- Updated pyradiotracking; AGC is disabled

## [2024.09.1] - 2024-09-26

### Added

- Build against the [librtlsdr fork](https://github.com/librtlsdr/librtlsdr) (R802T gain stages `lna_gain`, `mixer_gain`, `vga_gain`; PLL lock)
- pyrtlsdr as a first-class submodule

### Changed

- Based on tsOS-Base 2024.09.2
- Default `center_freq` is `150155000` Hz
- Default `signal_max_duration_ms` is `50.0`

### Removed

- BatRack OS build target from the primary workflow (files remained until 2025.1.dev1)

## [2024.05.2] - 2024-05-08

### Changed

- Based on [tsOS-Base 2024.05.1](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2024.05.1)

## [2024.05.1] - 2024-05-02

Field Season Update II.

### Changed

- Based on tsOS-Base 2024.04.2

### Fixed

- Startup time-sync issue (via tsOS-Base)

## [2024.04.1] - 2024-04-23 [YANKED]

Field Season Update I. Do not use: this image does not reach `time-sync.target` in some cases. Use [2024.05.1](#2024051---2024-05-02) or later.

### Changed

- Based on [tsOS-Base 2024.04.1](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2024.04.1)

### Fixed

- Protect `resolv.conf` so WiFi / LTE changes do not leave networking unusable (via tsOS-Base)
- WittyPi: file-open leak with mqttutil (I2C bus handle not closed, hitting the open-file limit) (via tsOS-Base)

## [2024.03.1] - 2024-03-05

Field Season Release.

### Added

- WittyPi schedule management (via [tsOS-Base 2024.03.1](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2024.03.1))
- Brovi E3372-325 support on boot (via tsOS-Base)

### Changed

- Based on tsOS-Base 2024.03.1
- Improved huaweicheck handling and software reset (via tsOS-Base)

## [2024.02.1] - 2024-02-21

Workshop Release.

### Added

- WiFi client on `wlan1` (configure via `/boot/firmware/wlan1.conf`)
- Driver for RTL 8822bu WiFi (Amolove AC1200)

### Changed

- Raspberry Pi OS bookworm via [tsOS-Base 2024.02.3](https://github.com/trackIT-Systems/tsOS-base/releases/tag/2024.02.3)

## [2024.01.1] - 2024-01-02

First image built on the split tsOS-Base / tRackIT OS structure.

### Changed

- Build consumes a pre-built tsOS-Base image instead of assembling the whole stack from Raspberry Pi OS in this repository
- Boot configuration moved under `/boot/firmware/`
- Raspberry Pi OS and packages updated (2023-11)

### Added

- I2S microphone module
- Relocate radiotracking files recovered from `lost+found`

### Removed

- In-tree `huaweicheck.py` (logic lives in the base image)

## [BatRack-OS-2023.07.1] - 2023-07-03

BatRack OS image from this repository.

### Added

- Relocate radiotracking files recovered from `lost+found`

## [tRackIT-OS-2023.05.3] - 2023-05-31

Final May 2023 tRackIT OS release; focused on connectivity stability.

### Added

- Internet connectivity via the `usb0` interface (Brovi E3372-325)
- mqttutil queries additional Huawei status fields
- huaweicheck enabled and updated (USB-hub power-cycle recovery)

### Changed

- Sysdweb interface cleanup
- Avahi HTTP service name uses the hostname

## [BatRack-OS-2023.05.3] - 2023-05-30

### Added

- Additional Huawei modem status in mqttutil
- Internet access via `usb0` (Brovi E3372-325)

## [BatRack-OS-2023.05.2] - 2023-05-26

### Fixed

- pybatrack bugfixes

## [BatRack-OS-2023.05.1] - 2023-05-17

### Changed

- Updated BatRack / pybatrack and default configuration
- Raspberry Pi camera exposed on the Caddy frontend

## [2023.05.1] - 2023-05-08

### Changed

- Raspberry Pi OS updated to the 2023-05-03 bullseye lite image
- armhf builds supported
- Caddy updated

### Removed

- Legacy apt-testing import

## [2023.04.1] - 2023-04-17

### Changed

- Updated pyradiotracking: read the exact SDR frequency back from the device (needed for 1 MHz sampling stations)

### Fixed

- mosquitto starts only after time sync

## [2023.03.3] - 2023-03-31

### Changed

- mqttutil waits for time sync
- SmartSolar runs as a process rather than a Python module

## [2023.03.2] - 2023-03-20

### Added

- gpsd started by default (time sync for stations without internet)

### Changed

- Release image renamed to `tRackIT-OS-*.img`

## [2023.03.1] - 2023-03-06

Tag `2023.03.1-beta1` points at the same commit.

### Changed

- Raspberry Pi OS updated to the 2023-02-21 bullseye lite image

### Added

- Huawei E3372 status via the local API

## [2023.02.1] - 2023-02-21

First calendar-tagged tRackIT OS image of 2023, based on Raspberry Pi OS bullseye (2022-09-22). The image already included the radiotracking stack, MQTT logging, GPS/chrony time sync, Victron Energy SmartSolar readout (`pysmartsolar`), Huawei/Brovi E7720-325 support, Avahi services, a landing page, and `flash.sh` for writing SD cards.

[Unreleased]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2027.0.1...HEAD
[2027.0.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2026.9.1...2027.0.1
[2026.9.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2026.5.1...2026.9.1
[2026.5.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2026.4.1...2026.5.1
[2026.4.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2026.3.2...2026.4.1
[2026.3.2]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2026.1.2...2026.3.2
[2026.1.2]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2026.1.1...2026.1.2
[2026.1.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.12.6...2026.1.1
[2025.12.6]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.11.4...2025.12.6
[2025.11.4]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.11.3...2025.11.4
[2025.11.3]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.10.4...2025.11.3
[2024.10.4]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.6.1...2024.10.4
[2025.6.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.4.1...2025.6.1
[2025.4.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.3.2...2025.4.1
[2025.3.2]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.3.1...2025.3.2
[2025.3.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.1.dev2...2025.3.1
[2025.1.dev2]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2025.1.dev1...2025.1.dev2
[2025.1.dev1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.10.1...2025.1.dev1
[2024.10.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.09.1...2024.10.1
[2024.09.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.05.2...2024.09.1
[2024.05.2]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.05.1...2024.05.2
[2024.05.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.04.1...2024.05.1
[2024.04.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.03.1...2024.04.1
[2024.03.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.02.1...2024.03.1
[2024.02.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2024.01.1...2024.02.1
[2024.01.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/BatRack-OS-2023.07.1...2024.01.1
[BatRack-OS-2023.07.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/tRackIT-OS-2023.05.3...BatRack-OS-2023.07.1
[tRackIT-OS-2023.05.3]: https://github.com/trackIT-Systems/tsOS-vhf/compare/BatRack-OS-2023.05.3...tRackIT-OS-2023.05.3
[BatRack-OS-2023.05.3]: https://github.com/trackIT-Systems/tsOS-vhf/compare/BatRack-OS-2023.05.2...BatRack-OS-2023.05.3
[BatRack-OS-2023.05.2]: https://github.com/trackIT-Systems/tsOS-vhf/compare/BatRack-OS-2023.05.1...BatRack-OS-2023.05.2
[BatRack-OS-2023.05.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2023.05.1...BatRack-OS-2023.05.1
[2023.05.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2023.04.1...2023.05.1
[2023.04.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2023.03.3...2023.04.1
[2023.03.3]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2023.03.2...2023.03.3
[2023.03.2]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2023.03.1...2023.03.2
[2023.03.1]: https://github.com/trackIT-Systems/tsOS-vhf/compare/2023.02.1...2023.03.1
[2023.02.1]: https://github.com/trackIT-Systems/tsOS-vhf/releases/tag/2023.02.1
