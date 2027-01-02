# TRIGGRA Remote Assist native development handoff v0.1.00

Upstream baseline: RustDesk 1.5.5, tag 1.5.5, commit displayed by GitHub c8fcee5. Official Windows x64 EXE was downloaded and Authenticode signature validated (Purslane). Its local SHA256 is 24102101FEBD3CECD44A31B015C36221BB21BD5369A580435252B43353888CD9. The official EXE is not this custom build.

## Source changes
The patch applies to the release source archive and changes 5 files. It was applied and reverse-checked locally, and native option strings and the retained signed custom configuration verification were checked. No compiler or cross-platform tests have run.
- src/common.rs: desktop defaults for click approval, no inactivity disconnect and no login-screen password exception; preserves user-entered settings and upstream checks.
- flutter/lib/desktop/pages/desktop_home_page.dart: distinct TRIGGRA branding with upstream attribution.
- flutter/lib/common.dart and flutter/lib/main.dart: visible window/application titles.
- flutter/windows/runner/Runner.rc: Windows descriptive metadata.
- No changes to authentication, encryption, P2P negotiation, relaying or protocol transport.

This development revision retains the upstream internal application identity, macOS bundle ID, filenames, and config paths. Test on a clean machine or profile only; it is not suitable for coexistence with a regular RustDesk installation. Verify approval settings before each pilot session, especially where earlier settings may be present. A complete branded distribution needs a separate internal identity, clean build, signing, notarisation, and testing.

## Build environment
A GitHub source archive does not include the hbb_common git submodule. The desktop build needs the actual Git clone with recursive submodules, Rust tooling, Flutter, C/C++ build dependencies, vcpkg, and platform-specific tooling. The local sandbox cannot resolve GitHub through Git; no native compiler was available.

Use a new dedicated fork/branch, not the upstream or existing TRIGGRA project:
  git clone --recurse-submodules --branch 1.5.5 https://github.com/rustdesk/rustdesk.git
  cd rustdesk
  git rev-parse --short HEAD
  git apply --check /path/to/TRIGGRA-Remote-Assist-native.patch
  git apply /path/to/TRIGGRA-Remote-Assist-native.patch

The included two desktop workflow files are an untested adaptation of the pinned upstream Flutter build. They are stored under .github/workflows in the fork. The build applies the checked-in patch after each platform checkout, so the platform artifacts incorporate the published modifications. The manual pilot workflow uses Windows x64 and optional macOS x64/arm64, uploads CI artifacts, and removes upstream release publication steps. Do not inherit signing secrets. Review runner and billing settings before dispatch. The unsigned CI builds should be used only for development verification; sign and notarise before public distribution. The upstream workflow files must remain available for bridge and helper builds.

## Pilot acceptance
1. Test on a clean system and confirm visible TRIGGRA branding and manual click approval. Set Security > Automatically close incoming sessions on user inactivity to off; verify the effective setting, not merely the default.
2. Use RustDesk public rendezvous and relay infrastructure initially only subject to provider policies. P2P is preferred and relay fallback is normal. No paid server was provisioned.
3. Test Windows x64 across two separate networks, including approved and rejected sessions, explicit disconnect, and at least one 4-hour active and idle session.
4. Verify audio with OBS / DJ software, clipboard, file transfer and mouse/keyboard.
5. Repeat on Intel and Apple Silicon macOS with appropriate user-granted OS permissions.
6. Test dedicated app identity, signed installation, update/uninstall, and verify security before wider release.

## macOS installation and packaging (0.1.01 and later)

[Read the macOS installation and permissions guide](TRIGGRA-macOS-Installation.txt). This guide applies to Intel (x86_64) and Apple Silicon (arm64). It includes the Device Control & Data Access permission confirmed to resolve incoming Windows-to-Mac mouse and keyboard control in the Apple Silicon 0.1.01 pilot.

Both macOS matrix targets embed the same `macOS Installation Guide.txt` in the DMG, and the packaging job checks it against the repository guide before upload or signing. Keep the guide in the final image during any separate local signing operation: after staging the app and Applications link, copy `TRIGGRA-macOS-Installation.txt` into the DMG staging directory with the exact filename `macOS Installation Guide.txt`. After creating the final DMG, run:

```bash
bash .github/scripts/verify-macos-dmg-guide.sh "/path/to/final.dmg" TRIGGRA-macOS-Installation.txt
```

Perform that verification before signing/notarising and again on the final stapled image. Do not alter a previously signed DMG to insert the guide: any revised image must be signed, notarised, stapled and verified again. Keep signed pilot downloads private; do not pass signing secrets to the public fork or enable public release/update publishing.

The owner confirmed bidirectional control between Windows and the signed Apple Silicon 0.1.01 Mac pilot on 2 January 2027 after authorising Device Control & Data Access. Intel runtime and other cross-platform/network combinations remain pending. No existing TRIGGRA Kick/Twitch packaging or settings are involved.

## macOS pilot 0.1.02

The 0.1.02 macOS pilot is a packaging and instruction update to the tested 0.1.01 pilot. Both Intel and Apple Silicon build inputs include the installation guide and check it inside each DMG. The upstream RustDesk engine remains 1.5.5; 0.1.02 is the Remote Assist pilot version label used for CI artifacts and the final signed Mac bundle.

The `triggra-pilot-0.1.02` branch supports a Mac-only run (shared build input `build-windows: false`). The separate Mac pilot workflow builds both architectures without using signing secrets, creating a public release, or publishing update metadata. Windows development remains separate; the shared manual workflow retains its Windows build option and labels 0.1.02 artifacts when used on this branch.

Use the existing locally secured Developer ID Application signing and notarisation process to produce the final 0.1.02 DMGs. Keep the installation guide in the staged image and verify it after stapling. Do not re-use the old 0.1.01 archive digests or overwrite its signed pilot installers. Re-test Mac-to-Windows and Windows-to-Mac after the new installation. Intel runtime and Mac-to-Mac testing remain outstanding.

## Licence
Retain the AGPL-3.0 licence and all upstream copyright notices; provide corresponding source for any modified distributed binaries as required by the licence. The patch is intended as an AGPL-3.0 modification; no third-party signing keys or paid custom-client generator features are used.

