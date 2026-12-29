#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]
use std::{net::{TcpListener, TcpStream}, os::windows::process::CommandExt, process::{Child, Command, Stdio}, sync::Mutex, thread, time::Duration};
use tauri::{Manager, WebviewUrl, WebviewWindowBuilder};
struct Engine(Mutex<Child>);
impl Drop for Engine { fn drop(&mut self) { if let Ok(child) = self.0.get_mut() { let _ = child.kill(); let _ = child.wait(); } } }
fn main() {
    let app = tauri::Builder::default().setup(|app| {
        let listener = TcpListener::bind("127.0.0.1:0")?;
        let port = listener.local_addr()?.port();
        drop(listener);
        let executable = app.path().resource_dir()?.join("engine").join("pic2sheet.exe");
        let mut child = Command::new(executable).args(["serve", "--port", &port.to_string()])
            .creation_flags(0x08000000).stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null()).spawn()?;
        let mut ready = false;
        for _ in 0..150 {
            if child.try_wait()?.is_some() { break; }
            if TcpStream::connect(("127.0.0.1", port)).is_ok() { ready = true; break; }
            thread::sleep(Duration::from_millis(100));
        }
        if !ready { let _ = child.kill(); let _ = child.wait(); return Err("本地识别服务启动失败".into()); }
        app.manage(Engine(Mutex::new(child)));
        let url = format!("http://127.0.0.1:{port}/").parse()?;
        WebviewWindowBuilder::new(app, "main", WebviewUrl::External(url))
            .title("Pic2Sheet").inner_size(1260.0, 860.0).min_inner_size(1010.0, 640.0)
            .disable_drag_drop_handler().build()?;
        Ok(())
    }).build(tauri::generate_context!()).expect("Pic2Sheet 无法启动本地服务，请重新安装或查看安全软件提示");
    app.run(|handle, event| { if let tauri::RunEvent::Exit = event { if let Some(engine) = handle.try_state::<Engine>() { if let Ok(mut child) = engine.0.lock() { let _ = child.kill(); let _ = child.wait(); } } } });
}
