"""Apply Store-only constraints after the standard attended-support patch.
Fails closed if any upstream source anchor changes. Never run for the EXE/MSI or macOS builds.
"""
from pathlib import Path

def replace(path, old, new):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"Expected exactly one source anchor in {path}: {old[:100]}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8", newline="\n")

p = Path("src/common.rs")
s = p.read_text(encoding="utf-8")
a = s.index("pub fn load_custom_client() {")
b = s.index("\nfn read_custom_client_advanced_settings(", a)
s = s[:a] + '''pub fn load_custom_client() {
    // Store-specific local identity: do not load ordinary RustDesk preferences.
    // The signed custom-client parser below remains unchanged.
    *config::APP_NAME.write().unwrap() = "TriggraRemoteAssistStore".to_owned();
    config::HARD_SETTINGS.write().unwrap()
        .insert("disable-installation".to_owned(), "Y".to_owned());
    {
        let mut settings = config::OVERWRITE_SETTINGS.write().unwrap();
        for (key, value) in [
            ("approve-mode", "click"),
            ("allow-auto-disconnect", "N"),
            ("allow-logon-screen-password", "N"),
            ("enable-privacy-mode", "N"),
            ("enable-remote-printer", "N"),
            ("enable-terminal", "N"),
            ("enable-camera", "N"),
            ("enable-tunnel", "N"),
            ("enable-remote-restart", "N"),
            ("enable-block-input", "N"),
            ("allow-remote-config-modification", "N"),
            ("enable-perm-change-in-accept-window", "N"),
        ] {
            settings.insert(key.to_owned(), value.to_owned());
        }
    }
    {
        let mut local = config::OVERWRITE_LOCAL_SETTINGS.write().unwrap();
        for (key, value) in [
            ("enable-check-update", "N"),
            ("allow-auto-update", "N"),
            ("pre-elevate-service", "N"),
        ] {
            local.insert(key.to_owned(), value.to_owned());
        }
    }
    {
        let mut builtins = config::BUILTIN_SETTINGS.write().unwrap();
        for key in [
            "hide-remote-printer-settings",
            "hide-view-camera-menu",
            "hide-terminal-menu",
            "hide-tcp-tunneling-menu",
            "hide-toolbar-view-camera",
            "hide-toolbar-terminal",
            "hide-toolbar-tcp-tunneling",
            "hide-toolbar-switch-sides",
            "disable-change-permanent-password",
        ] {
            builtins.insert(key.to_owned(), "Y".to_owned());
        }
    }
}
''' + s[b:]
p.write_text(s, encoding="utf-8", newline="\n")

# Ensure the FFI's separate DLL initialization also applies this restricted
# profile. No custom configuration is accepted by this Store edition.
replace("src/flutter_ffi.rs", """    if custom_client_config.is_empty() {
        crate::load_custom_client();
    } else {
        crate::read_custom_client(custom_client_config);
    }""", """    let _ = custom_client_config;
    crate::load_custom_client();""")

replace("src/core_main.rs", """    // Before global_init: with drm its is_x11()""", """    // Store package is an attended standard-user application, not an installer.
    if std::env::args().skip(1).any(|arg| {
        [
            "--install", "--silent-install", "--uninstall", "--update",
            "--after-install", "--before-uninstall", "--install-service",
            "--uninstall-service", "--service", "--elevate", "--run-as-system",
            "--quick_support", "--portable-service", "--install-idd",
            "--uninstall-amyuni-idd", "--install-remote-printer",
            "--uninstall-remote-printer", "--uninstall-cert",
            "--import-config", "--password", "--set-id", "--terminal-admin",
        ].contains(&arg.as_str()) || arg.starts_with("--portable-service-shmem-name=")
    }) {
        eprintln!("This command is not supported by the attended Store edition.");
        return None;
    }
    // Before global_init: with drm its is_x11()""")
# Do not start the portable elevated helper even if the executable is renamed
# or launched elevated by the OS. The standard user-mode server remains.
replace("src/core_main.rs", """        _is_quick_support |= !crate::platform::is_installed()
            && args.is_empty()
            && (is_quick_support_exe(&arg_exe)
                || config::LocalConfig::get_option("pre-elevate-service") == "Y"
                || (!click_setup && crate::platform::is_elevated(None).unwrap_or(false)));""", """        _is_quick_support = false;""")

