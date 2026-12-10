# DSP simulator

A local HTML page that mimics the DSP band grid. It is a safe target for
end-to-end automation tests without touching a real DSP editor.

## Usage

1. Open `index.html` in Edge/Chrome on Windows (or any browser).
2. Set the number of bands and the TAB order to match the test.
3. Use Rew2DSP's mouse calibration on the `Fc`, `Q`, `Gain` fields of band 1 and
   on the `Fc` field of the last band.
4. Run the automation.
5. Click **Export values** to inspect what was written.

The page is completely local and makes no network requests. It is not part of
the application bundle.
