# Changelog

## Unreleased

### Hardware
- A printed case for the Leonardo with the USB Host Shield, in `hardware/case`: STEP, STL and 3MF files, the parametric source, the
  screws, the print settings and the assembly steps.

### Security
- `serde_json` 1.0.157 and `serde` 1.0.230, for RUSTSEC-2026-0649, RUSTSEC-2026-0650 and RUSTSEC-2026-0659.

### Windows
- The scheduled task keeps its security descriptor even when the account name of the token cannot be resolved.

### Docs
- macOS: `typedeck` needs the Accessibility permission again after every upgrade that replaces it (docs/INSTALL.md,
  docs/TROUBLESHOOTING.md). The compatibility table and docs/ARCHITECTURE.md reflect the 1.0 tests on a real Mac and a real Windows PC.

### Tests
- `WIN_HOST` defaults to `windows` in every Windows test, `WIN_VMID` has to be given, and CONTRIBUTING.md lists every test variable.

## 1.0.0 - 2026-11-17

The program is rewritten in Rust. Configuration, backups, `capture-consent.json`, the typing history, macro files, the HTTP API and
WebSocket on 127.0.0.1:7788, the serial protocol with firmware 15, the command line and the services (`io.github.cristobaltormo.typedeck`
with the move from `cc.cristobal.typedeck`, the systemd user unit, the `Typedeck` scheduled task) are the same, so an upgrade keeps
everything and 0.9.1 can be put back over it. The macOS helpers and the firmware are unchanged, so they keep their permissions; the
`typedeck` binary itself is new, so on macOS give it the Accessibility permission again after upgrading (see docs/INSTALL.md).

Before the release it was tried on a real Mac and a real Windows 11 PC with the board; what that found is fixed under macOS
and Windows below (both macOS fixes and the uninstall one were already wrong in 0.9.1).

### Resources
- On Linux the release binary is 3.6 MB instead of 8.2 MB and uses about 2.8 MB of memory when idle instead of 12.6 MB; it starts in
  about 26 ms instead of 85 ms. The Windows executables are 2.2 MB instead of 8.6 MB (measured on a mingw build; the release is built
  with MSVC). Measurements in `docs/PERFORMANCE.md`.
- No async runtime: a handful of threads, one timer thread for every hold, double press and delayed save, and a single worker that
  coalesces mask, key reporting and layer updates to the board instead of one task per change.

### Fixes
- Mask, key reporting and layer updates to the board can no longer arrive out of order (they were sent from independent tasks), and
  keys typed back by the engine are sent in order through one queue.
- `config::validate` (formerly `config.Validate`) no longer shares data with its input; names and the OBS password are cut at a character boundary instead of in
  the middle of a UTF-8 sequence; when a configuration has the same key written in upper and lower case, the result no longer depends
  on map order.
- Two backups made in the same second no longer overwrite each other, and only files named like backups are listed and restored.
- The text layouts build their reverse table once instead of lazily from several threads.
- The review of a macro file with only global keys (`POST /api/macros/inspect`) no longer fails because validation demanded a layer;
  such a file only brings global keys.
- The end of a timer only plays the macOS sound on macOS, and every child process is reaped instead of left as a zombie.
- Reading the clipboard on Linux has a timeout (an unresponsive owner could block the action for ever).
- Session variables found on Linux (Sway, Hyprland, Wayland, D-Bus) are kept by the program and passed to the commands it runs
  instead of changing its own environment while other threads read it.
- A shell action whose command leaves a process in the background returns its output after 2 seconds instead of waiting for it.
- On macOS, a key without a macOS key code fails with a message instead of typing an "a"; a modifier remapped twice is resolved in a
  fixed order.
- On Windows a serial read never waits more than 200 ms even if the driver ignores the time-outs, so closing the port is prompt.
- Long-polling `/api/events` stops when the browser goes away instead of holding a thread for up to 30 seconds.
- The HTTP server limits headers, bodies (2 MB) and connections (64), gives each request 5 seconds in total for its headers and 10 for
  its body, so a slow or idle connection is closed, and rejects ambiguous requests (two `Host` or `Content-Length` headers, both a
  length and chunked encoding). A method the route does not take gets 405 with `Allow`.

