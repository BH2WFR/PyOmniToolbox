# PyOmniToolbox

[中文版](./README_zh.md) · [Quick start](#quick-start) · [Script list](#script-list)

PyOmniToolbox is a collection of everyday tools for Windows, macOS and Linux. Use it to edit PDFs, organize files in batches, download videos and troubleshoot system problems. Browse tools by category in the graphical launcher or run them by name in a terminal.

**PyOmniToolbox is licensed under version 3 of the [GNU Affero General Public License](./LICENSE) (AGPL-3.0-only).**

**Highlights** (key features in bold, see the [full script list](#script-list))

> - **Windows**
>   - **One-click Windows event log cleaner**
>   - **Android USB tethering history cleaner** that stops Windows from assigning a new connection number each time you enable tethering
>   - Windows service restart tool that can force a restart of `Windows Audio` if Remote Desktop (RDP) audio redirection fails
>   - **Recycle Bin cleaner** that forcibly removes stubborn items, including 0 KB files and folders left by OneDrive
>   - **Batch firewall rule manager** for blocking network access by `.exe` and `.com` files in a folder and its subfolders
>   - File association manager for adding or removing Open With entries by file extension
>   - Python file association tool that creates a `.cmd` launcher so a script can open selected file types
>   - Registry-based keyboard mapping editor
>   - **USB drive ejection troubleshooter** that checks system logs for processes blocking safe removal
>   - **Locale launcher** for older programs and games without Unicode support, with per-app code page, interface language and time zone settings
>   - **File and folder permission repair tool** for granting access in bulk so the current user can read and write restricted files without elevation
>   - Display information viewer for resolution and scaling in local and RDP sessions
> - **macOS**
>   - **NTFS mounting tool** with read/write support via ntfs-3g-mac
>   - **MacBook display manager** with an option to **turn off the built-in screen** when an external display is connected. It also controls screen rotation and external display brightness.
>   - Python file association tool that creates an `.app` bundle so a script can open selected file types
>   - **RDP clipboard image repair tool** for images copied from Windows that fail to paste on a Mac
>   - **Quarantine attribute cleaner** for bulk removal of `quarantine` and `provenance` from trusted apps, installers and archives
> - **File system**
>   - **Symbolic and hard link manager** for creating links in bulk, scanning directory trees for broken links and cycles, and retargeting broken links
>   - Windows directory symlink repair tool for restoring `SYMLINKD` links mistakenly created as file symlinks
>   - **Batch timestamp editor** with backup, restore and random offsets per file
>   - **Batch filename shortener** that preserves file extensions
>   - **Batch file hash calculator**
>   - System junk cleaner for recursively removing `Thumbs.db`, `.DS_Store` and similar files
>   - File usage checker that lists processes using a file or folder
>   - **Git executable bit editor** for marking scripts executable in bulk on Windows. After the change is committed, Linux and macOS users can pull and run the scripts directly.
>   - Disk inventory viewer that shows disks, partitions, mount points and device IDs in a tree
> - **Document tools**
>   - **PDF decryption tool** that also removes editing restrictions
>   - **PDF bookmark editor** that uses a local or cloud vision model to turn a scanned table of contents into nested bookmarks
>   - **PDF image compressor** with adjustable target DPI and JPEG quality
>   - **Scanned PDF binarizer** that reduces file size while preserving OCR text layers and bookmarks
>   - PDF page rasterizer that renders each page as a single bitmap at a chosen DPI
>   - **PDF page label editor** for matching page numbers in a PDF reader to those in the printed book
>   - PDF font and text color editor for batch replacements that preserve the original layout
>   - PDF page splitter for separating the left and right pages of scanned spreads
>   - PDF metadata editor for titles, authors and other document properties
>   - **Local OCR tool for scanned PDFs** with automatic deskewing and removal of old text layers. The resulting text is searchable and can be copied in whole paragraphs.
>   - **Text and formula recognition tool for screenshots** that converts formulas to LaTeX and pages with mixed text and images to Markdown or LaTeX
>   - **Document screenshot tool** with automatic page turning and a separate screenshot for each page
> - **Network tools**
>   - **Interactive rclone sync tool** with reusable profiles, external drive lookup by volume label, two-way sync and directory comparison
>   - **Local HTTP server** for viewing folders and previewing web projects in a browser
> - **Multimedia tools**
>   - Batch image cropper that applies the same selection to multiple images
>   - Bilibili video downloader based on BBDown
>   - Web video downloader based on yt-dlp, with support for m3u8 streams
>   - FFmpeg video trimmer for extracting clips by start and end time
>   - **Microphone and system audio recorder**
> - **Symbol and keyboard tools**
>   - **Auto Typer** simulates keystrokes to enter text in web VNC sessions that do not support pasting
>   - On-screen keyboard
>   - **Text and path processor** for extracting file paths from the clipboard, expanding environment variables and converting MSYS paths. It also fixes line breaks and ligatures in text copied from PDFs and converts styled, full-width and half-width characters.
>   - Unicode inspector that shows code points and UTF-8 bytes for each character and flags invisible characters
>   - **Global keyboard and mouse hook tester** with trackpad pressure, pinch and rotation events on macOS
> - **System tools**
>   - **Cross-platform system log viewer** for startup, shutdown, sleep, USB ejection, errors, updates and SSH, RDP and SMB connections
>   - Preset command runner with a menu of commands from a configuration file
>   - Windows network diagnostics and repair tool
>   - **Window Inspector** identifies the process behind a pop-up when you drag the finder onto it. On Windows, it can adjust **opacity**, keep windows **always on top**, enable **click-through** and re-enable disabled buttons.
>   - Disk health viewer for SMART data such as total writes, power-on hours and remaining drive life
> - **Productivity tools**
>   - **Screen overlays** with solid blocks to hide subtitles or hollow frames to guide reading

## Quick start

Windows, macOS and Linux all support the [graphical and command-line launchers](#open-a-launcher). Both launchers share your settings, list the tools available on your system and let you add your own script folders.

- **Portable release** — Extract the entire archive for your operating system and [open a launcher](#open-a-launcher). If the archive includes `deps/python/`, you can skip installing Python and the bundled Python packages.
- **Source download** — Download and extract the source from [GitHub](https://github.com/BH2WFR/PyOmniToolbox), then install the dependencies below. Keep the project directory intact. Individual scripts may not run on their own.

### Conda and Python environments

- Use **Python 3.13 or later**. If you do not have Conda installed, we recommend **Miniconda**, which takes up less disk space than Anaconda.
- The launchers look for the portable Python in `deps/python/` first, then Conda, then Python on your `PATH`. Conda defaults to `base`. To use another environment, put its name in `~/.config/PyOmniToolbox/conda-env.txt` and replace `base` in the commands below with that name.
- **Required launcher packages** — Both launchers need `PyYAML` and `pathspec`. The graphical launcher also needs `PySide6` and `filelock`, plus `pywin32` on Windows.
- See the [script list](#script-list) for the Python packages and external programs required by each tool.

Open a terminal in the project directory to **install the Python dependencies for both launchers and all public tools** in one step.

```sh
conda run -n base python -m pip install -r requirements.txt
```

If you use Python from your `PATH`, run `python -m pip install -r requirements.txt` in that environment.

### Package a portable Python environment (optional)

To take the toolbox and its Python environment to another computer on the same platform, clone the project with Git. Creating an archive requires a Git working tree. The source ZIP lacks the Git metadata needed for packaging.

```sh
git clone https://github.com/BH2WFR/PyOmniToolbox.git
cd PyOmniToolbox
```

Install the Python dependencies listed above and make sure you can run `git` and `uv` from a terminal. Run the following command in the project directory to open the packaging menu. The first build usually needs an internet connection to download Python and its packages.

```sh
conda run --no-capture-output -n base python package-project.py
```

- `build-runtime` creates the portable Python environment or updates dependencies in place under `deps/python/`.
- `package` checks the environment, updates dependencies as needed and writes an archive for the current platform to `BUILD/`. Add `--with-resources` to include local tools and OCR models.
- If you already have a portable environment, you can run the packaging script with the Python in `deps/python/`. To rebuild Python and all dependencies from scratch before packaging, use `conda run -n base python package-project.py package --refresh`.

### Platform setup

#### Windows

- **Windows 10 or later is required.** We recommend installing **PowerShell 7** separately. Some tools cannot run with the built-in Windows PowerShell 5.1.
- Use **Scoop** for command-line tools and **WinGet** for graphical applications.

  > A package manager saves you the trouble of downloading individual executables and editing `PATH` for each one. It also makes it easier to check for and install updates.

- The `[SUDO]` marker means the tool needs administrator privileges. **We recommend installing [gsudo](https://github.com/gerardog/gsudo)** to continue working in the same terminal after elevation. Command-line tools try `gsudo` first, then Windows sudo in inline mode, then the system UAC prompt.

  ```powershell
  scoop install gsudo
  ```

- To run Bash scripts, install **Git for Windows**. The launcher locates Git Bash through the `git` command, so make sure you can run it from a terminal.

#### macOS

- Use **Homebrew** to install command-line tools (formulae) and graphical applications (casks).
- Some tools, such as `display-manager`, require a Mac with Apple silicon.
- Command-line tools use `sudo` in Terminal, even when opened from the graphical launcher. Graphical tools and the launcher use a system dialog for administrator privileges.
- If macOS asks to let the graphical launcher control Terminal when starting a command-line tool, allow it. Manage separate permissions such as Microphone, Screen Recording and Accessibility in System Settings → Privacy & Security.

#### Linux

- Install external tools with your distribution’s package manager, such as **APT** on Debian and Ubuntu.
- Without a graphical desktop, the launchers hide graphical applications, screenshot tools and other scripts that need a desktop session.
- Some keyboard and screenshot tools require X11. On Wayland, the command-line launcher hides them and the graphical launcher shows them in gray.

### Install external tools and set PATH

Check the third column of the [script list](#script-list) and use your package manager to install the external programs you need. If you prefer a graphical interface, [UniGetUI](https://github.com/Devolutions/UniGetUI) lets you find, install and update software managed by Scoop and WinGet on Windows or Homebrew on macOS.

**The following commands are examples.** Choose the command for your system and keep only the packages you need before running it. Linux package names and repositories may vary by distribution and release.

```sh
# Windows (Scoop)
scoop install ffmpeg yt-dlp aria2 smartmontools ghostscript

# macOS (Homebrew)
brew install ffmpeg yt-dlp aria2 smartmontools ghostscript

# Debian / Ubuntu (APT)
sudo apt install ffmpeg yt-dlp aria2 smartmontools ghostscript
```

For read-write access to NTFS partitions on macOS, also install macFUSE and `ntfs-3g-mac` from the third-party [gromgit/fuse tap](https://github.com/gromgit/homebrew-fuse).

```sh
brew install --cask macfuse
brew install gromgit/fuse/ntfs-3g-mac
```

- **Add the project directory to `PATH`** so you can run `pyomni.ps1` or `pyomni.sh` from any directory. Choose the folder containing both scripts.
- If you install a program manually, add **the directory containing its executable** to `PATH`. For example, for `C:\Tools\ffmpeg\bin\ffmpeg.exe`, add `C:\Tools\ffmpeg\bin`. Open a new terminal and run `ffmpeg -version` to check the installation.

### Open a launcher

Open either launcher from the source directory or the extracted portable release.

| System | Graphical launcher | Command-line launcher |
| --- | --- | --- |
| Windows 10 or later | Double-click `pyomni-gui.bat` or run `.\pyomni-gui.ps1` in PowerShell | Double-click `pyomni.bat` or run `.\pyomni.ps1` in PowerShell |
| macOS | Double-click `pyomni-gui.command` in Finder or run `./pyomni-gui.sh` in Terminal | Double-click `pyomni.command` or run `./pyomni.sh` in Terminal |
| Linux | Run `./pyomni-gui.sh` in a desktop session | Run `./pyomni.sh` |

**Graphical launcher** — Double-click a tool to run it. Enter any options in **Arguments**, enclosing paths that contain spaces in double quotes. Tools marked `[SUDO]` require administrator privileges. Choose **Run Elevated** for these tools.

**Command-line launcher** — Enter a number or tool name followed by any arguments and press <kbd>Enter</kbd>. Try `http-server --help` to see the available options. If two tools share a name, include the category, as in `windows/privacy-cleaner` or `macos/privacy-cleaner`.

You can also run commands directly from the project directory.

| Task | Windows PowerShell | macOS / Linux |
| --- | --- | --- |
| List available tools | `.\pyomni.ps1 --list` | `./pyomni.sh --list` |
| Show help for a tool | `.\pyomni.ps1 http-server --help` | `./pyomni.sh http-server --help` |
| Preview the current directory on this computer only | `.\pyomni.ps1 http-server . --bind 127.0.0.1 --port 8080` | `./pyomni.sh http-server . --bind 127.0.0.1 --port 8080` |

Open `http://127.0.0.1:8080/` in your browser to see the preview. Press <kbd>Ctrl</kbd>+<kbd>C</kbd> in the terminal to stop the server.

### Usage tips

- If you are unsure what a tool does, run `tool-name --help` in the command-line launcher. You can also ask an AI assistant to explain the script and its usage.
- If a Python package still appears to be missing after installation, run `.\pyomni.ps1 --env-info --list` on Windows or `./pyomni.sh --env-info --list` on macOS or Linux to check which Python environment the launcher is using.
- To finish multiline input on Windows, press <kbd>Ctrl</kbd>+<kbd>Z</kbd> and then <kbd>Enter</kbd>. On macOS and Linux, press <kbd>Ctrl</kbd>+<kbd>D</kbd>.
- Path prompts accept environment variables such as `%USERPROFILE%` on Windows or `$HOME` on macOS and Linux. Prompts for multiple paths also accept wildcards such as `*.pdf`.
- Personal settings are stored in `~/.config/PyOmniToolbox/`. To include your own script folders in the launchers, add their paths to the `additional-paths` list in `launcher.yaml` in that directory.

## Script List

Enter a name from the first column in the command-line launcher to run a tool. Tools marked **(GUI)** in the second column open a graphical window. The portable release and `requirements.txt` cover the Python packages for most tools. For external programs, see [Install external tools and set PATH](#install-external-tools-and-set-path).

### PDF tools

If a PDF requires a password, enter it when prompted. Most tools save a new file and keep the original. Check the output settings if you need encryption, editing restrictions or PDF/A identification.

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`ghostscript-pdf-compressor`](tools/document-processing/ghostscript-pdf-compressor.py) | **Ghostscript PDF compressor**<br />Reduce PDF file size with Ghostscript using the Ebook preset or your own settings for image resolution and compression quality. | **Python packages**: `PyMuPDF`<br />**Required tools**: `ghostscript` |
| [`pdf-compressor`](tools/document-processing/pdf-compressor.py) | **(GUI) Batch PDF compressor** (Similar in purpose to the tool above, but independent of it)<br />Downsample bitmap images to the target DPI and compress other PDF resources to minimize file size. Set separate bit depth limits for grayscale and color images, choose whether to apply dithering when reducing bit depth, or convert photos to grayscale. Text and vector graphics remain unchanged. | **Python packages**: `PySide6`, `PyMuPDF>=1.28`, `Pillow`, `numpy`, `pypdf>=6`, `PyYAML`<br />**Required tools**: `libtiff`, `OpenJPEG`, `jbig2enc` (optional) |
| [`pdf-font-replacer`](tools/document-processing/pdf-font-replacer.py) | **(GUI) PDF font and text-color replacement**<br />Replace text fonts and colors throughout a PDF while preserving layout and line spacing. | **Python packages**: `PySide6`, `PyMuPDF>=1.28`, `fonttools`, `tqdm`, `PyYAML`, `cryptography` |
| [`image-to-text-and-formula`](tools/document-processing/image-to-text-and-formula.py) | **(GUI) Image text and formula recognition (OCR)**<br />1. Use a local OCR engine for **text recognition** in images from files or the clipboard.<br /><br />2. Use a vision model such as `deepseek-flash` via an API to recognize **formulas and text with complex layouts**. You can **convert formulas in screenshots into LaTeX expressions** or turn screenshots containing both text and images into Markdown or LaTeX while preserving as much of the original layout and notation as possible. | **Python packages**: `PySide6`, `Pillow`, `PyMuPDF`, `rapidocr`, `onnxruntime`, `numpy`, `opencv-python`, `litellm`, `openai`, `httpx`, `truststore`, `markdown-it-py`. Offline formula recognition also needs `paddlepaddle` (CPU) and `tokenizers`<br />**Required tools**: `LaTeX_OCR_rec` for offline formulas, Qt WebEngine and MathJax 2 for previews, a local or cloud vision model for API recognition |
| [`pdf-ocr`](tools/document-processing/pdf-ocr.py) | **(GUI) Local OCR and page deskewing for scanned PDFs**<br />1. Detect paragraphs in a scanned PDF, recognize the text and add a hidden text layer. You can also remove an existing OCR text layer.<br />2. **Straighten tilted pages** automatically during OCR or adjust the angle manually for each page. | **Python packages**: `PySide6`, `PyMuPDF>=1.28`, `fonttools`, `rapidocr>=3.10,<4`, `onnxruntime`, `opencv-python`, `numpy`, `Pillow`, `pypdf>=6`, `PyYAML`, `httpx`, `cryptography` |
| [`pdf-binarizer`](tools/document-processing/pdf-binarizer.py) | **(GUI) Binarization and maximum compression for scanned PDFs**<br />1. **Convert images in a PDF to black and white** for **maximum compression of scanned PDFs**. Adjust the DPI and apply **sharpening** to **improve scan clarity**.<br />2. The tool can **automatically draw boxes around detected illustrations and colored text**. Choose how to process each region. You can preserve grayscale or color to **keep illustrations and colored text legible after binarization**.<br />3. Choose separately whether to convert vector graphics to black and white.<br />4. **Recompress previously binarized scans** with separate DPI limits for black-and-white text and optional color or grayscale images. | **Python packages**: `PySide6`, `PyMuPDF>=1.28`, `pypdf>=6`, `Pillow`, `numpy`, `opencv-python`, `tqdm`, `PyYAML`, `cryptography`<br />**Required tools**: Optional `libtiff` (Group 4) and `jbig2enc` (lossless JBIG2) |
| [`pdf-rasterizer`](tools/document-processing/pdf-rasterizer.py) | **(GUI) PDF page rasterizer**<br />Render each PDF page as a single bitmap, even for complex layouts with text, vector graphics and images. | **Python packages**: `PySide6`, `PyMuPDF>=1.28`, `Pillow`, `PyYAML`<br />**Required tools**: `libtiff` (optional for Group 4 compression) |
| [`pdf-decryptor`](tools/document-processing/pdf-decryptor.py) | **(GUI) Batch PDF decryptor**<br />Remove encryption, editing restrictions and PDF/A identification from multiple PDFs at once. | **Python packages**: `PyMuPDF`, plus `PySide6` and `PyYAML` for the GUI |
| [`pdf-metadata-editor`](tools/document-processing/pdf-metadata-editor.py) | **(GUI) PDF metadata editor**<br />1. View and edit a PDF’s title, author, custom fields and XMP metadata.<br />2. When saving a copy, set a password to open the file, restrict editing or add PDF/A identification. | **Python packages**: `PySide6`, `PyMuPDF>=1.28`, `PyYAML` |
| [`pdf-bookmark-editor`](tools/document-processing/pdf-bookmark-editor.py) | **(GUI) PDF bookmark and page label editor**<br />1. If a scanned PDF has no bookmarks, select the pages containing its table of contents. A vision model such as `deepseek-flash` can **identify chapters, headings and page numbers on each page of the table of contents and generate nested bookmarks**.<br />2. Edit existing **bookmarks**.<br />3. Edit **page labels** so the page numbers in your PDF reader match those in the book. | **Python packages**: `PySide6`, `PyMuPDF`, `PyYAML`, `cryptography`, `litellm`, `openai`, `httpx`, `truststore`<br />**Required tools**: Local or cloud vision model for table-of-contents recognition |
| [`pdf-page-splitter`](tools/document-processing/pdf-page-splitter.py) | **(GUI) Scanned PDF page splitter**<br />Split a scan of two facing book pages into separate PDF pages so you can read one page at a time. | **Python packages**: `PySide6`, `PyMuPDF`, `tqdm`, `PyYAML`, `cryptography` |
| [`document-screenshot`](tools/document-processing/document-screenshot.py) | **Automatic document screenshots**<br />Capture the same part of every page in a document viewer. The tool turns pages automatically and saves a screenshot of the selected area for each page. | **Linux requires X11. Wayland is unsupported.**<br />**Python packages**: `mss`, `pynput`, `Pillow`<br />**macOS permissions**: Accessibility for page turns, Input Monitoring for hotkeys and Screen Recording for screenshots |

### Video downloads

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`bbdown-bilibili-downloader`](tools/download/bbdown-bilibili-downloader.py) | **Bilibili video downloader using BBDown**<br />Download single or multi-part Bilibili videos with your choice of quality and download API. Save audio alone or include subtitles and on-screen comments. | **Required tools**: `BBDown`, `ffmpeg` and optionally `aria2` |
| [`yt-dlp-video-downloader`](tools/download/yt-dlp-video-downloader.py) | **Web video downloader using yt-dlp**<br />Download individual videos or playlists, choose a quality, extract audio and save subtitles. Use browser cookies for sites that require sign-in. | **Required tools**: `yt-dlp`, `ffmpeg` and `deno` for some sites |
| [`yt-dlp-m3u8-downloader`](tools/download/yt-dlp-m3u8-downloader.py) | **HLS stream downloader using yt-dlp**<br />Download HLS streams from one or more m3u8 playlist URLs and save them as local video files. Customize request headers and output filenames. | **Required tools**: `yt-dlp`, `ffmpeg` |

### Multimedia

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`ffmpeg-video-trimmer`](tools/multimedia/ffmpeg-video-trimmer.py) | **Video trimmer using FFmpeg**<br />Select start and end times to save a clip as a new video file. Trim the beginning or end of a video or keep just a section in the middle. The picture is never cropped. | **Required tools**: `ffmpeg` |
| [`audio-recorder`](tools/multimedia/audio-recorder.py) | **(GUI) Microphone and system audio recorder**<br />Record **sound from your microphone** or **audio playing on your computer**. Choose the sample rate, channels, encoding quality, file format and how to save the recording. | **System audio on Mac requires macOS 13 or later**<br />**Python packages**: `PySide6>=6.8`, `numpy`, `PyAudioWPatch` (Windows), `pyobjc-framework-Cocoa` (macOS), `pyobjc-framework-ScreenCaptureKit`, `pyobjc-framework-CoreMedia` and `pyobjc-framework-libdispatch` (macOS system audio), `filelock` (macOS microphone helper)<br />**Required tools**: `ffmpeg` with `fd` support (`libmp3lame` for MP3). On macOS, first-time microphone authorization may require `Swift` (Xcode Command Line Tools). Linux system audio requires PulseAudio-compatible `pactl` and `parec`. Selecting a saved file on Linux requires `dbus-send` and a FileManager1 desktop service<br />**macOS permissions**: Microphone for mic input and Screen Recording for system audio |
| [`image-cropper`](tools/multimedia/image-cropper.py) | **Batch image cropper using OpenCV**<br />Select a crop area once and apply it to every image in a folder, using the same position and dimensions throughout. | **Python packages**: `opencv-python`, `numpy` |

### Files and disks

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`disk-inventory`](tools/filesystem/disk-inventory.py) | **Disk and partition inventory**<br />View disks and partitions in a tree showing mount points, drive letters, volume labels and capacities. See which partitions belong to each disk and copy the relevant IDs. | **Required tools**: PowerShell 7 on Windows, `lsblk` on Linux, `diskutil` on macOS |
| [`path-in-use`](tools/filesystem/path-in-use.py) | **File and folder usage finder**<br />If you cannot delete, rename or move a file, find the processes using it and see the ID and executable path of each process. Search recursively through a directory, drive or mount point. | **Python packages**: `psutil`<br />**Required tools**: `lsof` and `sudo` on Linux and macOS<br />**Elevation required** |
| [`openssl-file-hasher`](tools/filesystem/openssl-file-hasher.py) | **File hash calculator using OpenSSL**<br />Calculate MD5, SHA-256 and other hashes for multiple files to verify downloads or compare file contents. | **Required tools**: `openssl` |
| [`filename-shortener`](tools/filesystem/filename-shortener.py) | **Batch filename shortener**<br />Shorten filenames in batches using a byte limit you specify. By default, the tool counts bytes in UTF-8 and uses a 143-byte limit to accommodate encrypted shared folders on Synology devices. The tool preserves file extensions and inserts suffixes such as `_1` and `_2` before the extension to avoid name conflicts. | — |
| [`file-timestamp-editor`](tools/filesystem/file-timestamp-editor.py) | **File and folder timestamp editor**<br />1. Change modification and access times in batches, with optional random time offsets for each file. On Windows, you can also change creation times.<br />2. Back up and restore timestamps for all files and folders under a selected directory. | **Changing creation times requires Windows** |
| [`file-permission-repair`](tools/windows/file-permission-repair.py) | **File and folder permission repair**<br />If a standard Windows user cannot read or write a file or folder, grant the missing Modify permissions to the current user or Everyone. These include read, write, execute and delete access. Use wildcards and preview changes before applying them to the folder itself, its immediate contents or the entire directory tree. | **Windows only**<br />**Python packages**: `pywin32`<br />**Elevation required** |
| [`ntfs-3g-mount-manager`](tools/macos/ntfs-3g-mount-manager.py) | **NTFS partition mounting tool**<br />On macOS, use ntfs-3g-mac to **find and mount NTFS partitions with write access**. | **macOS only**<br />**Required tools**: `macFUSE` and `ntfs-3g` (Homebrew package `ntfs-3g-mac`) for read-write access<br />**Elevation required** |

### Symbolic and hard links

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`link-creator`](tools/filesystem/link-creator.py) | **Symbolic and hard link creator**<br />Choose a destination folder and create links to files or folders in batches. Use relative paths, mirror the directory structure and handle name conflicts. On Windows, you can also create directory symlinks (symlinkd) or junctions. | **Elevation required** |
| [`link-scanner`](tools/filesystem/link-scanner.py) | **Symbolic and hard link scanner**<br />1. Scan a directory for broken links and circular references. You can delete broken links.<br />2. On Windows, convert file symlinks that point to folders into directory symlinks (symlinkd) while keeping their original targets. | **Link repair may require elevation on Windows** |
| [`directory-symlink-repair`](tools/windows/directory-symlink-repair.py) | **Windows directory symlink repair**<br />On Windows, convert file symlinks that point to folders into directory symlinks (symlinkd) while keeping their original targets. | **Windows only**<br />**Link repair may require elevation** |
| [`link-utils-gui`](tools/filesystem/link-utils-gui.py) | **(GUI) Graphical link manager** (Combines the three tools above in one interface)<br />1. Choose a destination folder and create symbolic links to imported files or folders in batches. For files, you can also create hard links.<br />2. Scan a directory for broken links and circular references. Delete broken links or point them to the correct targets.<br />3. On Windows, fix symlinks whose type does not match the target. For example, convert a file symlink that points to a folder into a directory symlink (symlinkd). | **Python packages**: `PySide6`<br />**Required tools**: `dbus-send` and a FileManager1 desktop service to reveal files on Linux<br />**Some file operations may require elevation on Windows** |

### File permissions

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`executable-bit-setter`](tools/filesystem/executable-bit-setter.sh) | **Batch executable permissions for scripts**<br />On Linux and macOS, search folders recursively for scripts by extension (`.py` and `.sh` by default) and make them executable so they can run directly from the terminal. | **Linux / macOS only**<br />**Required tools**: `Bash`, `chmod`<br />**Elevation required** |
| [`git-executable-bit-setter`](tools/filesystem/git-executable-bit-setter.ps1) | **Batch executable permissions in Git**<br />Mark staged `.py` and `.sh` files as executable from Windows. After the commit, Linux and macOS users can run the scripts directly without applying `chmod +x` to each file. | **Windows only**<br />**Required tools**: `PowerShell`, `git` |
| [`quarantine-remover`](tools/macos/quarantine-remover.py) | **File quarantine attribute remover**<br />On macOS, remove the `quarantine` and `provenance` attributes from batches of trusted applications, installers and archives flagged after download. | **macOS only**<br />**Required tools**: `xattr` (built in) |

### Network tools

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`tailscale-refresh-routes`](tools/network/tailscale-refresh-routes.py) | **Tailscale subnet route recovery**<br />If you lose access to remote subnets after switching networks, turn acceptance of Tailscale subnet routes off and back on. Subnet access pauses briefly during the change. | **Required tools**: `tailscale` |
| [`rclone-sync`](tools/network/rclone-sync.py) | **Interactive rclone task runner**<br />Sync, copy, move or compare multiple file and folder pairs across local disks, removable drives and cloud storage. Reuse [YAML task profiles](tools/network/rclone-sync-schema-sample.yaml) for machine-specific tasks, two-way sync and drive lookup by volume label. | **Python packages**: `PyYAML`, plus `cryptography` for encrypted settings<br />**Required tools**: `rclone`. Volume lookup needs PowerShell 7 on Windows, `lsblk` on Linux or `diskutil` on macOS |
| [`network-info-uploader`](tools/network/network-info-uploader.py) | **Network information uploader**<br />Upload this computer’s IP addresses and other network interface details to an S3-compatible bucket so you can look them up remotely. Enter the connection settings in the `upload-ipaddress` section of your `config.yaml`. | **Python packages**: `boto3`, `PyYAML`, `cryptography`<br />**Required tools**: `ipconfig`, `ip` or `ifconfig` depending on the operating system |
| [`firewall-app-blocker`](tools/windows/firewall-app-blocker.py) | **Application firewall rule manager**<br />On Windows, block network access for a single program or find and block `.exe` and `.com` files throughout a folder tree. Block outgoing connections alone or both directions, and remove rules to restore access. | **Windows only**<br />**Required tools**: PowerShell with the `NetSecurity` module<br />**Elevation required** |
| [`http-server`](tools/network/http-server.py) | **Local HTTP file and web server**<br />Share a folder over a local network or preview a website containing `index.html` in a browser. Choose the listening address and port, or use `--bind 127.0.0.1` to restrict access to your own computer. | — |
| [`network-repair`](tools/windows/network-repair.py) | **Windows network diagnostics and repair**<br />On Windows, test connectivity, renew DHCP leases, inspect or reset the WinHTTP proxy, or reset the network stack. A network reset can affect static IP and DNS settings and may require a restart. | **Windows only**<br />**Required tools**: PowerShell 7 for network diagnostics<br />**Elevation required** |

### Open With

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`file-association-manager`](tools/windows/file-association-manager.py) | **Open With manager**<br />On Windows, view, add or remove applications in the Open With list for a file extension. Register the executable of a portable app that did not set up its own file associations. | **Windows only**<br />**Elevation required** |
| [`script-to-app`](tools/others/script-to-app.py) | **App launchers for Python scripts**<br />Create an Open With entry for a script using a `.cmd` launcher on Windows, an `.app` on macOS or a desktop entry for selected MIME types on Linux. You can select a Python interpreter or Conda environment, and must keep the script and that environment installed. | **Linux requires an X11 or Wayland desktop**<br />**Required tools**: The selected Python environment. macOS needs `osacompile` and Terminal. Linux needs `Bash` and a desktop terminal, with optional `desktop-file-utils`<br />**Elevation required** |

### Keyboard and text

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`auto-typer`](tools/input-and-text/auto-typer.py) | **(GUI) Auto Typer**<br />On Windows and macOS, type clipboard contents or edited text into the active window one character at a time. Use it to enter text in **web VNC sessions without paste support** or other applications that only accept keyboard input. | **Windows / macOS only**<br />**Python packages**: `PySide6`, plus `pyobjc-framework-Cocoa` and `pyobjc-framework-Quartz` on macOS<br />**Elevation required** (Windows only). **macOS permissions**: Accessibility |
| [`screen-keyboard`](tools/input-and-text/screen-keyboard.py) | **(GUI) On-screen keyboard**<br />On Windows and macOS, the floating keyboard sends text and key combinations to the active window, repeats keys when held and locks modifier keys on a long press.<br />In Layer mode, `CapsLock` can switch layers in [custom-karabiner-config](https://github.com/BH2WFR/custom-karabiner-config) or [custom-autohotkey-config](https://github.com/BH2WFR/custom-autohotkey-config). | **Windows / macOS only**<br />**Python packages**: `PyYAML`, `Tkinter` (Windows), `pyobjc-framework-Cocoa` and `pyobjc-framework-Quartz` (macOS)<br />**Required tools**: AutoHotkey or Karabiner-Elements for custom layers<br />**Elevation required** (Windows only). **macOS permissions**: Accessibility |
| [`keyboard-hook-viewer`](tools/input-and-text/keyboard-hook-viewer.py) | **Global keyboard and mouse event monitor**<br />Inspect keystrokes, key codes, mouse buttons and scroll deltas across applications to troubleshoot hotkeys and input problems. On macOS, also inspect trackpad pressure, pinch-to-zoom and rotation gestures. | **Linux requires X11. Wayland is unsupported.**<br />**Python packages**: `pyobjc-framework-Quartz` (macOS), `python-xlib` (Linux)<br />**Required tools**: XRecord extension on Linux<br />**macOS permissions**: Input Monitoring to observe keyboard and mouse events, plus Accessibility to send input |
| [`text-path-processor`](tools/input-and-text/text-path-processor.py) | **(GUI) Text and path processor**<br />Copy or drag files and folders from a file manager to extract paths, expand environment variables, convert Windows and MSYS paths or add and remove `file://` prefixes. Fix line breaks and ligatures in text copied from PDFs, adjust spacing and indentation, and convert styled Unicode letters, digits and character widths. | **Python packages**: `PySide6`, optionally `pyobjc-framework-Cocoa` on macOS for native Finder filename lists |
| [`unicode-inspector`](tools/input-and-text/unicode-inspector.py) | **(GUI) Unicode character inspector**<br />Inspect each character’s code point, UTF-8 bytes, name and category to find invisible characters or unexpected whitespace. View text statistics and copy an inspection report. | **Python packages**: `PySide6` |
| [`keyboard-remapper`](tools/windows/keyboard-remapper.py) | **(GUI) Keyboard remapping editor**<br />Remap or disable keys in the Windows registry, with backup and restore for existing mappings. Restart Windows to apply saved changes. | **Windows only**<br />**Python packages**: `PySide6`<br />**Elevation required** |
| [`locale-launcher`](tools/windows/locale-launcher.py) | **(GUI) Per-program locale launcher**<br />On Windows, set the region, code page (character encoding), interface language, time zone, working directory and arguments for a single program. Use it to **fix garbled text in older foreign-language software and games that rely on a local encoding**. | **Windows only. Locale overrides require a native x86 or x64 application.**<br />**Python packages**: `PySide6` |

### Input methods

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`rime-aux-code-generator`](tools/IME/rime-aux-code-generator.py) | **Rime auxiliary code generator**<br />Build a table for the [Rime auxiliary code scripts](https://github.com/HowcanoeWang/rime-lua-aux-code) using the first or first and last codes in a shape dictionary. Filter the character set and choose how to handle single-letter codes. | **Python packages**: `PyYAML`, `tqdm` |
| [`rime-userdict-to-dict`](tools/IME/rime-userdict-to-dict.py) | **Rime user dictionary converter**<br />Convert a Rime user dictionary snapshot or text export to a reusable `.dict.yaml` dictionary. Exclude deleted entries and scale weights by word frequency. | **Python packages**: `PyYAML`, `tqdm` |

### Displays

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`display-info-viewer`](tools/windows/display-info-viewer.py) | **Screen resolution and scaling viewer**<br />On Windows, check each display’s resolution and scaling. Use it in a Remote Desktop session when Windows Settings does not show the remote computer’s display parameters. | **Windows only** |
| [`display-manager`](tools/macos/display-manager.py) | **Mac display manager**<br />On macOS, **turn the built-in MacBook screen off or on** while an external display is connected. Rotate displays, change resolution, adjust internal and external brightness, inspect color modes or force RGB output on an external display. | **macOS ARM64 only**. External brightness control requires a DDC/CI display<br />**Python packages**: `pyobjc-framework-Cocoa` (optional) |

### Privacy and cleanup

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`recycle-bin-cleaner`](tools/windows/recycle-bin-cleaner.py) | **Force-empty the Recycle Bin**<br />On Windows, permanently delete all items in the Recycle Bin, including **0 KB files and folders that remain after you empty the Recycle Bin normally**, such as empty folders left by OneDrive. Deleting a symbolic link leaves its target intact. | **Windows only**<br />**Elevation required** |
| [`event-log-cleaner`](tools/windows/event-log-cleaner.py) | **Windows event log cleaner**<br />Clear Windows event logs in bulk instead of clearing individual logs in Event Viewer. **Cleared logs cannot be recovered.** | **Windows only**<br />**Elevation required** |
| [`windows/privacy-cleaner`](tools/windows/privacy-cleaner.py) | **Windows privacy cleanup**<br />On Windows, clear File Explorer history, event logs, DNS cache, browser data, saved credentials and temporary files by category. Removing credentials may require signing in again. | **Windows only**<br />**Elevation required** |
| [`macos/privacy-cleaner`](tools/macos/privacy-cleaner.py) | **macOS privacy cleanup**<br />On macOS, choose which traces to clear from recent items, Finder, shell history, browsers, caches and logs. | **macOS only**<br />**Required tools**: `trash` (optional, install with `brew install trash`)<br />**Elevation required**. **macOS permissions**: Full Disk Access may be needed to clear protected data such as Safari history |
| [`os-junk-cleaner`](tools/filesystem/os-junk-cleaner.py) | **System junk file cleaner**<br />Remove `.DS_Store`, `__MACOSX__`, `Thumbs.db` and similar files and folders recursively before sharing or archiving a directory. | — |
| [`android-rndis-record-cleaner`](tools/windows/android-rndis-record-cleaner.py) | **Android USB tethering record cleaner**<br />Clear stale Android USB tethering (RNDIS) records from the Windows registry to **stop the network connection number from increasing every time you enable USB tethering on an Android phone**. | **Windows only**<br />**Elevation required** |

### System tools

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`device-ejection-history`](tools/windows/device-ejection-history.py) | **Failed device ejection log viewer**<br />Use Windows event logs to **find out why you cannot safely eject a USB drive**. | **Windows only**<br />**Elevation required** |
| [`service-restarter`](tools/windows/service-restarter.py) | **System service restarter**<br />1. On Windows, force a selected system service to restart and choose whether to wait for the restart to finish.<br />2. **If you cannot hear audio from the remote computer during a Remote Desktop (RDP) session, try the built-in `Windows Audio` preset to restore audio redirection**. | **Windows only**<br />**Required tools**: Windows PowerShell (built in)<br />**Elevation required** |
| [`power-status-viewer`](tools/others/power-status-viewer.py) | **Charger and battery information viewer**<br />Check charger status, battery level and power readings, including current charging wattage on macOS. Available readings depend on the hardware and drivers. | **Required tools**: PowerShell on Windows, `ioreg` on macOS or `/sys/class/power_supply` on Linux |
| [`window-inspector`](tools/others/window-inspector.py) | **(GUI) Window inspector**<br />1. On Windows and macOS, drag the **round finder icon** in the upper-left corner onto another window to select it and **see details about the process that owns it**. You can also inspect its controls and **shrink windows that extend beyond the screen**.<br />2. On Windows, keep a window **always on top**, adjust its **opacity**, enable **click-through** for tracing or **re-enable grayed-out buttons and menus in native Win32 windows**. | **Windows / macOS only**<br />**Python packages**: `PySide6`, `psutil`, plus `pyobjc-framework-Cocoa`, `pyobjc-framework-Quartz` and `pyobjc-framework-ApplicationServices` on macOS<br />**Elevation required** (Windows only). **macOS permissions**: Accessibility for window actions and control inspection, Automation for Finder when opening file information |
| [`system-event-viewer`](tools/others/system-event-viewer.py) | **(GUI) System log and event viewer**<br />Review startup, shutdown, sleep, login, device, network, failure and update events. Inspect SSH, RDP and SMB connection and authentication records, investigate blocked USB ejections and export your findings. | **Linux requires systemd**. Windows security and share events require read access and prior auditing<br />**Python packages**: `PySide6`<br />**Required tools**: PowerShell on Windows, `log`, `pmset`, `last` and `sysctl` on macOS, `journalctl` on Linux |
| [`disk-smart-info-viewer`](tools/others/disk-smart-info-viewer.py) | **Disk health viewer using smartmontools**<br />List SMART-capable drives and inspect total writes, power-on hours and remaining life to assess disk usage and wear. | **Required tools**: `smartmontools`<br />**Elevation required** |
| [`rdp-clipboard-image-repair`](tools/macos/rdp-clipboard-image-repair.py) | **RDP clipboard image repair**<br />On macOS, convert TIFF images mislabeled as PNG by Windows App (RDP) into valid PNG files so they paste correctly. Repeated repairs preserve existing PNGs and their colors. | **macOS only**<br />**Required tools**: `osascript` and AppKit (built in) |