# Guard local elevated and installation entry points as well as CLI.
for sig, result in [
    ("pub fn start_os_service() {", "return;"),
    ("pub fn try_kill_broker() {", "return;"),
    ("pub fn try_remove_temp_update_files() {", "return;"),
    ("pub fn elevate_or_run_as_system(is_setup: bool, is_elevate: bool, is_run_as_system: bool) {", "return;"),
    ("pub fn install_service() -> bool {", "return false;"),
    ("pub fn uninstall_service(show_new_window: bool, _: bool) -> bool {", "return false;"),
    ("pub fn install_me(options: &str, path: String, silent: bool, debug: bool) -> ResultType<()> {", 'bail!("Installation is managed by Microsoft Store.");'),
    ("pub fn update_me(debug: bool) -> ResultType<()> {", 'bail!("Updates are managed by Microsoft Store.");'),
    ("pub fn uninstall_me(kill_self: bool) -> ResultType<()> {", 'bail!("Uninstallation is managed by Microsoft Store.");'),
]:
    replace("src/platform/windows.rs", sig, sig + "\n    " + result)
# Expose no virtual display support; prevent any top-level driver requests.
for sig, result in [
    ("pub fn is_virtual_display_supported() -> bool {", "return false;"),
    ("pub fn plug_in_headless() -> ResultType<()> {", 'bail!("Virtual display drivers are not supported in the Store edition.");'),
    ("pub fn plug_in_monitor(idx: u32, modes: Vec<virtual_display::MonitorMode>) -> ResultType<()> {", 'bail!("Virtual display drivers are not supported in the Store edition.");'),
    ("pub fn plug_in_peer_request(modes: Vec<Vec<virtual_display::MonitorMode>>) -> ResultType<Vec<u32>> {", 'bail!("Virtual display drivers are not supported in the Store edition.");'),
    ("pub fn plug_out_monitor(index: i32, force_all: bool, force_one: bool) -> ResultType<()> {", 'bail!("Virtual display drivers are not supported in the Store edition.");'),
]:
    # The headless or plug-out functions may also exist in nested modules.
    # Replace only the unindented top-level declaration.
    replace("src/virtual_display_manager.rs", "\n"+sig, "\n"+sig+"\n    "+result)

for sig, result in [
    ("pub fn cm_can_elevate() -> SyncReturn<bool> {", "return SyncReturn(false);"),
    ("pub fn cm_elevate_portable(conn_id: i32) {", "return;"),
    ("pub fn session_elevate_direct(session_id: SessionID) {", "return;"),
    ("pub fn session_elevate_with_logon(session_id: SessionID, username: String, password: String) {", "return;"),
    ("pub fn main_update_me() -> SyncReturn<bool> {", "return SyncReturn(false);"),
    ("pub fn main_goto_install() -> SyncReturn<bool> {", "return SyncReturn(false);"),
    ("pub fn install_install_me(options: String, path: String) {", "return;"),
    ("pub fn main_set_common(_key: String, _value: String) {", 'if ["install-printer", "download-new-version", "update-me"].contains(&_key.as_str()) { return; }'),
]:
    replace("src/flutter_ffi.rs", sig, sig+"\n    "+result)

# Stop printer support advertising; the payload contains no printer driver.
replace("src/flutter_ffi.rs", 'return crate::platform::is_win_10_or_greater().to_string();', 'return false.to_string();')
# No printer service startup or background printer setup.
replace("src/server.rs", """    #[cfg(all(target_os = "windows", feature = "flutter"))]
    {
        match printer_service::init(&crate::get_app_name()) {
            Ok(()) => {
                log::info!("printer service initialized");
                server.add_service(Box::new(printer_service::new(
                    printer_service::NAME.to_owned(),
                )));
            }
            Err(e) => {
                log::error!("printer service init failed: {}", e);
            }
        }
    }""", "    // Store pilot does not initialise remote printing.")
print("Store-only attended profile and privileged-operation guards applied.")
