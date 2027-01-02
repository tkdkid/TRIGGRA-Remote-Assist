# TRIGGRA Remote Assist 0.1.02 | Microsoft Store private pilot

Windows x64, Windows 10 2004 (19041) or later. The underlying RustDesk 1.5.5 engine is unchanged. Store package version 1.0.2.0 maps to the Remote Assist pilot label 0.1.02. Source: https://github.com/tkdkid/TRIGGRA-Remote-Assist/tree/triggra-store-0.1.02 (AGPL-3.0; retain upstream notices). Privacy: https://github.com/tkdkid/TRIGGRA-Remote-Assist/blob/triggra-pilot-0.1.00/PRIVACY.md. Support: triggra.support@gmail.com.

## Scope
This is an experimental attended, user-mode desktop package, independent of the TRIGGRA streaming application and the standalone Remote Assist builds. The new Partner Centre product (9NS2KT50SZQ9) has a separate package identity, executable and local app name. Standard RustDesk should nevertheless be closed for initial tests until coexistence has been demonstrated. Do not install over ordinary RustDesk or the standalone pilot. No changes to the existing TRIGGRA application, credentials or software distribution channels are needed.

The Store build uses the standard Remote Assist patch and the additional checked Store profile. It omits driver packages, the elevated helper and standalone installer. Native self-installation, service/elevation, virtual display drivers, remote printing and self-update are disabled or guarded. It requests only the packaged classic-app runFullTrust capability (standard desktop user privilege; not administrator elevation). Store installation and updates are managed by Microsoft. The profile forces incoming click approval and no automatic inactivity disconnect; verify these settings and rejection behaviour during runtime testing. Remote terminal, camera, tunnel, privacy mode, remote restart, block input and remote configuration changes are outside this attended pilot. No modifications to authentication cryptography, networking protocol, P2P or relay negotiation.

## Build and signing
The Store-only workflow builds Windows x64 from this branch and packages the unpacked Flutter application, not the standalone installer. The Microsoft Store submission MSIX is unsigned, structurally checked by MakeAppx and accompanied by SHA-256. It must not be installed by weakening security or distributed as a public release. The unsigned CI artifact in the public source repo is a short-lived submission input, not a signed installer or release. No release or update metadata publication, signing secrets, private key, or paid signing service is used.

Before certification: verify uploaded package identity, private audience selected, only explicitly approved individual testers in a new group, zero price, no future public release date. Use the published Remote Assist privacy policy and accurate description of the limitations. Do not submit if any certification declarations or legal acceptance are unresolved.

## Acceptance testing (not yet performed)
- Store install/launch/uninstall/update, Windows security enabled, verify Store package signature and correct identity, existing TRIGGRA unaffected.
- Effective security settings: manual accept/reject every incoming connection, disconnect, no unattended password or elevated service.
- Windows to Windows, Windows to Mac, Mac to Windows; keyboard, mouse, audio, clipboard/file transfer where enabled, monitor selection and fit, minimise/restore.
- Normal desktop capture and input, especially elevated prompts: do not claim control of UAC/secure desktop or login screen. The local user must handle any elevation prompt.
- Two different networks, record direct/relay status, sustained session >4 hours, interruption and reconnect with fresh approval.
- Confirm prohibited commands and driver installation do not run. Verify no independent updater, background system service, or interference with unrelated apps. Validate close and stop behaviour.
- Intel Mac and Mac-to-Mac are separate test items. No Mac builds are requested here.