### Productivity

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`screen-mask`](tools/others/screen-mask.py) | **(GUI) Screen Mask**<br />1. Cover part of the screen with a **solid block of color**, for example to **hide video subtitles**.<br />2. Draw a **hollow frame** around the paragraph you are reading to **help you stay focused**. | **Linux requires an X11 or Wayland desktop**. Translucency requires compositing on X11. Positioning and pinning depend on the Wayland compositor<br />**Python packages**: `PySide6`, plus `pyobjc-framework-Cocoa` on macOS |

### Application launchers

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`run-pdf2zh`](tools/macos/run-pdf2zh.sh) | **PDF translation launcher**<br />On macOS, open an installed copy of [PDFMathTranslate-next](https://github.com/PDFMathTranslate-next/PDFMathTranslate-next) to translate PDFs and create bilingual documents. Launch without arguments to open the graphical interface. | **macOS only**<br />**Required tools**: Bash and either `pdf2zh` or `pdf2zh_next` |

### Command presets

| Tool name | What it does | Requirements |
| --- | --- | --- |
| [`command-runner`](tools/others/command-runner.py) | **Preset command runner**<br />Save frequently used commands or scripts as tasks and run them from a menu without retyping paths or arguments. Use the [sample configuration](tools/others/run-commands-schema-sample.yaml) to set runtimes, working directories and arguments in `run-commands.yaml`. | **Python packages**: `PyYAML`, plus `cryptography` for encrypted settings<br />**Required tools**: Programs or interpreters required by the selected command |
