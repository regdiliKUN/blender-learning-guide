**简体中文** | [English](README.en.md) | [日本語](README.ja.md)

# Blender 学习指南（Blender Learning Guide）

一个帮助中文用户学习 Blender 常用功能的插件。当前知识库包含 93 项，覆盖基础操作、网格编辑、雕刻、修改器、物体与数据、视图与选择、材质与渲染、动画与绑定。

本项目借鉴 ZBrush 学习指南的中文功能说明思路，针对 Blender 的界面与 Python API 重新实现。版本：**0.1.5**；最低目标版本：**Blender 3.6**。0.1.5 已在 Blender 3.6.20、4.2.9 LTS、5.2.2 LTS 中通过真实 RNA 测试和 ZIP 安装两轮启停；在 5.2.2 中实测了界面（侧栏面板、搜索、悬停、弹窗、Ctrl+F1、右键说明）。详细证据与范围见 [VALIDATION.md](VALIDATION.md)。

## 使用

1. 打开 Blender 的 **3D 视图**，按 `N` 打开右侧侧栏，切换到 **学习指南** 标签。
2. 将鼠标悬停在**学习指南面板内的功能按钮**上，查看中文摘要；点击按钮，打开包含作用、操作步骤和注意事项的详细说明。悬停提示需要在 Blender 偏好设置中启用工具提示。
3. 在搜索框输入名称、摘要或操作步骤中的关键词，例如“倒角”“遮罩”“关键帧”；也可以输入英文界面里的名称，例如 “loop cut”“Subdivision Surface”。未搜索时各分类默认折叠，点分类标题展开；也可使用“分类”下拉框筛选。
4. 在支持相应上下文菜单的原生 Blender 按钮或属性上右键，选择 **说明此控件**。插件会优先匹配知识库；未匹配时显示该控件的内置描述及通用提示。内置描述的语言取决于 Blender 自身的翻译设置。

中文悬停提示只作用于本插件面板的按钮。原生 Blender 控件有两种查法：

- **属性和命令按钮**（数值框、勾选框、下拉框，以及面板、标题栏里的按钮，例如缩放、播放、形态键的“+”）：鼠标指着它按 **Ctrl+F1**，直接弹出中文说明。插件借用 Blender 自带的“复制 Python 命令”读出按钮是哪个操作，读完立即把剪贴板里的文字恢复原样，不会执行该操作。
- **下拉菜单里的命令**（如“物体”菜单中的平滑着色）：菜单打开时 Blender 不把 Ctrl+F1 交给插件，请在菜单项上右键，选择 **说明此控件**。

插件不替换 Blender 的原生工具提示。

知识库中的快捷键示例以 Blender 默认键位方案为参考；行业兼容键位、自定义键位、操作模式、编辑器和 Blender 版本可能改变按键与可用功能。请结合当前界面核对。插件只在“用户界面（User Interface）”键位中注册 Ctrl+F1（默认键位中未被占用），在 3D 视图主区域不生效；可在 **偏好设置 > 键位映射** 中搜索“说明鼠标下的控件”修改或停用。

## 安装

从 [v0.1.5 发布页](https://github.com/regdiliKUN/blender-learning-guide/releases/tag/v0.1.5) 下载 **[`blender-learning-guide-0.1.5.zip`](https://github.com/regdiliKUN/blender-learning-guide/releases/download/v0.1.5/blender-learning-guide-0.1.5.zip)**。它是传统 add-on 安装包，ZIP 顶层为 `blender_learning_guide/`，以其中的 `__init__.py` 作为插件入口；没有 `blender_manifest.toml`，不属于 Blender 扩展平台的 Extension 包。无需额外安装 Python 或运行安装脚本。

请使用发布的插件 ZIP。GitHub 自动生成的 **Source code (zip)** 是源码快照，目录结构可能不适合直接安装。

### Blender 3.6–4.1

1. 打开 **编辑 > 偏好设置 > 插件**，点击 **安装…（Install…）**。
2. 选择 `blender-learning-guide-0.1.5.zip`。
3. 勾选 **Blender Learning Guide（中文学习指南）** 启用插件。
4. 回到 3D 视图，按 `N` 并打开“学习指南”标签。

### Blender 4.2 及更新版本

打开 **编辑 > 偏好设置 > 插件**，从菜单选择 **从磁盘安装（Install from Disk）**，选择同一个 ZIP，然后启用插件。具体菜单位置与翻译可能因版本而异。

官方安装说明：[Blender Manual — Installing Legacy Add-ons](https://docs.blender.org/manual/en/latest/editors/preferences/addons.html#installing-legacy-add-ons)。

### 更新与卸载

更新前先在偏好设置中禁用并移除旧版，再安装新 ZIP；如界面仍显示旧版内容，重启 Blender。卸载时在插件列表找到本插件，禁用并移除。

## 常见问题与范围

- **看不到面板**：确认插件已启用，并且当前编辑器是 3D 视图；将鼠标放在该视图内按 `N`。
- **没有悬停提示**：检查偏好设置中的工具提示选项，并将鼠标放在学习指南面板的功能按钮上。
- **没有“说明此控件”**：不是每种界面元素都会提供按钮上下文菜单。插件只在 Blender 提供 `UI_MT_button_context_menu` 时注册此入口；仍可在侧栏搜索功能。
- **说明没有专门翻译**：93 项知识库只覆盖部分功能。未收录的控件会显示内置描述，不代表已经提供完整中文教程。
- **移动、旋转或缩放显示内置说明**：对应教程只匹配 3D 视图的物体模式和网格编辑模式；其他模式或无法读取原控件参数时使用内置说明。
- **点按钮没有执行建模操作**：面板按钮用于打开学习说明；请按说明在 Blender 对应工具中操作。

## 开发

- 主文件：`__init__.py`；知识库位于其中的 `ITEMS` 数据。
- 模拟测试：`tests/test_mock.py`，覆盖知识库基本结构、上下文匹配及注册/注销流程；可在仓库根目录运行 `python tests/test_mock.py`。
- 真实 RNA 测试：`blender --background --factory-startup --python-exit-code 1 --python tests/test_blender.py`，验证全部映射操作、语义参数、修改器类型、14 对属性、图标、菜单元数据及两轮启停。该脚本在独立出厂场景中创建/移除测试物体及网格，并恢复选择；先设置临时用户目录，详见验证记录。
- 最终 ZIP 安装测试：`tests/test_install_blender.py`，从 ZIP 读取版本，强制独立后台出厂进程、三个隔离用户目录和无已有安装，再执行安装及两轮启停。该脚本尚未真实运行，命令及隔离要求见 [VALIDATION.md](VALIDATION.md)。
- 运行依赖：仅 Blender 自带 Python API；没有联网请求和第三方运行库。
- 源码打包：`python scripts/build_release.py --output-dir <输出目录>`。按 8 文件白名单生成传统插件 ZIP 及 SHA256 校验文件，并检查压缩包与源码一致；不会递归打入缓存和扩展清单。
- 最终包校验：`python scripts/verify_release.py . <最终ZIP路径> <报告输出目录>/release-check.json`。检查最终包并在新目录执行包内模拟回归；报告与测试日志随 Release 发布。
- 模拟测试不验证真实 Blender 的图标、RNA、布局、安装和鼠标交互。发布前应在目标 Blender 版本中检查安装、启用、面板、搜索分类、说明弹窗及禁用/重新启用。

版本变更见 [CHANGELOG.md](CHANGELOG.md)。项目代码采用 [GNU AGPL-3.0 License](LICENSE)。Blender 是 Blender Foundation 的商标，本项目与 Blender Foundation 无关。
