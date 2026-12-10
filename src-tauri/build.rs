fn main() {
    // tauri-build embeds icons/icon.ico into the Windows exe resource. Its own
    // change detection does not cover the icon files, so a regenerated icon
    // would otherwise keep the old resource until a clean build.
    println!("cargo:rerun-if-changed=icons/icon.ico");
    println!("cargo:rerun-if-changed=icons/icon.png");
    tauri_build::build()
}
