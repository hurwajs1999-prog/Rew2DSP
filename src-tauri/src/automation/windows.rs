use crate::automation::input::InputBackend;
use rew2dsp_core::ClearMethod;
use std::ffi::OsStr;
use std::os::windows::ffi::OsStrExt;
use std::thread;
use std::time::Duration;
use windows::Win32::Foundation::POINT;
use windows::Win32::System::Diagnostics::Debug::Beep;
use windows::Win32::UI::HiDpi::{
    DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2, SetProcessDpiAwarenessContext,
};
use windows::Win32::UI::Input::KeyboardAndMouse::{
    INPUT, INPUT_0, INPUT_KEYBOARD, INPUT_MOUSE, KEYBD_EVENT_FLAGS, KEYBDINPUT, KEYEVENTF_KEYUP,
    KEYEVENTF_UNICODE, MOUSEEVENTF_ABSOLUTE, MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP,
    MOUSEEVENTF_MOVE, MOUSEINPUT, SendInput, VIRTUAL_KEY, VK_BACK, VK_CONTROL, VK_MENU, VK_RETURN,
    VK_SHIFT, VK_TAB, VkKeyScanW,
};
use windows::Win32::UI::Shell::{IsUserAnAdmin, ShellExecuteW};
use windows::Win32::UI::WindowsAndMessaging::{
    GetCursorPos, GetSystemMetrics, SM_CXSCREEN, SM_CYSCREEN, SW_SHOWNORMAL, SetCursorPos,
};
use windows::core::PCWSTR;

pub fn set_dpi_awareness() {
    unsafe {
        let _ = SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
    }
}

pub fn is_admin() -> bool {
    unsafe { IsUserAnAdmin().as_bool() }
}

/// Relaunches the current executable with the `runas` verb. Returns true when a
/// new (elevated) process was started, so the caller should exit.
pub fn relaunch_as_admin() -> bool {
    if is_admin() {
        return false;
    }
    let Ok(exe) = std::env::current_exe() else {
        return false;
    };

    let mut args = std::env::args().skip(1).collect::<Vec<_>>();
    if !args.iter().any(|arg| arg == "--admin-elevated") {
        args.push("--admin-elevated".to_string());
    }

    let params = args
        .iter()
        .map(|arg| quote_wide_arg(arg))
        .collect::<Vec<_>>()
        .join(" ");
    let operation = to_wide("runas");
    let file = to_wide(&exe.to_string_lossy());
    let parameters = to_wide(&params);

    unsafe {
        let result = ShellExecuteW(
            None,
            PCWSTR(operation.as_ptr()),
            PCWSTR(file.as_ptr()),
            PCWSTR(parameters.as_ptr()),
            PCWSTR::null(),
            SW_SHOWNORMAL,
        );
        result.0 as usize > 32
    }
}

fn quote_wide_arg(arg: &str) -> String {
    if arg.contains(' ') && !arg.starts_with('"') {
        format!("\"{arg}\"")
    } else {
        arg.to_string()
    }
}

pub fn to_wide(value: &str) -> Vec<u16> {
    OsStr::new(value)
        .encode_wide()
        .chain(std::iter::once(0))
        .collect()
}

pub struct WindowsBackend;

impl Default for WindowsBackend {
    fn default() -> Self {
        Self::new()
    }
}

impl WindowsBackend {
    pub fn new() -> Self {
        Self
    }

    fn send_key(&self, vk: VIRTUAL_KEY, down: bool) -> Result<(), String> {
        let flags = if down {
            KEYBD_EVENT_FLAGS(0)
        } else {
            KEYEVENTF_KEYUP
        };
        let input = INPUT {
            r#type: INPUT_KEYBOARD,
            Anonymous: INPUT_0 {
                ki: KEYBDINPUT {
                    wVk: vk,
                    wScan: 0,
                    dwFlags: flags,
                    time: 0,
                    dwExtraInfo: 0,
                },
            },
        };
        send_inputs(&[input])
    }

    fn write_char(&self, ch: char) -> Result<(), String> {
        // Prefer the current keyboard layout (VkKeyScanW + shift state). This is
        // what the Python pyautogui implementation effectively did, and it is
        // accepted by Chromium/WebView2, which ignores KEYEVENTF_UNICODE in some
        // text fields. Fall back to Unicode for characters the layout lacks.
        if ch.is_ascii() {
            let scan = unsafe { VkKeyScanW(ch as u16) };
            if scan != -1 {
                let scan = scan as u16;
                let vk = VIRTUAL_KEY(scan & 0xff);
                let state = (scan >> 8) & 0xff;
                let shift = state & 1 != 0;
                let ctrl = state & 2 != 0;
                let alt = state & 4 != 0;

                if shift {
                    self.send_key(VK_SHIFT, true)?;
                }
                if ctrl {
                    self.send_key(VK_CONTROL, true)?;
                }
                if alt {
                    self.send_key(VK_MENU, true)?;
                }
                self.send_key(vk, true)?;
                self.send_key(vk, false)?;
                if alt {
                    self.send_key(VK_MENU, false)?;
                }
                if ctrl {
                    self.send_key(VK_CONTROL, false)?;
                }
                if shift {
                    self.send_key(VK_SHIFT, false)?;
                }
                return Ok(());
            }
        }

        let scan = ch as u32;
        if scan > u16::MAX as u32 {
            return Ok(());
        }
        let down = INPUT {
            r#type: INPUT_KEYBOARD,
            Anonymous: INPUT_0 {
                ki: KEYBDINPUT {
                    wVk: VIRTUAL_KEY(0),
                    wScan: scan as u16,
                    dwFlags: KEYEVENTF_UNICODE,
                    time: 0,
                    dwExtraInfo: 0,
                },
            },
        };
        let up = INPUT {
            r#type: INPUT_KEYBOARD,
            Anonymous: INPUT_0 {
                ki: KEYBDINPUT {
                    wVk: VIRTUAL_KEY(0),
                    wScan: scan as u16,
                    dwFlags: KEYEVENTF_UNICODE | KEYEVENTF_KEYUP,
                    time: 0,
                    dwExtraInfo: 0,
                },
            },
        };
        send_inputs(&[down, up])
    }

