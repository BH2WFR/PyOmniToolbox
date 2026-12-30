# PyOmniToolbox

[English](./README.md) · [快速上手](#快速上手) · [脚本列表](#脚本列表)

PyOmniToolbox 是一套适用于 Windows、macOS 和 Linux 的日常工具，可以处理 PDF、批量整理文件、下载视频和排查系统问题。打开图形启动器即可按分类选择工具，也可以在终端中按名称运行。

**PyOmniToolbox 采用 [GNU Affero 通用公共许可证第 3 版](./LICENSE)（AGPL-3.0-only）。**

**主要特色功能**（重点加粗，完整清单见[脚本列表](#脚本列表)）

> - **Windows 相关**
>   - **Windows 事件日志一键清理工具**
>   - **Android USB 网络共享记录清理工具**，避免每次开启共享时网络连接编号都递增
>   - 系统服务强制重启工具。远程桌面（RDP）的音频重定向失效时，可尝试重启 `Windows Audio`
>   - **回收站强制清空工具**，可清除 OneDrive 残留的 0 KB 文件和文件夹
>   - **防火墙规则批量配置工具**，可阻止指定目录及其子目录下的 `.exe` 和 `.com` 文件联网
>   - 文件关联管理器，可按扩展名添加或移除「打开方式」中的应用程序
>   - Python 脚本关联工具，可为脚本生成 `.cmd` 启动器，方便将其设为某类文件的「打开方式」
>   - 键盘映射编辑器，通过注册表修改按键映射
>   - **U 盘弹出故障排查工具**，可从系统日志中找出阻止 U 盘安全弹出的进程
>   - **多语言程序启动器**，可为不支持 Unicode 的旧版软件和游戏单独指定代码页、界面语言和时区
>   - **文件和目录权限修复工具**，可批量授权，让当前用户无需提权就能读写原本受限的文件
>   - 显示器信息查看器，可查看本机或 RDP 会话中的屏幕分辨率和缩放比例
> - **macOS 相关**
>   - **NTFS 分区挂载工具**，基于 ntfs-3g-mac，支持读写
>   - **MacBook 显示器管理工具**，外接显示器时可**关闭内置屏幕**，也可旋转画面或调节外接显示器的亮度
>   - Python 脚本关联工具，可为脚本生成 `.app`，方便将其设为某类文件的「打开方式」
>   - **RDP 剪贴板图片修复工具**，解决从 Windows 复制的图片无法粘贴到 Mac 的问题
>   - **文件隔离属性清理工具**，可批量移除可信应用、安装包和压缩包的 `quarantine` 和 `provenance` 属性
> - **文件系统**
>   - **软链接与硬链接管理工具**，支持批量创建链接、递归检测死链和循环链接，也可为死链重新指定目标
>   - Windows 目录软链接修复工具，可将误建为文件软链接的目录链接改回 `SYMLINKD`
>   - **文件时间戳批量编辑器**，支持备份和还原，也可为不同文件设置随机时间偏移
>   - **长文件名批量截断工具**，保留原扩展名
>   - **文件哈希值批量计算器**
>   - 系统杂项文件清理工具，可递归清除 `Thumbs.db`、`.DS_Store` 等文件
>   - 文件占用查询工具，可列出正在使用指定文件或目录的进程
>   - **Git 可执行位批量设置工具**，可在 Windows 上将仓库中的脚本标记为可执行。提交后，Linux 和 macOS 用户拉取代码即可直接运行脚本
>   - 磁盘与分区查看器，以树状结构显示磁盘、分区、挂载点和设备 ID
> - **文档工具**
>   - **PDF 解密工具**，也可解除编辑限制
>   - **PDF 书签编辑器**，可用本地或云端视觉模型识别扫描版目录，生成多级书签
>   - **PDF 图片压缩工具**，可指定目标 DPI 和 JPEG 质量
>   - **扫描版 PDF 二值化工具**，压缩文件时保留 OCR 文字层和书签
>   - PDF 页面栅格化工具，可按指定 DPI 将每页渲染为一张位图
>   - **PDF 页面标签编辑器**，让阅读器显示的页码与书中的页码一致
>   - PDF 字体与文字颜色替换工具，批量替换时保留原有排版
>   - PDF 双页扫描拆分工具，可将左右两页拆成独立的单页
>   - PDF 元数据编辑器，可修改标题、作者等信息
>   - **扫描版 PDF 本地 OCR 工具**，可自动纠偏、清除旧文字层。识别后可搜索文字或整段复制
>   - **截图文字与公式识别工具**，可将公式转为 LaTeX 表达式，也可将图文混排的文档截图转为 Markdown 或 LaTeX
>   - **文档自动截图工具**，可自动翻页并逐页保存截图
> - **网络工具**
>   - **rclone 交互式同步工具**，支持复用配置、按卷标识别移动硬盘、双向同步和目录比较
>   - **本地 HTTP 服务器**，可通过浏览器访问指定目录或预览网页项目
> - **多媒体工具**
>   - 图片批量裁剪工具，可按选定区域裁剪多张图片
>   - B 站视频下载器（基于 BBDown）
>   - 网页视频下载器（基于 yt-dlp），支持 m3u8 流媒体
>   - FFmpeg 视频剪辑工具，可按起止时间截取片段
>   - **麦克风与系统声音录制工具**
> - **符号/键盘工具**
>   - **自动打字工具**，通过模拟按键向不支持粘贴的网页版 VNC 会话输入文本
>   - 屏幕键盘
>   - **文本与路径处理工具**，可从剪贴板提取文件路径、展开环境变量、转换 MSYS 路径，也可修复从 PDF 复制文字时出现的断行和连字问题，或转换花体字和全半角字符
>   - Unicode 字符查看器，逐个显示字符的码点和 UTF-8 字节，标出不可见字符
>   - **全局键盘和鼠标钩子测试器**，在 macOS 上还可查看触控板按压力度及缩放、旋转手势
> - **系统工具**
>   - **跨平台系统日志查看器**，集中查看开关机、睡眠、USB 设备弹出、故障、更新及 SSH、RDP、SMB 连接记录
>   - 预设命令执行器，可从配置文件中选择并运行常用命令
>   - Windows 网络诊断与修复工具
>   - **窗口信息查看器**，将定位图标拖到弹窗上即可找出所属进程。在 Windows 上还可调整窗口**透明度**、将窗口**置顶**、开启**鼠标穿透**，或重新启用变灰的按钮
>   - 磁盘健康信息查看器，显示累计写入量、通电时间和剩余寿命等 SMART 数据
> - **效率工具**
>   - **屏幕遮挡块**，可用实心色块遮住字幕，或用空心框圈出正在阅读的段落

## 快速上手

Windows、macOS 和 Linux 均提供[图形和命令行启动器](#打开启动器)。两个启动器共享配置，会列出当前系统支持的工具，也可以添加自己的脚本目录。

- **使用便携版**时，解压适合当前系统的完整压缩包，即可[打开启动器](#打开启动器)。如果包内已包含 `deps/python/`，无需另装 Python 和随附的 Python 库。
- **使用源码**时，从 [GitHub](https://github.com/BH2WFR/PyOmniToolbox) 下载并解压源码，按下面的说明安装依赖。请保留完整的项目目录，单独复制某个脚本可能无法运行。

### Conda 与 Python 环境

- Python 版本应为 **3.13 或更高版本**。如果电脑上还没有 Conda，推荐使用 **Miniconda**，占用空间比 Anaconda 小。
- 启动器依次查找 `deps/python/` 中的便携 Python、Conda 环境和 `PATH` 中的 Python。Conda 默认使用 `base` 环境。要使用其他环境，请将环境名写入 `~/.config/PyOmniToolbox/conda-env.txt`，并将下面命令中的 `base` 换成该环境名。
- 两个启动器都需要安装 `PyYAML` 和 `pathspec`。图形启动器还需要 `PySide6` 和 `filelock`，Windows 下另需 `pywin32`。
- 每个工具所需的 Python 库和外部程序见[脚本列表](#脚本列表)。

建议在项目根目录打开终端，**统一安装启动器和所有公开工具的 Python 依赖**。

```sh
conda run -n base python -m pip install -r requirements.txt
```

如果使用 `PATH` 中的 Python，请在对应环境中运行 `python -m pip install -r requirements.txt`。

### 打包便携 Python 环境（可选）

如果想将工具箱和 Python 环境一起带到另一台同平台电脑上使用，请用 Git 克隆项目。创建压缩包需要 Git 工作目录，直接下载的源码 ZIP 缺少打包所需的 Git 记录。

```sh
git clone https://github.com/BH2WFR/PyOmniToolbox.git
cd PyOmniToolbox
```

安装上面的 Python 依赖，确保能在终端中直接运行 `git` 和 `uv`，然后在项目根目录运行以下命令打开打包菜单。首次构建通常需要联网下载 Python 和依赖库。

```sh
conda run --no-capture-output -n base python package-project.py
```

- `build-runtime` 创建便携 Python 环境，或在 `deps/python/` 中原地更新依赖。
- `package` 检查运行环境，按需更新依赖，再将当前平台的压缩包写入 `BUILD/`。加上 `--with-resources` 可一并打包本地工具和 OCR 模型。
- 已有便携环境时，也可以用 `deps/python/` 中的 Python 运行打包脚本。需要从头构建 Python 环境和全部依赖再打包时，请用 Conda 运行 `conda run -n base python package-project.py package --refresh`。

### 各系统的安装与配置建议

#### Windows

- **仅支持 Windows 10 及以上版本**。建议另行安装 **PowerShell 7**，部分工具无法使用系统自带的 Windows PowerShell 5.1 运行。
- 建议使用 **Scoop** 安装命令行工具，使用 **WinGet** 安装图形界面工具。

  > 不建议逐个下载可执行文件并手动修改 `PATH`。使用包管理器可以省去反复配置路径的麻烦，也方便检查和安装更新。

- 启动器中的 `[SUDO]` 表示工具需要管理员权限。**建议安装 [gsudo](https://github.com/gerardog/gsudo)**，方便在原终端中提权并继续交互。命令行工具会依次尝试 `gsudo`、支持原窗口交互的 Windows sudo 和系统 UAC 授权。

  ```powershell
  scoop install gsudo
  ```

- 如需运行 Bash 脚本，可安装 **Git for Windows**。确保终端能找到 `git` 命令，启动器即可据此查找 Git Bash。

#### macOS

- 建议使用 **Homebrew** 安装命令行工具（Formulae）和图形界面工具（Casks）。
- 部分工具（如 `display-manager`）仅支持配备 Apple 芯片的 Mac。
- 需要管理员权限时，命令行工具会在终端中通过 `sudo` 提权，图形工具和图形启动器会弹出系统授权对话框。即使从图形启动器打开命令行工具，也请在终端中输入密码。
- 从图形启动器打开命令行工具时，如系统询问是否允许控制「终端」，请允许。麦克风、屏幕录制、辅助功能等权限需单独授予，可在「系统设置 → 隐私与安全性」中管理。

#### Linux

- 建议使用发行版自带的包管理器安装依赖工具，例如 Debian 和 Ubuntu 下的 **APT**。
- 没有图形桌面时，启动器会隐藏图形工具、截图工具等需要桌面环境的脚本。
- 部分键盘钩子和截图工具仅支持 X11。在 Wayland 下，命令行启动器会隐藏这些工具，图形启动器会将其灰显。

### 安装依赖工具与设置 PATH

根据[脚本列表](#脚本列表)第三列的要求，用包管理器安装所需的外部程序。如果习惯用图形界面，推荐使用 [UniGetUI](https://github.com/Devolutions/UniGetUI)，可集中查找、安装和升级由 Windows 下的 Scoop、WinGet 或 macOS 下的 Homebrew 管理的软件。

**以下命令仅供参考。** 请选择自己系统对应的命令，只保留需要的软件包再运行。Linux 下的软件包名称和软件源可能因发行版和版本而异。

```sh
# Windows（Scoop）
scoop install ffmpeg yt-dlp aria2 smartmontools ghostscript

# macOS（Homebrew）
brew install ffmpeg yt-dlp aria2 smartmontools ghostscript

# Debian / Ubuntu（APT）
sudo apt install ffmpeg yt-dlp aria2 smartmontools ghostscript
```

在 macOS 上需要读写 NTFS 分区时，还需安装 macFUSE 和第三方 [gromgit/fuse](https://github.com/gromgit/homebrew-fuse) 提供的 `ntfs-3g-mac`。

```sh
brew install --cask macfuse
brew install gromgit/fuse/ntfs-3g-mac
```

- **建议将项目根目录加入 `PATH` 环境变量**，即存放 `pyomni.ps1` 和 `pyomni.sh` 的目录。这样可以在任意目录中直接运行 `pyomni.ps1` 或 `pyomni.sh`。
- 手动安装外部程序时，将**可执行文件所在的目录**加入 `PATH`。例如，若 FFmpeg 位于 `C:\Tools\ffmpeg\bin\ffmpeg.exe`，应添加 `C:\Tools\ffmpeg\bin`。重新打开终端，运行 `ffmpeg -version` 检查是否安装成功。

### 打开启动器

在源码目录或解压后的便携版目录中，任选一种方式启动。

| 系统 | 图形启动器 | 命令行启动器 |
| --- | --- | --- |
| Windows 10 及以上 | 双击 `pyomni-gui.bat`，或在 PowerShell 中运行 `.\pyomni-gui.ps1` | 双击 `pyomni.bat`，或在 PowerShell 中运行 `.\pyomni.ps1` |
| macOS | 在访达中双击 `pyomni-gui.command`，或在终端运行 `./pyomni-gui.sh` | 双击 `pyomni.command`，或在终端运行 `./pyomni.sh` |
| Linux | 在桌面环境中运行 `./pyomni-gui.sh` | 运行 `./pyomni.sh` |

**图形启动器**中，双击工具即可运行。需要传入参数时，在 **Arguments** 中填写，含空格的路径用双引号括起。标有 `[SUDO]` 的工具需要管理员权限，请选择 **Run Elevated**。

在**命令行启动器**中，输入编号或工具名并按 <kbd>Enter</kbd>。可以在后面追加参数，例如输入 `http-server --help` 查看用法。工具重名时可加上分类，如 `windows/privacy-cleaner` 或 `macos/privacy-cleaner`。

也可以从项目根目录直接运行命令。

| 用途 | Windows PowerShell | macOS / Linux |
| --- | --- | --- |
| 列出可用工具 | `.\pyomni.ps1 --list` | `./pyomni.sh --list` |
| 查看工具帮助 | `.\pyomni.ps1 http-server --help` | `./pyomni.sh http-server --help` |
| 仅在本机预览当前目录 | `.\pyomni.ps1 http-server . --bind 127.0.0.1 --port 8080` | `./pyomni.sh http-server . --bind 127.0.0.1 --port 8080` |

启动预览后，在浏览器中打开 `http://127.0.0.1:8080/`。在终端按 <kbd>Ctrl</kbd>+<kbd>C</kbd> 停止服务。

### 使用提示

- 不清楚某个工具的用途时，可先用 `工具名 --help` 查看用法，也可以请 AI 助手结合脚本说明和代码解释具体操作。
- 安装依赖后仍提示缺少 Python 库时，可运行 `.\pyomni.ps1 --env-info --list`（Windows）或 `./pyomni.sh --env-info --list`（macOS / Linux），检查启动器实际使用的 Python 环境。
- 输入多行文字后，在 Windows 上按 <kbd>Ctrl</kbd>+<kbd>Z</kbd> 再按 <kbd>Enter</kbd>，在 macOS 和 Linux 上按 <kbd>Ctrl</kbd>+<kbd>D</kbd> 结束输入。
- 输入路径时可使用环境变量，如 Windows 的 `%USERPROFILE%` 或 macOS 和 Linux 的 `$HOME`。支持多路径的提示框还可使用 `*.pdf` 等通配符。
- 个人设置保存在 `~/.config/PyOmniToolbox/`。要在启动器中加入自己的脚本目录，请把目录路径添加到该目录下 `launcher.yaml` 的 `additional-paths` 列表中。

## 脚本列表

在命令行启动器中输入第一列的工具名即可运行。第二列中标有 **(GUI)** 的工具会打开图形界面。使用便携版或已按 `requirements.txt` 安装依赖时，通常无需再单独安装表中的 Python 库。外部程序的安装方法见[安装依赖工具与设置 PATH](#安装依赖工具与设置-path)。

### PDF 工具

编辑 PDF 时请先输入文件的打开密码（如有）。多数工具会保留原件并另存新文件。若需保留加密、权限限制或 PDF/A 标识，请检查输出文件的设置。

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`ghostscript-pdf-compressor`](tools/document-processing/ghostscript-pdf-compressor.py) | **Ghostscript PDF 压缩器**<br />用 Ghostscript 减小 PDF 文件体积，支持 Ebook 预设和自定义图片分辨率、压缩质量。 | **Python 库**: `PyMuPDF`<br />**依赖工具**: `ghostscript` |
| [`pdf-compressor`](tools/document-processing/pdf-compressor.py) | **(GUI) PDF 批量压缩器**（与上一个工具功能相似，两者相互独立）<br />按目标 DPI 降低位图分辨率，并压缩非图像资源，尽可能减小 PDF 体积。可分别限制灰度图和彩色图的位深，选择降低位深时是否使用抖动，也可将照片转为灰度。文字和矢量图形保持原样。 | **Python 库**: `PySide6`、`PyMuPDF>=1.28`、`Pillow`、`numpy`、`pypdf>=6`、`PyYAML`<br />**依赖工具**: `libtiff`、`OpenJPEG`、`jbig2enc`（可选） |
| [`pdf-font-replacer`](tools/document-processing/pdf-font-replacer.py) | **(GUI) PDF 字体与文字颜色替换工具**<br />可在不改变文字排版、行距的前提下一键替换文本的颜色和字体。 | **Python 库**: `PySide6`、`PyMuPDF>=1.28`、`fonttools`、`tqdm`、`PyYAML`、`cryptography` |
| [`image-to-text-and-formula`](tools/document-processing/image-to-text-and-formula.py) | **(GUI) 图片文字与公式识别工具（OCR）**<br />1. 使用本地 OCR 引擎进行**文字识别**，可提取本地图片或剪贴板图片中的文字。<br /><br />2. 通过视觉大模型 API（如 `deepseek-flash`）识别**公式和复杂排版的文本**。可**将截图中的公式转换为 LaTeX 表达式**，也可将图文混排截图转为 Markdown 或 LaTeX，尽量保留原有排版和公式。 | **Python 库**: `PySide6`、`Pillow`、`PyMuPDF`、`rapidocr`、`onnxruntime`、`numpy`、`opencv-python`、`litellm`、`openai`、`httpx`、`truststore`、`markdown-it-py`。离线公式识别另需 `paddlepaddle`（CPU 版）和 `tokenizers`<br />**依赖工具**: 离线公式识别需 `LaTeX_OCR_rec` 模型，公式预览需 Qt WebEngine 和 MathJax 2，视觉识别需本地或云端视觉模型 |
| [`pdf-ocr`](tools/document-processing/pdf-ocr.py) | **(GUI) 扫描版 PDF 本地 OCR 工具 + 页面倾斜纠偏工具**<br />1. 可为扫描版 PDF 划分段落、识别文字后添加隐藏文字层。可清除已有的 OCR 文字层。<br />2. 支持在文字识别过程中进行**页面倾斜纠偏**，或逐页手动调整角度。 | **Python 库**: `PySide6`、`PyMuPDF>=1.28`、`fonttools`、`rapidocr>=3.10,<4`、`onnxruntime`、`opencv-python`、`numpy`、`Pillow`、`pypdf>=6`、`PyYAML`、`httpx`、`cryptography` |
| [`pdf-binarizer`](tools/document-processing/pdf-binarizer.py) | **(GUI) 扫描版 PDF 二值化与极限压缩工具**<br />1. 对 PDF 中的图像进行**二值化处理**，实现**扫描版 PDF 的极限压缩**。可调整 DPI 并进行**锐化处理**，**改善扫描件的清晰度**。<br />2. 可**自动框出识别到的插图和彩色文字**，由用户指定各区域的处理方式。可保留灰度或颜色，**避免二值化后插图或彩色文字难以辨认**。<br />3. 可单独选择是否将矢量图形转为黑白。<br />4. 可对已二值化的扫描件**再次压缩**，分别设置黑白正文和彩色或灰度图像的 DPI 上限。 | **Python 库**: `PySide6`、`PyMuPDF>=1.28`、`pypdf>=6`、`Pillow`、`numpy`、`opencv-python`、`tqdm`、`PyYAML`、`cryptography`<br />**依赖工具**: 可选 `libtiff`（Group 4）、`jbig2enc`（无损 JBIG2） |
| [`pdf-rasterizer`](tools/document-processing/pdf-rasterizer.py) | **(GUI) PDF 页面栅格化工具**<br />将带有复杂文字、矢量图形和图片的 PDF 页面合成为每页一张位图的格式。 | **Python 库**: `PySide6`、`PyMuPDF>=1.28`、`Pillow`、`PyYAML`<br />**依赖工具**: `libtiff`（可选，用于 Group 4 压缩） |
| [`pdf-decryptor`](tools/document-processing/pdf-decryptor.py) | **(GUI) PDF 批量解密工具**<br />对 PDF 文件批量移除加密、编辑权限限制及 PDF/A 标识。 | **Python 库**: `PyMuPDF`，图形界面另需 `PySide6`、`PyYAML` |
| [`pdf-metadata-editor`](tools/document-processing/pdf-metadata-editor.py) | **(GUI) PDF 元数据编辑器**<br />1. 查看和修改 PDF 的标题、作者、自定义字段和 XMP 元数据。<br />2. 另存新文件时，可设置打开密码、编辑权限限制或 PDF/A 标识。 | **Python 库**: `PySide6`、`PyMuPDF>=1.28`、`PyYAML` |
| [`pdf-bookmark-editor`](tools/document-processing/pdf-bookmark-editor.py) | **(GUI) PDF 书签与页码标签编辑器**<br />1. 如果扫描版 PDF 没有书签，可选定目录所在的页面范围，通过视觉大模型（如 `deepseek-flash`）**逐页识别目录页中的章节、标题和页码，并生成多级书签**。<br />2. 可编辑已有**书签**。<br />3. 可编辑**页码标签**，让阅读器显示的页码与书中的页码一致。 | **Python 库**: `PySide6`、`PyMuPDF`、`PyYAML`、`cryptography`、`litellm`、`openai`、`httpx`、`truststore`<br />**依赖工具**: 目录识别需本地或云端视觉模型 |
| [`pdf-page-splitter`](tools/document-processing/pdf-page-splitter.py) | **(GUI) 扫描版 PDF 双页拆分工具**<br />将书籍中左右两页扫在一起的 PDF 拆成独立的单页，方便逐页阅读。 | **Python 库**: `PySide6`、`PyMuPDF`、`tqdm`、`PyYAML`、`cryptography` |
| [`document-screenshot`](tools/document-processing/document-screenshot.py) | **文档自动翻页截图工具**<br />在文档阅读器中选定屏幕区域后，自动翻页并逐页保存该区域的截图。适合批量截取每页相同位置的内容。 | **Linux 仅支持 X11，不支持 Wayland**<br />**Python 库**: `mss`、`pynput`、`Pillow`<br />**macOS 授权**: 翻页需辅助功能，监听快捷键需输入监控，截图需屏幕录制 |

### 视频下载

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`bbdown-bilibili-downloader`](tools/download/bbdown-bilibili-downloader.py) | **基于 BBDown 的 B 站视频下载器**<br />下载哔哩哔哩视频，支持分 P 下载，可选择画质和下载接口，也可只下载音频，或一并保存字幕和弹幕。 | **依赖工具**: `BBDown`、`ffmpeg`，可选 `aria2` |
| [`yt-dlp-video-downloader`](tools/download/yt-dlp-video-downloader.py) | **基于 yt-dlp 的网页视频下载器**<br />通过网页链接下载单个视频或整个播放列表，可选择画质、提取音频和下载字幕。需要登录的网站可使用浏览器的 Cookie。 | **依赖工具**: `yt-dlp`、`ffmpeg`，部分网站还需 `deno` |
| [`yt-dlp-m3u8-downloader`](tools/download/yt-dlp-m3u8-downloader.py) | **基于 yt-dlp 的 m3u8 流媒体下载器**<br />输入一个或多个 m3u8 播放列表地址，将 HLS 流媒体下载为本地视频文件。支持自定义请求头和文件名。 | **依赖工具**: `yt-dlp`、`ffmpeg` |

### 多媒体

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`ffmpeg-video-trimmer`](tools/multimedia/ffmpeg-video-trimmer.py) | **基于 FFmpeg 的视频剪辑工具**<br />按起止时间从视频中截取片段，并另存为新的视频文件。可去掉片头、片尾或只保留中间一段。不会裁剪画面范围。 | **依赖工具**: `ffmpeg` |
| [`audio-recorder`](tools/multimedia/audio-recorder.py) | **(GUI) 麦克风录音与系统声音内录工具**<br />录制**来自麦克风的声音**或**电脑正在播放的声音**，可选择采样率、声道、编码质量、文件格式、保存方式。 | **macOS 系统内录需 macOS 13 或更高版本**<br />**Python 库**: `PySide6>=6.8`、`numpy`、`PyAudioWPatch`（Windows）、`pyobjc-framework-Cocoa`（macOS）、`pyobjc-framework-ScreenCaptureKit`、`pyobjc-framework-CoreMedia` 和 `pyobjc-framework-libdispatch`（macOS 系统内录）、`filelock`（macOS 麦克风辅助程序）<br />**依赖工具**: 支持 `fd` 的 `ffmpeg`（MP3 需 `libmp3lame`）。macOS 首次申请麦克风权限可能需要 `Swift`（Xcode 命令行工具）。Linux 系统内录需兼容 PulseAudio 的 `pactl` 和 `parec`。Linux 下定位已保存的文件需 `dbus-send` 和支持 FileManager1 的桌面环境<br />**macOS 授权**: 录制麦克风输入需麦克风权限，系统内录需屏幕录制权限 |
| [`image-cropper`](tools/multimedia/image-cropper.py) | **基于 OpenCV 的图片批量裁剪工具**<br />指定裁剪区域后，就能从目录中的每张图片截取同一位置、相同大小的内容，来批量截取固定区域。 | **Python 库**: `opencv-python`、`numpy` |

### 文件系统与磁盘

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`disk-inventory`](tools/filesystem/disk-inventory.py) | **磁盘与分区信息查看工具**<br />以树状结构显示磁盘、分区、挂载点、盘符、卷标和容量，方便查看磁盘与分区的对应关系，并复制相关 ID。 | **依赖工具**: Windows 需 PowerShell 7，Linux 需 `lsblk`，macOS 需 `diskutil` |
| [`path-in-use`](tools/filesystem/path-in-use.py) | **文件和目录占用查询工具**<br />当文件无法删除、重命名或移动时，查找正在使用它的进程，列出该进程的 ID 和程序路径。可递归检查整个目录、盘符或挂载点。 | **Python 库**: `psutil`<br />**依赖工具**: Linux 和 macOS 需 `lsof` 和 `sudo`<br />**需要提权** |
| [`openssl-file-hasher`](tools/filesystem/openssl-file-hasher.py) | **基于 OpenSSL 的文件哈希值计算器**<br />批量计算多个文件的 `MD5`、`SHA-256` 等哈希值，方便核对下载文件的完整性或比较文件内容。 | **依赖工具**: `openssl` |
| [`filename-shortener`](tools/filesystem/filename-shortener.py) | **长文件名批量截断工具**<br />可自行指定文件名的字节数上限，批量截断过长的文件名（默认按 UTF-8 编码计算）。为适配群晖加密共享文件夹，默认将上限设为 143 字节。截断时保留扩展名，重名时自动在扩展名前添加 `_1`、`_2` 等后缀。 | — |
| [`file-timestamp-editor`](tools/filesystem/file-timestamp-editor.py) | **文件和文件夹时间戳批量编辑器**<br />1. 批量调整文件和文件夹的修改时间和访问时间，也可为每个文件设置随机时间偏移。在 Windows 中还可调整创建时间。<br />2. 备份和还原指定目录下所有文件和文件夹的时间戳。 | **仅 Windows 支持修改创建时间** |
| [`file-permission-repair`](tools/windows/file-permission-repair.py) | **文件和目录权限修复工具**<br />在 Windows 中，当普通用户无法读写文件或目录时，可为当前用户或所有用户（Everyone）补齐「修改」权限，包括读取、写入、执行和删除。支持通配符和变更预览，可只处理目录本身、向内一层或递归处理所有子目录。 | **仅 Windows**<br />**Python 库**: `pywin32`<br />**需要提权** |
| [`ntfs-3g-mount-manager`](tools/macos/ntfs-3g-mount-manager.py) | **NTFS 磁盘分区挂载工具**<br />在 macOS 中，基于 ntfs-3g-mac，**查找并以可写方式挂载 NTFS 磁盘分区**。 | **仅 macOS**<br />**依赖工具**: 读写挂载需 `macFUSE` 和 `ntfs-3g`（Homebrew 包名为 `ntfs-3g-mac`）<br />**需要提权** |

### 符号链接与硬链接

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`link-creator`](tools/filesystem/link-creator.py) | **符号链接与硬链接创建工具**<br />在指定目录中批量创建指向文件或文件夹的链接，支持相对路径、镜像模式和重名处理。Windows 下还可创建目录符号链接（symlinkd）或目录联接（junction）。 | **需要提权** |
| [`link-scanner`](tools/filesystem/link-scanner.py) | **符号链接与硬链接扫描工具**<br />1. 检查指定目录下的链接，找出死链和循环引用，可删除失效链接。<br />2. Windows 下可将指向目录的文件符号链接修复为目录符号链接（symlinkd），保留原目标。 | **Windows 下修复链接可能需要提权** |
| [`directory-symlink-repair`](tools/windows/directory-symlink-repair.py) | **Windows 目录符号链接修复工具**<br />在 Windows 中，可将指向目录的文件符号链接修复为目录符号链接（symlinkd），保留原目标。 | **仅 Windows**<br />**修复链接可能需要提权** |
| [`link-utils-gui`](tools/filesystem/link-utils-gui.py) | **(GUI) 图形化链接管理工具**（集成以上三个工具的功能）<br />1. 在指定目录下为导入的文件或目录批量创建符号链接，也可为文件创建硬链接。<br />2. 检查指定目录下的链接，找出死链和循环引用，可删除失效链接或为其重新指定目标。<br />3. Windows 下可修复符号链接类型与目标不符的问题，例如将指向目录的文件符号链接改为目录符号链接（symlinkd）。 | **Python 库**: `PySide6`<br />**依赖工具**: Linux 下在文件管理器中定位文件需 `dbus-send` 和支持 FileManager1 的桌面环境<br />**Windows 下部分文件操作可能需要提权** |

### 文件权限

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`executable-bit-setter`](tools/filesystem/executable-bit-setter.sh) | **脚本可执行权限批量设置工具**<br />在 Linux 和 macOS 中，递归查找指定扩展名的脚本（默认 `.py` 和 `.sh`），批量添加可执行权限，方便在终端中直接运行。 | **仅 Linux / macOS**<br />**依赖工具**: `Bash`、`chmod`<br />**需要提权** |
| [`git-executable-bit-setter`](tools/filesystem/git-executable-bit-setter.ps1) | **Git 脚本可执行位批量设置工具**<br />在 Windows 上将 Git 暂存区中的 `.py` 和 `.sh` 文件标记为可执行。提交后，Linux 和 macOS 用户拉取代码即可直接运行脚本，无需逐个执行 `chmod +x`。 | **仅 Windows**<br />**依赖工具**: `PowerShell`、`git` |
| [`quarantine-remover`](tools/macos/quarantine-remover.py) | **文件隔离属性批量清理工具**<br />在 macOS 中，批量移除可信应用、安装包或压缩包上的 `quarantine` 和 `provenance` 属性，用于处理下载文件被隔离的问题。 | **仅 macOS**<br />**依赖工具**: `xattr`（系统自带） |

### 网络工具

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`tailscale-refresh-routes`](tools/network/tailscale-refresh-routes.py) | **Tailscale 子网路由恢复工具**<br />设备切换网络后，如果无法再通过 Tailscale 访问其他子网，可尝试关闭并重新启用子网路由接收功能。操作期间子网连接会短暂中断。 | **依赖工具**: `tailscale` |
| [`rclone-sync`](tools/network/rclone-sync.py) | **rclone 交互式同步工具**<br />在本机、移动硬盘和云盘之间同步、复制、移动或比较多对文件和目录，支持双向同步和按卷标查找移动硬盘。可复用 [YAML 任务配置](tools/network/rclone-sync-schema-sample.yaml)，按不同电脑选择对应的子任务。 | **Python 库**: `PyYAML`，加密设置另需 `cryptography`<br />**依赖工具**: `rclone`。按卷标定位磁盘时，Windows 需 PowerShell 7，Linux 需 `lsblk`，macOS 需 `diskutil` |
| [`network-info-uploader`](tools/network/network-info-uploader.py) | **本机网卡信息收集与上传工具**<br />将本机的 IP 地址和其他网卡信息上传至兼容 S3 的存储桶，方便远程查询这台电脑的网络地址。请在用户配置 `config.yaml` 的 `upload-ipaddress` 节中填写连接信息。 | **Python 库**: `boto3`、`PyYAML`、`cryptography`<br />**依赖工具**: 根据系统使用 `ipconfig`、`ip` 或 `ifconfig` |
| [`firewall-app-blocker`](tools/windows/firewall-app-blocker.py) | **防火墙联网规则批量管理工具**<br />在 Windows 中，为指定程序添加断网规则，或递归查找目录及其子目录下的 `.exe` 和 `.com` 文件并批量阻止联网。可仅阻止出站连接、同时阻止入站和出站连接，或删除规则恢复联网。 | **仅 Windows**<br />**依赖工具**: PowerShell 和 `NetSecurity` 模块<br />**需要提权** |
| [`http-server`](tools/network/http-server.py) | **本地 HTTP 文件与网页服务器**<br />将指定目录通过 HTTP 提供给浏览器访问，方便在局域网中共享文件或预览含 `index.html` 的网站。可指定监听地址和端口，仅供本机访问时使用 `--bind 127.0.0.1`。 | — |
| [`network-repair`](tools/windows/network-repair.py) | **Windows 网络诊断与修复工具**<br />在 Windows 中，检查网络连接、续租 DHCP 地址、查看或重置 WinHTTP 代理，也可重置网络协议栈。重置网络可能影响静态 IP 和 DNS 设置，并需要重启电脑。 | **仅 Windows**<br />**依赖工具**: 网络诊断需 PowerShell 7<br />**需要提权** |

### 打开方式

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`file-association-manager`](tools/windows/file-association-manager.py) | **文件打开方式管理器**<br />在 Windows 中，按文件扩展名查看、添加或移除「打开方式」中的应用程序。便携软件没有自动注册文件关联时，可手动指定其可执行文件。 | **仅 Windows**<br />**需要提权** |
| [`script-to-app`](tools/others/script-to-app.py) | **Python 脚本关联工具**<br />为现有脚本创建可选作「打开方式」的启动入口，Windows 下生成 `.cmd`，macOS 下生成 `.app`，Linux 下可指定 MIME 类型。可绑定指定的 Python 解释器或 Conda 环境，原脚本和运行环境仍需保留。 | **Linux 需 X11 或 Wayland 桌面**<br />**依赖工具**: 所选的 Python 环境。macOS 需 `osacompile` 和终端，Linux 需 `Bash` 和桌面终端，可选 `desktop-file-utils`<br />**需要提权** |

### 键盘与文本

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`auto-typer`](tools/input-and-text/auto-typer.py) | **(GUI) 自动打字工具**<br />在 Windows 和 macOS 中，通过模拟按键将剪贴板或手动编辑的文本逐字输入当前窗口。适用于**不支持粘贴的网页版 VNC 会话**等只能通过键盘输入文字的场景。 | **仅 Windows / macOS**<br />**Python 库**: `PySide6`，macOS 另需 `pyobjc-framework-Cocoa` 和 `pyobjc-framework-Quartz`<br />**需要提权**（仅 Windows），**macOS 授权**: 辅助功能 |
| [`screen-keyboard`](tools/input-and-text/screen-keyboard.py) | **(GUI) 屏幕键盘**<br />在 Windows 和 macOS 中，使用浮动键盘向当前窗口输入文字或组合键，支持长按连击、修饰键长按锁定<br />Layer 模式可将 `CapsLock` 用作 [custom-karabiner-config](https://github.com/BH2WFR/custom-karabiner-config) 或 [custom-autohotkey-config](https://github.com/BH2WFR/custom-autohotkey-config) 的层切换键。 | **仅 Windows / macOS**<br />**Python 库**: `PyYAML`、`Tkinter`（Windows）、`pyobjc-framework-Cocoa` 和 `pyobjc-framework-Quartz`（macOS）<br />**依赖工具**: 自定义层功能需 AutoHotkey 或 Karabiner-Elements<br />**需要提权**（仅 Windows），**macOS 授权**: 辅助功能 |
| [`keyboard-hook-viewer`](tools/input-and-text/keyboard-hook-viewer.py) | **全局键盘和鼠标钩子测试器**<br />查看全局按键事件、键码、鼠标点击和滚轮滚动量，用于排查热键和输入问题。macOS 下还可查看触控板按压力度、捏合缩放和旋转手势。 | **Linux 仅支持 X11，不支持 Wayland**<br />**Python 库**: `pyobjc-framework-Quartz`（macOS）、`python-xlib`（Linux）<br />**依赖工具**: Linux 需 XRecord 扩展<br />**macOS 授权**: 监听键鼠需输入监控，发送输入事件另需辅助功能 |
| [`text-path-processor`](tools/input-and-text/text-path-processor.py) | **(GUI) 文本与路径处理工具**<br />从文件管理器复制或拖入文件和文件夹，批量提取路径、展开环境变量、转换 Windows 和 MSYS 路径或增删 `file://` 前缀。还可修复从 PDF 复制文本时出现的断行和连字，调整空格与缩进，转换 Unicode 花体字和全半角字符。 | **Python 库**: `PySide6`，macOS 可选 `pyobjc-framework-Cocoa` 以读取访达原生文件名列表 |
| [`unicode-inspector`](tools/input-and-text/unicode-inspector.py) | **(GUI) Unicode 字符查看器**<br />逐个查看字符的码点、UTF-8 字节、名称和分类，找出文本中难以察觉的空白或不可见字符。可统计文本并复制检查报告。 | **Python 库**: `PySide6` |
| [`keyboard-remapper`](tools/windows/keyboard-remapper.py) | **(GUI) 键盘映射编辑器**<br />通过 Windows 注册表将一个按键映射为另一个按键，或禁用指定按键，支持备份和还原映射。保存后重启 Windows 生效。 | **仅 Windows**<br />**Python 库**: `PySide6`<br />**需要提权** |
| [`locale-launcher`](tools/windows/locale-launcher.py) | **(GUI) 多语言程序启动器**<br />在 Windows 中，为单个程序指定地区、代码页（编码）、界面语言、时区、启动目录和参数。适合运行**使用本地编码的旧版外语软件和游戏，解决文字乱码问题**。 | **仅 Windows，区域设置仅适用于原生 x86 和 x64 程序**<br />**Python 库**: `PySide6` |

### 输入法工具

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`rime-aux-code-generator`](tools/IME/rime-aux-code-generator.py) | **Rime 辅码生成器**<br />从 Rime 形码码表中提取首码或首尾码，生成供 [Rime 辅码脚本](https://github.com/HowcanoeWang/rime-lua-aux-code) 使用的码表。支持设置单码处理规则和筛选字表。 | **Python 库**: `PyYAML`、`tqdm` |
| [`rime-userdict-to-dict`](tools/IME/rime-userdict-to-dict.py) | **Rime 用户词库转换工具**<br />将 Rime 用户词库的文本快照或导出文件转换为 `.dict.yaml` 词典，方便复用积累的词条。转换时排除已删除词条，可按词频缩放权重。 | **Python 库**: `PyYAML`、`tqdm` |

### 显示器工具

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`display-info-viewer`](tools/windows/display-info-viewer.py) | **屏幕分辨率与缩放比例查看器**<br />在 Windows 中，查看每台显示器的分辨率和缩放比例。在远程桌面（RDP）会话中，如果 Windows 设置无法显示被控电脑的屏幕参数，可用此工具查询。 | **仅 Windows** |
| [`display-manager`](tools/macos/display-manager.py) | **Mac 显示器管理工具**<br />在 macOS 中，可在 MacBook 连接外接显示器时**关闭或重新打开内置屏幕**。还可旋转画面、设置分辨率、调节内置和外接显示器亮度、诊断色彩模式或强制外接显示器使用 RGB 输出。 | **仅 macOS ARM64**，调节外接显示器亮度需显示器支持 DDC/CI<br />**Python 库**: `pyobjc-framework-Cocoa`（可选） |

### 隐私与清理

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`recycle-bin-cleaner`](tools/windows/recycle-bin-cleaner.py) | **回收站强制清空工具**<br />在 Windows 中，永久删除回收站中的所有内容，包括**正常清空回收站后仍然残留的 0 KB 文件和文件夹**，例如 OneDrive 留下的空目录。遇到符号链接时仅删除链接本身，保留链接指向的文件。 | **仅 Windows**<br />**需要提权** |
| [`event-log-cleaner`](tools/windows/event-log-cleaner.py) | **Windows 事件日志一键清理工具**<br />批量清空系统中记录的 Windows 事件日志，省去在事件查看器中逐个清理的步骤。**清除后无法恢复。** | **仅 Windows**<br />**需要提权** |
| [`windows/privacy-cleaner`](tools/windows/privacy-cleaner.py) | **Windows 隐私痕迹清理工具**<br />在 Windows 中，按类别清除资源管理器历史、事件日志、DNS 缓存、浏览器数据、保存的凭据和临时文件。删除凭据后，相关应用可能需要重新登录。 | **仅 Windows**<br />**需要提权** |
| [`macos/privacy-cleaner`](tools/macos/privacy-cleaner.py) | **macOS 隐私痕迹清理工具**<br />在 macOS 中，按类别清理最近使用的项目、访达记录、Shell 命令历史、浏览器数据、缓存和日志。 | **仅 macOS**<br />**依赖工具**: `trash`（可选，可用 `brew install trash` 安装）<br />**需要提权**，**macOS 授权**: 清理 Safari 等受保护的数据可能需要完全磁盘访问权限 |
| [`os-junk-cleaner`](tools/filesystem/os-junk-cleaner.py) | **系统杂项文件清理工具**<br />递归清理目录中的 `.DS_Store`、`__MACOSX__`、`Thumbs.db` 等文件或文件夹，适合在跨系统传输或打包前整理目录。 | — |
| [`android-rndis-record-cleaner`](tools/windows/android-rndis-record-cleaner.py) | **Android USB 网络共享记录清理工具**<br />清理 Windows 注册表中残留的 Android USB 网络共享（RNDIS）记录，**解决 Android 手机每次开启 USB 网络共享时，网络连接编号不断递增的问题**。 | **仅 Windows**<br />**需要提权** |