### Changes
- The editor's static files are served uncompressed (the gzip copies made at start-up are gone: on the loopback they only cost memory)
  and their ETags are different, so a browser fetches them once more after the upgrade.
- `stats` of software capture says `capture=` like the firmware instead of `captura=`; a few outputs that were in Spanish are in English:
  the caffeinate action answers `on` and `off`, a sequence is described as `N steps`, the setup summary says `on` and modifier
  remapping uses `Right Ctrl` and so on.
- HTTPS for the HTTP action uses rustls on Linux (with the system certificates, or Mozilla's if none are found) and the system `curl`
  on macOS and Windows, which ship with it.
- Windows resources (manifest, version information, icon) are generated by `build.rs`; `packaging/windows/mkres` and the `.syso` files
  are gone. Builds: static musl for Linux, native for macOS, MSVC for Windows, all in CI.
- Pre-release tags such as `v1.0.0-rc.1` are published as pre-releases and do not become the latest release.

### Editor
- A visual redesign of the whole editor (styles, layout and dialogs).
- With the editor open in two tabs, saving in one makes the other reload the configuration (a new `config` event on the WebSocket
  and `/api/events`) instead of overwriting the newer changes with its next autosave; a tab with unsaved edits keeps them.
- Fixes: the shortcut recorder no longer keeps swallowing keys after it closes; importing an invalid setup file shows an error instead
  of breaking the app; moving or deleting a layer keeps the layer actions that point to other layers right; the countdown of a test
  no longer fires after its dialog is closed; Backspace on a panel button no longer clears the selected key; empty fields no longer
  show the text "null"; the density setting is applied; saves reach the program in the order they were made; after a reconnection
  the editor fetches the configuration, status and keyboard again.

### macOS
- Text that goes in through the clipboard (characters the layout cannot type with keys, such as `€`) is no longer garbled into
  Mac Roman when Typedeck runs as a launch agent, and the clipboard it puts back afterwards keeps its accents: `pbcopy` and `pbpaste`
  run with a UTF-8 locale instead of the empty one launchd gives.
- With software capture and the Spanish ISO layout, `<`, `>`, `\`, `º` and `ª` come out right when the keyboard reports itself as
  ANSI, as the board does: injected keys follow the layout tables instead of the type of the last physical keyboard.

### Windows
- `typedeck install` creates the scheduled task again when the environment does not name the account, as over SSH, where
  `USERDOMAIN` is `WORKGROUP`: the account now comes from the process token, as it did in 0.9.1, instead of falling back to a Run
  entry and starting a copy that died with the session.
- `typedeck uninstall` can remove a scheduled task that was created from an administrator terminal: the task gives the user who
  installed it full control, so a normal terminal no longer gets "Access denied" and leaves the task behind.

### Tests
- 215 unit tests on Linux (181 of them also run for Windows) ported from the Go suite and extended (configuration, gestures, layers, capture filter and selector, software capture,
  the macOS backend against a fake helper, Linux key handling, the board protocol against a fake firmware, OBS against a fake server,
  the HTTP API and WebSocket, SHA-1, SHA-256 and base64 vectors), plus 9 interactive Windows checks as ignored tests, and an
  integration test (debug builds) that a panic in a worker thread ends the program with status 70 instead of leaving it half running.
- `tests/e2e/measure.py` (`make measure`) measures memory, CPU, start-up and macro latency against the simulated board.
- `tests/e2e/macos_typing.py` (`make e2e-macos-typing`) types the same texts as the Windows test through the board and through the
  software path into a window of its own, and checks Command shortcuts.
- `PRESS=board make e2e-macos-capture` lets the board press F6 over USB, so the software capture test runs with nobody at the Mac.
- `tests/e2e/hardware.py` puts the configuration back and resumes the program when it stops half way, and says when Typedeck was
  not started with `TYPEDECK_DEV=1`. The test window has an Edit menu, so Command+A and Command+X work in it, and no text substitutions.
- The interactive Windows tests no longer depend on the system language, and run their consoles through `conhost --headless`, so no
  Windows Terminal window takes the focus from the test box.
- The Windows platform tests bring the test box to the front before typing, and stop without typing anything if they cannot.
- The editor self test on Windows and on a real Linux machine runs Chrome at 1440x900, as in CI, so the drag tests reach every key.
- The OBS test no longer expects an English error message, and `windows_real.py` checks that closing an app matches the program,
  not a window title, as it does since 0.9.0.

## 0.9.1 - 2026-11-11

### Editor
- Dragging a key to another no longer depends on the keyboard staying the same size: the drop target is found on whatever keyboard
  is on screen, and the self test waits for the layout to settle instead of sleeping, which made it fail from time to time.

### Linux
- The user service no longer needs a restart after you log in: Sway, Hyprland and Wayland sockets are found in the runtime directory when
  the program needs them, so per-application layers and clipboard pasting work from the first minute.
- Text that has to be pasted goes in with Ctrl+Shift+V when the window in front is a terminal.
- `doctor` fails the graphical session check when there is no display; removing the package gives `/dev/uinput` back to root unless an
  upgrade is under way; the package recommends `wl-clipboard` and its description mentions software capture; one message was in Spanish.

### Tests
- New `make e2e-macos-capture` and `make e2e-windows-physical`, which drive a real Mac and a real Windows PC with their own keyboards
  (macro, swallowed key, lock, suspend), and the Windows virtual machine run now also runs the Go tests of `board`, `capture` and
  `config` natively.

## 0.9.0 - 2026-11-11

### Windows
- A second copy no longer starts: it opens the editor of the running one. Opening `typedeck.exe` by hand opens the editor and puts an
  icon in the notification area (Open editor, status, Restart, Quit); a fatal error at start-up shows a message box.
- Orderly stop: `taskkill` without `/F`, signing out and shutting down release the board and save the statistics. `uninstall` stops
  the program that way (forcing it only if it does not answer in 8 seconds) and no longer depends on the language of Windows.
- Locking the screen or suspending releases the captured keys and they are captured again afterwards. Both go through one path (the
  tray window calls `Pause` and `Resume`; `Resume` also reinstalls the hook), and the second hidden window of the hook is gone.
- Software capture: if the hook cannot be reinstalled the session is declared dead and restarted instead of staying "alive" without a
  hook; a `Start` that times out cancels its thread, so no orphan hook is left; `AC Search` is a media key like on Linux. Serial port: concurrent readers are serialised and a write after `Close` fails
  cleanly.
- `typedeck install` makes the scheduled task from XML: no time limit, runs on battery, never starts two copies, restarts after a
  failure, for your own account and with limited rights; without permission to create tasks it uses the `Run` key.
- The release ships `typedeck-cli.exe` for terminals (output and exit code of `doctor`, `install`, `uninstall`), and the executables
  carry a manifest, version information and an icon.
- Serial port: overlapped I/O, so a pending read never delays a write; a short write is an error; only COM ports of the supported
  boards (USB vendor and product id) are opened.
- The typing history moves to `%LOCALAPPDATA%` and the log rotates at 1 MB instead of being truncated.
- Applications: opening one that is already running brings its window to the front (restoring it only if minimised) instead of
  starting another; Microsoft Store apps are listed and opened; closing and "is it in front" match the program, not the window title.
- Text: typed text no longer erases an image or files on the clipboard, is kept out of the clipboard history, and the clipboard is
  restored when the target program has read the text. Scan codes and extended keys are complete, the numeric keypad and international
  keys map, Alt Gr is kept and Ctrl or Alt from the layout are honoured. `cmd` output keeps its accents and `{clipboard}` in shell
  actions no longer drops characters.
- Layout detection follows the layout id and variants, and only Spanish (Spain) selects `es-win`.
- Popups replace the previous one, appear on the monitor in use and scale per monitor; notifications use the notification area icon
  instead of PowerShell; dark mode notifies running programs; sleep uses the system call.

### Software capture, all systems
- The consent is recorded on the installation (`capture-consent.json`, outside `config.json` and its backups) by the same call that
  turns the mode on. Restoring a backup, importing a configuration, `POST /api/config` and a `config.json` that says `software`
  without that record can no longer turn on the keyboard hook: they are normalised to `board` and the log and a notice say so.
  Configurations written by earlier builds of this branch fall back to the board once.
- With software capture, keys without a macro are reported to the program (and so reach the WebSocket and the history) only while the
  key assistant detects keys or when you turned the typing history on; an open editor no longer asks for every key, and the consent
  text says that the history records what you type in every application. With the board nothing changes. `SECURITY.md`, the FAQ and
  the READMEs state the real limit: the editor's port is shared by every local user, so do not use Typedeck on a shared computer.
- A failed start retries with a growing delay (4 s, doubling up to 2 minutes) instead of every 4 s. If switching to software capture
  fails, at start-up or when applying a configuration, the board stays active and a notice is shown; switching is serialised, and
  `Pause` and `Resume` reach both sources. State changes (connected, disconnected) are delivered in order with the key events.
- `capture.Source` is split into `Capturer` and `Injector`; what only the board has (`LayerSetter`, `Commander`, `RawDoer`,
  `SysReporter`) is separate. Injecting with the hook off says that capture is not running instead of "unsupported".
- Release: the macOS helpers keep their execute bit in the archives (artifacts lose it between jobs); `make archives` sets it and
  fails if a helper is not executable inside the archive, and the release fails if a helper is missing. The generated example
  macros use documentation addresses (`192.0.2.x`). The compiled `typedeck` binary that had been committed by mistake is gone and
  ignored.

### macOS
- The launch agent is now `io.github.cristobaltormo.typedeck`; `install` and `uninstall` remove the old `cc.cristobal.typedeck` one, so upgrading
  needs no manual step.
- Software capture on macOS: Typedeck works without the board. `typedeck-capture`, a small Swift helper that the program starts and
  watches, installs a CoreGraphics event tap, takes only the keys that have a macro and lets every other key through without
  reading it, and sends Typedeck's own shortcuts, text (Unicode), media keys and Caps Lock. It talks to the program through plain
  text lines on its standard input and output. It is off until you choose it, exactly like on Windows (`settings.capture`,
  `POST /api/capture`, the consent in the editor), and the permissions it needs, Accessibility and Input Monitoring, are asked for
  only then. If the program dies the helper sees its input close and exits, which removes the tap; if macOS disables a slow tap the
  helper releases what it held, turns it back on and tells the program. `typedeck doctor` and the editor say which permission is
  missing and where to grant it, and `typedeck install` tells you if the helper is not next to the program. Honest status: built and
  tested on an Apple Silicon Mac (key table, protocol, state machine with synthetic events, permission messages), but no real key has
  been swallowed or injected yet because that needs the permissions granted by hand. Caps Lock reaches the tap as a toggle and
  password fields are hidden by macOS from every tap.
- `make macos-helpers` builds `typedeck-capture` and the popup helper `typedeck-hud` as universal binaries signed ad hoc (no Apple
  developer account, no notarization); the CI builds and self tests them on a macOS runner, and the release puts both in the macOS
  archives. `typedeck-capture --check` and `--selftest` need no permission.
- Key compensation of the board's keyboard (modifier remap and the swapped ISO keys) is not applied to keys Typedeck sends in
  software capture mode, since it belongs to the board.

### Linux
- Software capture on Linux: Typedeck works without the board. The program opens the keyboards in `/dev/input` (every node with all
  the letter keys and no pointer axes), takes each one exclusively (`EVIOCGRAB`) and passes every key it does not take back through a
  virtual keyboard of its own (`/dev/uinput`), with modifiers, auto-repeat, media keys and the LEDs going the other way. It works
  under the compositor, so X11 and Wayland behave the same, and it needs no library and no cgo. It is off until you choose it,
  exactly like on Windows and macOS (`settings.capture`, `POST /api/capture`, the consent in the editor). Keyboards plugged in while
  it runs are picked up (inotify) and an unplugged one releases its held keys. Typedeck's own shortcuts, text and media keys go out
  through the same virtual keyboard; text the layout cannot type is pasted with Ctrl+V sent that way.
- Fail-open: the grab belongs to the file descriptor, so if the program dies, even with `SIGKILL`, the kernel gives the keyboards back
  at once (measured: 2 ms). `SIGTSTP` is ignored while capture runs so Ctrl+Z cannot freeze it. A process frozen but alive (`SIGSTOP`)
  does keep the keyboards until it resumes or is killed; that is documented, not fixed.
- Access: it needs your user in the `input` group and the `uinput` module. The `.deb` and `.rpm` packages now install a udev rule that
  gives `/dev/uinput` to that group, load the module at boot and at install, and nothing adds anybody to the group. `typedeck doctor`
  and the editor (Spanish and English) say which of `/dev/uinput`, the keyboards in `/dev/input` or the clipboard tool is missing and
  how to fix it.
- The evdev to HID usage table has its own tests, as do the ioctl numbers and the per-key decisions; `tests/e2e/linux_capture.py` runs
  the whole thing against uinput virtual keyboards (swallow, order, auto-repeat, gestures, layers, modifiers, injection, hotplug,
  LEDs, signals, latency, idle cost, permission errors). Honest status: tested on a Kali Linux virtual machine, with virtual keyboards
  and end to end with its emulated PS/2 keyboard and a real Xorg with libinput; not tried on a physical keyboard, on a Wayland
  compositor or next to a remapper such as keyd, and macros keep running on the lock screen because Typedeck does not detect it.
- The virtual keyboard now declares keyboard keys 1 to 255 and 0x160 to 0x2BF, so keys such as `KEY_FN` are no longer lost; the button
  ranges stay out because they would make the kernel and udev classify it as a mouse or a joystick. The access to `/dev/input` is checked
  before the virtual keyboard is created, so a failing start no longer leaves a new virtual keyboard every few seconds. A keyboard that
  cannot be grabbed (`EBUSY`) is not counted as captured and shows up in `typedeck doctor` and as a warning in the editor.

### Added
- Software capture on Windows: Typedeck works without the board. A global keyboard hook takes the keys that have a macro and lets every
  other key through without reading it, and gestures, layers, actions, the editor and the key assistant work as with the board. It is
  off until you choose it: the editor offers **Use without a board** when no board shows up, asks for consent with a plain statement of
  what it does and does not do, and Settings has the switch to go back. The new setting is `settings.capture` (`board` or `software`,
  default `board`; it is separate from `settings.input`, which only decides how typed output is sent) and the endpoint is
  `POST /api/capture`; importing a configuration cannot turn it on. If the program is killed the hook goes with it and every key types
  again. `typedeck doctor` checks the hook, the session and whether it runs elevated.
- `internal/capture`: the interface the engine, the server and `main` depend on instead of the board, the hook state machine, the
  scancode and HID usage tables and the Windows backend. Porting software capture to another system means implementing `Backend`.
- Firmware 15: `HOLD <usage>` and `RELEASE [usage]` keep a key down for longer than `KEY` allows (8 s deadline, re-armed by each `HOLD`, released when
  the heartbeat stops), and `HELD` lists what is held. Re-flash with `scripts/flash.sh`; nothing else changes.
- Every release attaches the compiled firmware (`typedeck-firmware-<number>.hex`, with its checksum and attestation), and
  `docs/HARDWARE.md` explains how to flash it with `arduino-cli` on Windows, Linux and macOS, with no Mac and nothing to compile.

## 0.8.2 - 2026-10-03

### Fixed
- A layer key (Caps Lock) pressed on its own, whether tapped, held or double tapped, types its key again: Caps Lock toggles. Pressed with another
  key it no longer does, and the other key runs its macro from the layer. macOS ignores a Caps Lock press as short as the board's normal tap, so
  the firmware (now 14) takes an optional hold time in `KEY <mods> <usage> [ms]` and Caps Lock is sent held for 150 ms. Re-flash the board with
  `scripts/flash.sh` for it; with firmware 13 everything else works and Caps Lock alone still toggles on Windows and Linux.
- Key names were cut at the bottom on small windows. The icon shrinks or goes away first, and when even the name does not fit it is left out
  (the tooltip still shows it).

### Changed
- Shorter help texts in the action forms and the key panel.

## 0.8.1 - 2026-10-03

### Fixed
- A layer key (Caps Lock, for example) is now a true modifier: the layer turns on the instant the key goes down, with no hold time, and turns
  off when it is released, so Caps Lock + W is as immediate as Cmd + C. It works from the Tap or the Hold tab. Pressed alone and short it does
  nothing, unless the key has its own tap action, which then runs. A repeated key-down from the keyboard can no longer strand the layer.
- Names on the keys were cut ("Google Chrome", "Downloads", "Pomodoro"): the text now shrinks to fit the key and the icon makes room when the
  name takes two lines. Layer actions show the layer's name instead of the word "layer".
- The key detection assistant took an ISO keyboard whose Ç key sends 0x31 for ANSI unless you also pressed the < > key. It now treats that key as
  the ISO one, and when both layouts fit it asks which one you have (tall Enter or flat) instead of choosing for you.
- A key that comes from All layers showed an empty "No action" panel in a layer; it now shows what it does.

## 0.8.0 - 2026-10-03

### Fixed
- Holding a key that turns on a layer (Caps Lock, for example) and pressing another key at once now works: the layer switches the moment the
  second key goes down instead of after the hold time, and the keys of that layer are already captured, so Caps Lock + W no longer types a W.
  A key captured in the held layer that has no action there is typed normally.
- A "next layer" action on a key that only exists on one layer worked once and then vanished with the layer. The editor now warns about it and
  moves the key to All layers with one click.
- Holding a layer key no longer pops up the layer notice on every press; only the layer bar and the board show the change.

### Added
- Layer actions can toggle: one press goes to a chosen layer and the next one returns to where you were.
- Every action type has its own form: only the options that make sense for it (the double-press confirmation for risky ones, a test button
  where a test is safe, a countdown for actions that type, the shortcut examples of your operating system, a description of each mode).

## 0.7.1 - 2026-10-03

### Fixed
- Dragging a macro to another key uses pointer events instead of the browser's drag and drop, which did not start on every browser.
- The key detection assistant noted the ISO key next to Enter (Ç) only when the keyboard sent it as 0x32; keyboards that send 0x31 now show it as seen.

### Changed
- While the key detection assistant or "Pick the key I press" is on, every key is captured: the keyboard types nothing into the computer, so no
  stray press reaches an application. Typing in a field of the editor still works.
- "Follow my keyboard" is now "Pick the key I press" and explains itself under the switch.

## 0.7.0 - 2026-10-03

### Added
- Drag a macro from one key to another in the editor: onto an empty key it moves, onto a key with a macro the two swap, and holding Alt (Option) copies.
- The gallery previews zoom on the keys a pack uses, list its macros under the drawing, and open large when clicked.

### Changed
- The keyboard drawing and the editor chrome cannot be selected as text, and Ctrl+C and Ctrl+V no longer copy and paste a key's macro (the copy
  and paste buttons of the key panel still do).

## 0.6.1 - 2026-10-03

### Fixed
- Linux packages: the udev rule is installed as `70-typedeck.rules`. As `99-` it sorted after `73-seat-late.rules`, so the logged-in user never
  got access to the board and `typedeck doctor` could not open it.
- Spanish PC layout: the euro sign is typed with AltGr+E (AltGr+5 gave a half sign on Ubuntu).
- A port that failed the board handshake is tried again after 5 seconds instead of 30, so a board that keeps restarting while it looks for the
  keyboard is found.
- `typedeck doctor` shows what is optional (reading the active window on Wayland, software keys) as notes instead of failures.

## 0.6.0 - 2026-10-03

### Added
- Firmware 11: `BOOTLOG` (persistent boot statistics), `REBOOT` and `DARK`; TX/RX LEDs off by default.
- A restart-board button in the "keyboard not seen" notice and in the diagnostics page, and a clearer message about what to do.

- The editor releases key capture while a text field has focus, so typing the letter of a key that has a macro no longer runs it.
- A WebSocket between the editor and the program: events arrive live (the long poll stays as a fallback).
- A popup when the board has not seen the keyboard for 10 seconds, and another when it returns (can be turned off in settings).
- The key that opens the editor focuses the tab that is already open instead of opening another one (Chromium browsers and Safari on
  macOS, Hyprland, Sway and X11 on Linux, any window titled Typedeck on Windows).
- Condition actions (front app, layer, time, system, OBS live or recording, clipboard) with an otherwise branch; sequences of up to 100 steps.
- A recorder that turns typed text and shortcuts into sequence steps, with the pauses as editable wait steps, and a duplicate-step button.
- Export a layer or all macros to a file, and import one with a review that lists its commands and web requests.
- Search in the key sheet, and every macro key in the command palette.
- Every key press is shown in the editor, not only the keys with a macro (firmware 12, `KEYS 0|1`, sent only while an editor is open).
- An optional typing history, off by default: key, time and duration of each press, kept in `keystrokes.jsonl` in the configuration folder
  (mode 0600, capped at 4 MB, nothing leaves the computer), with its own History page in the menu: a switch, totals, most used keys, the latest presses (live, filterable) and a delete-all button.

- The typing history deletes the oldest entries on its own (1, 7, 30, 90 or 365 days, 30 by default), has its own page with what you type shown live as text, and
  a new action turns it on or off from a key.
- Community files for GitHub (security policy, code of conduct, issue and pull request templates, Dependabot, CodeQL), examples, screenshots,
  a macro guide, an FAQ and performance notes, and CI jobs for the editor self test, the firmware build and the generated files.

### Fixed
- The key that opens the editor only focuses windows of a browser, so a folder or a terminal that happens to be called Typedeck is left alone.

### Changed
- English is the default language of the program and the editor; a language already chosen is kept. Errors, logs, the doctor and help output,
  the tests and the diagnostic fields of the serial protocol (firmware 13) are in English too.
- The macOS service runs at interactive instead of background priority: opening the editor from its key takes about 150 ms instead of
  over 500, and every action that starts a program is faster.

### Removed
- The firmware's automatic keyboard power cycles: the shield's VBUS switch does not cut the keyboard, so they did nothing.

## 0.5.0 - 2026-10-02

### Added
- Windows 10 and 11: native COM port, active window, keys, clipboard, Start menu applications, a scheduled task to start with the
  session and its own popup window, tested on a real Windows 11 with the board.
- A Spanish layout for Windows, where `Alt Gr+4` is a dead key, next to the Linux one.
- Firmware 10: a `BUS` command with the USB line state, and recovery of the keyboard after a power cut by restarting through the
  bootloader (it can take 20 to 40 seconds); retries a failed shield initialisation instead of stopping.
- Hardware notes on power and KVM switches, troubleshooting, contributing guide, architecture notes and a generated compatibility
  table.
- Continuous integration for Linux, macOS and Windows, and release builds for six targets.

### Changed
- The Discord pack drops the upload shortcut, which did not answer in the real application.
- Closing an application matches its window title with WM_CLOSE, so Store applications close too.
- New per-application rules are evaluated against the window that is already in front.

## 0.4.0 - 2026-09-11

### Added
- Linux (X11 and Wayland): serial port discovery, applications from `.desktop` files, the focused window on X11, Sway and Hyprland,
  software keys with `xdotool` or `wtype`, clipboard, sleep, lock, notifications and a systemd user service
  (`typedeck install`).
- `TYPEDECK_PORT` to force the serial port on any system.
- A Spanish layout for Linux (Alt Gr), per-OS pack variants (Cmd becomes Ctrl, Zoom has its own) and packs that only make sense on
  macOS are hidden elsewhere.
- Tests on Linux with a simulated board and with a virtual X11, and a udev rule so the user can open the board.

## 0.3.0 - 2026-08-30

### Added
- OBS Studio control over its WebSocket server: scenes (by name or by number), next and previous scene, streaming, recording, mute
  for a source, replay buffer, virtual camera and studio mode. A settings section tests the connection.
- The OBS packs use it instead of hotkeys, so there is nothing to assign inside OBS.

### Changed
- Configuration files are written with mode 0600 and the editor export leaves the OBS password empty.

## 0.2.0 - 2026-08-23

### Added
- The editor: the keyboard drawn from its real geometry, a key editor with tap, hold and double tap, the gallery, activity and a
  printable key sheet, diagnostics, compatibility, settings, a command palette, undo and redo, and English and Spanish.
- A self test for the editor and end-to-end tests against the real board on a Mac.
- Installation as a macOS login service.

## 0.1.0 - 2026-08-03

### Added
- Firmware that forwards a USB keyboard through the Leonardo and captures the keys that have a macro, failing open when the program
  stops sending heartbeats.
- The Go program: serial link to the board, gesture engine with layers and per-application layers, actions, floating popup, key
  layouts from 100 to 60 percent, keyboard identification, configuration with backups and migration, the gallery packs and the
  compatibility checks, behind a local API.