    fn sync_pointer(&self, x: i32, y: i32) -> Result<(), String> {
        // SendInput relative clicks can use a stale absolute position on a
        // USB tablet. An explicit absolute move keeps the emulated device state
        // in sync with SetCursorPos, which also helps in VMs.
        let (width, height) = unsafe {
            (
                GetSystemMetrics(SM_CXSCREEN).max(2),
                GetSystemMetrics(SM_CYSCREEN).max(2),
            )
        };
        let nx = ((x.clamp(0, width - 1) as i64 * 65_535) / (width as i64 - 1)) as i32;
        let ny = ((y.clamp(0, height - 1) as i64 * 65_535) / (height as i64 - 1)) as i32;
        let input = INPUT {
            r#type: INPUT_MOUSE,
            Anonymous: INPUT_0 {
                mi: MOUSEINPUT {
                    dx: nx,
                    dy: ny,
                    mouseData: 0,
                    dwFlags: MOUSEEVENTF_MOVE | MOUSEEVENTF_ABSOLUTE,
                    time: 0,
                    dwExtraInfo: 0,
                },
            },
        };
        send_inputs(&[input])
    }

    fn mouse_click(&self, down: bool) -> Result<(), String> {
        let flags = if down {
            MOUSEEVENTF_LEFTDOWN
        } else {
            MOUSEEVENTF_LEFTUP
        };
        let input = INPUT {
            r#type: INPUT_MOUSE,
            Anonymous: INPUT_0 {
                mi: MOUSEINPUT {
                    dx: 0,
                    dy: 0,
                    mouseData: 0,
                    dwFlags: flags,
                    time: 0,
                    dwExtraInfo: 0,
                },
            },
        };
        send_inputs(&[input])
    }
}

impl InputBackend for WindowsBackend {
    fn move_to(&mut self, x: i32, y: i32, duration_ms: u32) -> Result<(), String> {
        let steps = (duration_ms / 10).max(1);
        let (start_x, start_y) = self.position()?;
        for step in 1..=steps {
            let t = step as f64 / steps as f64;
            let current_x = (start_x as f64 + (x - start_x) as f64 * t).round() as i32;
            let current_y = (start_y as f64 + (y - start_y) as f64 * t).round() as i32;
            unsafe {
                SetCursorPos(current_x, current_y).map_err(|error| error.to_string())?;
            }
            thread::sleep(Duration::from_millis(10));
        }
        self.sync_pointer(x, y)
    }

    fn click(&mut self) -> Result<(), String> {
        self.mouse_click(true)?;
        thread::sleep(Duration::from_millis(10));
        self.mouse_click(false)
    }

    fn clear(&mut self, method: ClearMethod) -> Result<(), String> {
        match method {
            ClearMethod::CtrlA => {
                self.send_key(VK_CONTROL, true)?;
                self.send_key(VIRTUAL_KEY(0x41), true)?; // A
                self.send_key(VIRTUAL_KEY(0x41), false)?;
                self.send_key(VK_CONTROL, false)?;
                thread::sleep(Duration::from_millis(40));
                self.send_key(VK_BACK, true)?;
                self.send_key(VK_BACK, false)?;
            }
            ClearMethod::DblClick => {
                self.mouse_click(true)?;
                self.mouse_click(false)?;
                thread::sleep(Duration::from_millis(20));
                self.mouse_click(true)?;
                self.mouse_click(false)?;
            }
            ClearMethod::None => {}
        }
        Ok(())
    }

    fn write(&mut self, text: &str) -> Result<(), String> {
        for ch in text.chars() {
            self.write_char(ch)?;
        }
        Ok(())
    }

    fn press_enter(&mut self) -> Result<(), String> {
        self.send_key(VK_RETURN, true)?;
        self.send_key(VK_RETURN, false)
    }

    fn press_tab(&mut self) -> Result<(), String> {
        self.send_key(VK_TAB, true)?;
        self.send_key(VK_TAB, false)
    }

    fn position(&mut self) -> Result<(i32, i32), String> {
        let mut point = POINT { x: 0, y: 0 };
        unsafe {
            GetCursorPos(&mut point).map_err(|error| error.to_string())?;
        }
        Ok((point.x, point.y))
    }

    fn screen_size(&mut self) -> Result<(i32, i32), String> {
        unsafe { Ok((GetSystemMetrics(SM_CXSCREEN), GetSystemMetrics(SM_CYSCREEN))) }
    }

    fn beep(&mut self, freq: u32, duration_ms: u32) -> Result<(), String> {
        unsafe {
            let _ = Beep(freq, duration_ms);
        }
        Ok(())
    }
}

fn send_inputs(inputs: &[INPUT]) -> Result<(), String> {
    let sent = unsafe { SendInput(inputs, std::mem::size_of::<INPUT>() as i32) };
    if sent as usize != inputs.len() {
        return Err("SendInput was blocked or failed".to_string());
    }
    Ok(())
}