### 系统工具

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`device-ejection-history`](tools/windows/device-ejection-history.py) | **设备弹出失败日志查看器**<br />通过 Windows 日志，**排查 U 盘无法安全弹出的原因**。 | **仅 Windows**<br />**需要提权** |
| [`service-restarter`](tools/windows/service-restarter.py) | **系统服务强制重启工具**<br />1. 在 Windows 中，强制重启指定的系统服务，可选择是否等待重启完成。<br />2. **远程桌面（RDP）会话中无法听到被控电脑的声音时，可尝试使用内置的 `Windows Audio` 预设恢复音频重定向**。 | **仅 Windows**<br />**依赖工具**: Windows PowerShell（系统自带）<br />**需要提权** |
| [`power-status-viewer`](tools/others/power-status-viewer.py) | **充电器与电池信息查看器**<br />查看充电器连接状态、电池电量和供电信息，在 macOS 上还可以查看电脑当前的充电功率。部分读数取决于硬件和驱动支持。 | **依赖工具**: Windows 需 PowerShell，macOS 需 `ioreg`，Linux 需 `/sys/class/power_supply` |
| [`window-inspector`](tools/others/window-inspector.py) | **(GUI) 窗口信息查看器**<br />1. 在 Windows 和 macOS 中，将界面左上角**定位圆饼**拖到其他窗口上，即可定位该窗口，**找出该窗口所属进程的相关信息**，还可以检查窗口中的控件、**缩小超出屏幕范围外的窗口**。<br />2. Windows 下可将窗口**置顶**、调节**透明度**、开启**鼠标穿透**方便描图，或**让原生 Win32 界面中变灰的按钮和菜单变得可用**。 | **仅 Windows / macOS**<br />**Python 库**: `PySide6`、`psutil`，macOS 另需 `pyobjc-framework-Cocoa`、`pyobjc-framework-Quartz` 和 `pyobjc-framework-ApplicationServices`<br />**需要提权**（仅 Windows），**macOS 授权**: 操作窗口和检查控件需辅助功能，查看文件信息需允许自动化控制访达 |
| [`system-event-viewer`](tools/others/system-event-viewer.py) | **(GUI) 系统日志与事件查看器**<br />集中查看开关机、睡眠、登录、设备、网络、故障和更新记录。可查询 SSH、RDP、SMB 连接和身份验证记录，排查 U 盘弹出失败等问题，并导出查询结果。 | **Linux 需使用 systemd**。查看 Windows 安全和共享记录需有读取权限并事先启用相应审核<br />**Python 库**: `PySide6`<br />**依赖工具**: Windows 需 PowerShell，macOS 需 `log`、`pmset`、`last` 和 `sysctl`，Linux 需 `journalctl` |
| [`disk-smart-info-viewer`](tools/others/disk-smart-info-viewer.py) | **基于 smartmontools 的磁盘健康信息查看器**<br />列出支持 SMART 的磁盘，查看累计写入量、通电时间、剩余寿命等健康指标，方便检查硬盘的使用和损耗情况。 | **依赖工具**: `smartmontools`<br />**需要提权** |
| [`rdp-clipboard-image-repair`](tools/macos/rdp-clipboard-image-repair.py) | **RDP 剪贴板图像修复工具**<br />在 macOS 中，将 Windows App (RDP) 误标为 PNG 的 TIFF 图片转换为有效的 PNG，方便粘贴。重复运行时保留已有 PNG 的原始数据和颜色。 | **仅 macOS**<br />**依赖工具**: `osascript` 和 AppKit（系统自带） |

