# Soundpane

A small volume mixer for Windows 10 and 11. Set the volume of every app and every output from one panel, and choose which speakers each app plays on.

### [Download Soundpane 0.3.0](https://github.com/Rez-M0/soundpane/raw/main/dist/Soundpane.exe)

For Windows 10 and 11, 64-bit. Free, no installer.

> **Windows will probably warn you the first time.** Soundpane is not signed with a code-signing certificate, such as one from Microsoft's Azure signing service, so Windows doesn't recognize it. [Here is how to allow it](#allow-soundpane-to-run).

<img src="docs/full.png" width="360" alt="The full panel, with outputs on top and apps below">

Folded, it shrinks to one bar for your default output:

<img src="docs/folded.png" width="280" alt="The folded bar, with name, volume and mute">

## Features

- Volume and mute for each output and each app
- Pick the output an app plays on
- **Follow windows:** move an app to another screen and its sound moves to that screen's speakers
- Folds into a small bar
- Can stay on top, or stay in the top right corner
- Closes to the tray
- Dark, light, or the same as Windows

## Install

1. [Download `Soundpane.exe`](https://github.com/Rez-M0/soundpane/raw/main/dist/Soundpane.exe).
2. Put it in a folder where it can stay, such as `C:\Tools\Soundpane`.
3. Open it. There is no installer.

Windows may block it the first time. The next section shows how to allow it.

## Allow Soundpane to run

Soundpane is not signed, so Windows can't tell who made it and may stop it from opening. You only need to allow it once for each version you download. Do this only if you got the file from this page.

If your browser stops the download first, open its downloads list and choose **Keep**.

### Option 1: when you open it for the first time

1. Double-click `Soundpane.exe`.
2. On the blue **Windows protected your PC** screen, click **More info**.
3. Click **Run anyway**.

### Option 2: in the file's Properties, before you open it

1. Right-click `Soundpane.exe` and choose **Properties**.
2. On the **General** tab, find **Security** at the bottom.
3. Tick **Unblock**, then click **OK**.
4. Open `Soundpane.exe`.

If there is no **Unblock** box, the file is not blocked and you can just open it.

### If it still won't open

- **Smart App Control** on Windows 11 can block unsigned apps without offering **Run anyway**. Soundpane may not run on a PC where it is turned on.
- On a work or school PC, your IT department may block unsigned apps.

### Check that you have the right file

Run this in PowerShell, in the folder with the file:

```powershell
Get-FileHash .\Soundpane.exe
```

For version 0.3.0 the result should be:

```
EF4E84B197EF6FB60CCE16BC6F9735114E24724B40C1BA8102FFD56770F9DB8B
```

## Good to know

- **Fold and unfold:** use the arrows button, or double-click the title bar or the folded bar.
- **Start with Windows** adds an entry named `Soundpane` under `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`. Turning it off removes the entry. If you move the .exe, turn it on again from the new place.
- **Settings** are in `%APPDATA%\Soundpane\settings.txt`.

To remove Soundpane, turn off "Start with Windows", quit it, then delete the .exe and the settings folder.

## About the source

The source code of version 0.2.1 is not in this repository, because it has been lost. Version 0.3.0 adds folding on top of the finished 0.2.1 program. The repository has everything needed to rebuild 0.3.0 from it:

| Path | What it is |
|---|---|
| `base/Soundpane-0.2.1.exe` | The program that 0.3.0 is built from |
| `src/compact.c` | The folding feature |
| `src/build.py` | Adds the feature to 0.2.1 |
| `src/check.py` | Checks that Windows will accept the result |

To build it on Linux (Ubuntu or Debian):

```
sudo apt install g++-mingw-w64-x86-64-win32 python3-pefile
cd src && python3 build.py
```

## License

[MIT](LICENSE)
