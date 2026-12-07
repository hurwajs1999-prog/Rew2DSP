use rew2dsp_core::ClearMethod;

/// Thin abstraction over the OS input APIs. It exists so the automation plan
/// can be tested with a mock backend on any platform.
pub trait InputBackend: Send {
    fn move_to(&mut self, x: i32, y: i32, duration_ms: u32) -> Result<(), String>;
    fn click(&mut self) -> Result<(), String>;
    fn clear(&mut self, method: ClearMethod) -> Result<(), String>;
    fn write(&mut self, text: &str) -> Result<(), String>;
    fn press_enter(&mut self) -> Result<(), String>;
    fn press_tab(&mut self) -> Result<(), String>;
    fn position(&mut self) -> Result<(i32, i32), String>;
    fn screen_size(&mut self) -> Result<(i32, i32), String>;
    fn beep(&mut self, freq: u32, duration_ms: u32) -> Result<(), String>;
}

#[derive(Debug, Clone, Default)]
pub struct MockBackend {
    pub actions: Vec<String>,
    pub cursor: (i32, i32),
    pub screen: (i32, i32),
}

impl MockBackend {
    pub fn new() -> Self {
        Self {
            actions: Vec::new(),
            cursor: (960, 540),
            screen: (1920, 1080),
        }
    }

    pub fn with_cursor(mut self, x: i32, y: i32) -> Self {
        self.cursor = (x, y);
        self
    }
}

impl InputBackend for MockBackend {
    fn move_to(&mut self, x: i32, y: i32, duration_ms: u32) -> Result<(), String> {
        self.actions.push(format!("move:{x},{y}:{duration_ms}"));
        self.cursor = (x, y);
        Ok(())
    }

    fn click(&mut self) -> Result<(), String> {
        self.actions.push("click".to_string());
        Ok(())
    }

    fn clear(&mut self, method: ClearMethod) -> Result<(), String> {
        self.actions.push(format!("clear:{method:?}"));
        Ok(())
    }

    fn write(&mut self, text: &str) -> Result<(), String> {
        self.actions.push(format!("write:{text}"));
        Ok(())
    }

    fn press_enter(&mut self) -> Result<(), String> {
        self.actions.push("enter".to_string());
        Ok(())
    }

    fn press_tab(&mut self) -> Result<(), String> {
        self.actions.push("tab".to_string());
        Ok(())
    }

    fn position(&mut self) -> Result<(i32, i32), String> {
        Ok(self.cursor)
    }

    fn screen_size(&mut self) -> Result<(i32, i32), String> {
        Ok(self.screen)
    }

    fn beep(&mut self, freq: u32, duration_ms: u32) -> Result<(), String> {
        self.actions.push(format!("beep:{freq}:{duration_ms}"));
        Ok(())
    }
}