### 效率工具

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`screen-mask`](tools/others/screen-mask.py) | **(GUI) 屏幕遮挡块**<br />1. 用**色块**遮挡屏幕指定区域，可用于**遮挡视频字幕**<br />2. 用**中空边框**框住正在阅读的段落，以**增强阅读注意力** | **Linux 需 X11 或 Wayland 桌面**。X11 下透明效果需启用合成，Wayland 下定位和置顶取决于合成器<br />**Python 库**: `PySide6`，macOS 另需 `pyobjc-framework-Cocoa` |

### 软件启动

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`run-pdf2zh`](tools/macos/run-pdf2zh.sh) | **PDF 双语翻译启动器**<br />在 macOS 中，启动已安装的 [PDFMathTranslate-next](https://github.com/PDFMathTranslate-next/PDFMathTranslate-next) 翻译 PDF 并生成双语文档。不带参数运行时打开图形界面。 | **仅 macOS**<br />**依赖工具**: Bash 和 `pdf2zh` 或 `pdf2zh_next` |

### 预设命令

| 工具名 | 用途 | 使用要求 |
| --- | --- | --- |
| [`command-runner`](tools/others/command-runner.py) | **预设命令快捷执行工具**<br />将常用命令或脚本保存为任务，在菜单中选择并运行，省去重复输入路径和参数的步骤。可参照[配置示例](tools/others/run-commands-schema-sample.yaml)编写 `run-commands.yaml`，为各任务指定运行环境、工作目录和参数。 | **Python 库**: `PyYAML`，加密设置另需 `cryptography`<br />**依赖工具**: 预设命令所需的程序或解释器 |
