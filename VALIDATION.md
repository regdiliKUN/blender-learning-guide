# 0.1.5 实机验证记录

验证日期：2026-12-09。对象：Blender 学习指南 0.1.5（93 项教程、8 个分类）。环境：VMware 虚拟机 Windows 10，Blender 5.2.2 LTS，Mesa 26.3.1 llvmpipe 软件渲染（OpenGL 4.6），200% 界面缩放。

| 项目 | 方法 | 结果 |
|---|---|---|
| 真实 RNA | `tests/test_blender.py`，独立用户目录、出厂设置、后台 | 通过：93 项教程、83 个原生命令映射、12 种修改器、19 对属性、两轮启停（首轮发现 5.x 无 `mesh.paint_mask_extract`，已补 `sculpt.paint_mask_extract` 后复测） |
| 最终 ZIP 安装 | `tests/test_install_blender.py`，三个隔离用户目录 | 通过：从 ZIP 读到 (0, 1, 5)，安装并两轮启停 |
| Ctrl+F1 命令按钮 | 时间线“播放”按钮；物体数据页形态键“+” | 分别显示“播放 / 暂停”“形态键”中文说明；动画未开始播放、形态键列表仍为空（未执行操作） |
| Ctrl+F1 未收录按钮 | 顶点组“+” | 显示 Blender 原生名称与描述的通用说明 |
| Ctrl+F1 属性 | 物体属性 Scale X | 显示“物体缩放”说明（0.1.4 行为保持） |
| Ctrl+F1 空白处 | 属性编辑器空白区域 | 显示“这里没有可识别的控件”及用法提示 |
| 剪贴板 | 按 Ctrl+F1 前写入测试文字，按后读取 | 前后一致 |
| Ctrl+F1 下拉菜单项 | “物体”菜单 > Shade Smooth | 无插件弹窗（菜单不转交快捷键），只显示原生英文提示；菜单项仍用右键“说明此控件” |
| 模拟测试 | `python tests/test_mock.py` | 41 项通过 |
| 侧栏面板（正式发布包） | 打开“学习指南”标签；搜索 knife；悬停并点击结果；“物体”菜单 Shade Smooth 右键“说明此控件” | 显示“常用功能：93 项”，8 个分类计数合计 93，两行提示完整；搜到“切割工具”，悬停摘要与详细弹窗正常；右键显示“平滑着色”说明 |
| Blender 3.6.20 | 官方签名 Windows 版；`test_blender.py` + `test_install_blender.py`（正式发布包） | 通过：93 项、83 个原生命令、12 种修改器、19 对属性、两轮启停；ZIP 安装两轮启停 |
| Blender 4.2.9 LTS | 同上 | 通过（同上） |

未覆盖：3.6 与 4.2 只做了后台测试，界面只在 5.2 中实测；4.0/4.1/4.3–4.5 未单独测试；GPU 硬件渲染、多显示器未测。

---

# 0.1.4 实机验证记录

验证日期：2026-12-08。对象：Blender 学习指南 0.1.4（72 项教程、8 个分类）。环境：VMware 虚拟机 Windows 10，Blender 5.2.2 LTS，Mesa 26.3.1 llvmpipe 软件渲染（OpenGL 4.6），200% 界面缩放。

| 项目 | 方式 | 结果 |
| --- | --- | --- |
| 真实 RNA | `tests/test_blender.py`，独立用户目录、出厂设置、后台 | 通过：72 项教程、38 个原生操作映射、8 种修改器、14 对属性、两轮启停 |
| 最终 ZIP 安装 | `tests/test_install_blender.py`，三个隔离用户目录 | 通过：从 ZIP 读到 (0, 1, 4)，安装并两轮启停 |
| 模拟回归 | `python tests/test_mock.py` | 38 项通过 |
| 侧栏面板 | 图形界面，VNC 鼠标键盘 | 分类默认折叠、点标题展开、两行提示不截断、中文正常 |
| 悬停与弹窗 | 悬停“倒角”、点击按钮 | 中文提示与分步弹窗正常；句号不单独成行 |
| 搜索 | 输入 mirror | 筛出“镜像”修改器 |
| Ctrl+F1 | 指着属性面板 Scale X；指着侧栏命令按钮 | 前者显示“物体缩放”说明；后者提示改用右键 |
| 右键“说明此控件” | Scale X、View > Frame Selected、编辑模式 Select > Select Loops > Edge Loops | 分别显示“物体缩放”“聚焦所选内容”“循环选择” |

0.1.3 在 Blender 5.2 上的真实 RNA 测试失败（5.x 无 `mesh.loop_multi_select`），界面里 Edge Loops 只显示英文通用说明；0.1.4 已修复并按上表复测。

未覆盖：Blender 3.6–4.x 本版未实机复测；3D 视图主区域内 Ctrl+F1 不生效属设计（快捷键只注册在“用户界面”键位）；GPU 硬件渲染、多显示器未测。

---

# 0.1.3 全量 debug 与验证记录

验证日期：2026-12-08（Asia/Tokyo）。对象：Blender 学习指南 0.1.3，72 项教程、8 个分类。此处“全量”指现有源码、知识数据和发布结构的审查范围。

## 结论与验证边界

全部源码和知识数据已完成静态审查，发现并修复参数读取失败误配、注销失败丢失资源跟踪、变换模式误配和无效操作别名。最终 ZIP 自带的 **31 项模拟回归通过**，按传统 add-on 的 **8 文件白名单**构建并校验。

**真实 Blender RNA、最终 ZIP 安装和交互 UI 均为 BLOCKED / NOT RUN。** Blender 3.6.23 和 4.2.0 官方运行包已有完整性证据，但正常解压无法创建运行文件，没有可用测试 runtime。本记录不能作为“全量实机 debug 通过”或运行兼容性认证。

## 全量审查与回归覆盖

| 范围 | 执行方式与结果 | 限度 |
| --- | --- | --- |
| 72 条七字段教程、8 分类 | 逐条静态阅读；核对默认键位、概念、操作路径、注意事项；未发现修复项之外的确定知识错误 | 不保证所有自定义键位、未来版本与使用情境 |
| 所有操作映射与语义参数规则 | 对照官方 v3.6.23/v4.2.0 源码和已下载包内 Python 文本；核对操作注册、参数含义与回退；移除不存在的 mesh.merge_by_distance，保留 mesh.remove_doubles | 静态证据不是运行中的 RNA |
| 8 修改器类型、14 对属性 owner+identifier | 官方两版枚举与 RNA 定义逐对核对；图标标识在两版官方图标源中均存在 | 不证明真实图标渲染或属性访问成功 |
| 原控件捕获与说明匹配 | 检查操作/属性精确身份、修改器类型、语义参数、原编辑器和模式传递；禁止读取失败被当作默认教程 | 原生右键菜单鼠标流程未实测 |
| UI 代码 | 检查全部面板 draw、搜索分类、动态 72 操作类、弹窗闭包、换行与宽度计算、工具提示文本 | 中文显示列估算不是像素排版，字体/缩放/窗口效果未观察 |
| 注册/注销全部路径 | 静态检查并故障注入菜单、属性、类清理异常及回滚异常链；31 项 mock 覆盖正常与失败流程 | 模拟资源不是 Blender 的实际生命周期 |
| 发布与安装结构 | 精确白名单、唯一安全 ZIP 路径、CRC、源码字节一致、版本、SHA256、Python 3.10 语法；在新目录运行最终 ZIP 内 mock | ZIP 结构正确不等于实际安装通过 |

31 项测试覆盖知识库结构、全部面板条目、搜索分类、操作 ID、属性所属类型、修改器区分、语义参数合法/非法变体、原菜单捕获后执行、反选回退、中英混排/窄窗口换行、重复启停及注册失败回滚。新增回归覆盖参数 getter 异常、菜单/属性/类注销失败后重试、注册和回滚双重失败、模式捕获及 stale area 回退。

本轮故障注入最初在 0.1.2 基线复现四项问题：参数 getter 抛错仍显示默认教程、菜单移除失败丢跟踪、类注销失败丢跟踪、属性删除失败丢跟踪并中断其他清理。0.1.3 的回归验证覆盖修复后的行为。随附 debug-evidence/lifecycle-repro.json 是**修复前**复现，不是最终包失败；没有重跑覆盖历史证据。

## 0.1.3 修复后的行为

- 读取语义参数前先保存 JSON null 哨兵，只有所有 getter 成功才写入字典；读取失败保留原 RNA 说明并回退。旧调用未传参数的兼容入口仍保留默认处理。
- 捕获原 context.mode，缺失/读取异常使用 UNKNOWN；通过 help_mode 传入解释操作。transform.translate/rotate/resize 只在 VIEW_3D 且 OBJECT / EDIT_MESH 匹配教程；其他实时捕获模式回退。旧 resolver 直接调用的空模式默认保留兼容。
- 菜单 remove 只有成功或 ValueError（回调已不在列表）才清跟踪；其他失败保留菜单引用。属性、类只在成功清理或确认不存在后移除跟踪。
- 注销失败继续尝试其他资源、汇总报错并允许后续重试；注册前先处理残留；注册失败又遇到回滚失败时保留原注册错误和 cleanup cause。
- 清理是 best effort：若菜单移除失败而类清理成功，可能暂留指向未注册操作的回调；此时会明确报错且保留跟踪以便重试，**不能称为已经干净卸载**。

## 交付与证据

插件 ZIP 内精确包含：__init__.py、README.md、LICENSE、CHANGELOG.md、VALIDATION.md、tests/test_mock.py、tests/test_blender.py、tests/test_install_blender.py；统一位于 blender_learning_guide/。不包含扩展清单、缓存、.pyc 或旧 ZIP。

Release 随主包另附 release-check.json / .log，记录最终 ZIP 的实际 SHA256、8 条目逐字节校验、Python 3.10 语法及从最终 ZIP 新解压目录执行的 31 项回归结果。语法检查包含两个未运行的真实 Blender 脚本；语法 PASS 不会被记作真实测试 PASS。

仓库的 debug-evidence/ 保留全量逐项表与结构化证据的公开副本；本机绝对路径已替换为占位符，官方来源 URL、行引用、哈希和历史检查结论保留。该目录不打入安装 ZIP：

- data-api-audit.md / .json：72 项逐条审查与操作/参数/模式结论。
- raw-source-audit.json、tutorial-keymap-evidence.json：官方固定版本 URL、源文件行引用与哈希。
- lifecycle-audit.md、lifecycle-repro.json：0.1.2 基线审查与四项故障复现；编号和旧行号属于修复前源码。
- release-audit.md：真实 RNA 测试、隔离安装脚本及发布要求的专项复核；其中“7 文件/24 项/0.1.2”是当时基线，最终结果以本文和 release-check.json 为准。
- runtime36-RESULT.md、runtime42-extract-evidence.json：已有运行环境阻塞记录。

官方 API 网页访问曾返回 403，未据此推断通过；审查使用官方固定版本 raw 源码及既有官方 ZIP 内文本。例如 [v3.6.23 网格操作注册](https://github.com/blender/blender/blob/v3.6.23/source/blender/editors/mesh/mesh_ops.c)、[v4.2.0 网格操作注册](https://github.com/blender/blender/blob/v4.2.0/source/blender/editors/mesh/mesh_ops.cc)、[v4.2.0 默认键位](https://github.com/blender/blender/blob/v4.2.0/scripts/presets/keyconfig/keymap_data/blender_default.py)、[v4.2.0 legacy 安装操作](https://github.com/blender/blender/blob/v4.2.0/scripts/startup/bl_operators/userpref.py)。完整来源和定位见上述 JSON。

## 真实环境阻塞

| 版本 | 官方 ZIP SHA256 | 既有完整性检查 | RNA / 安装 / UI |
| --- | --- | --- | --- |
| 3.6.23 Windows x64 | e3296eba7eab32c2e5182459ec7614af32224eee2bd32c9d0a08ffd751c54f3b | 与官方校验一致 | BLOCKED / NOT RUN |
| 4.2.0 Windows x64 | b6e72874f8cb5c4ed77f9b03d7f1fde851b9455a7ff02a1e1119c876318ebc65 | 与官方校验一致 | BLOCKED / NOT RUN |

来源：[Blender 3.6 官方目录](https://download.blender.org/release/Blender3.6/)、[Blender 4.2 官方目录](https://download.blender.org/release/Blender4.2/)。运行包不随插件分发；本轮收尾没有重新下载或解压它们。

已有记录中，普通 Expand-Archive、Python zipfile 和 Windows tar 无法创建 .exe、.dll 等文件；Python 在 open(targetpath, "wb") 抛 PermissionError。普通 .ini、.html 写入也曾失败，而 .txt 成功。目录存在 Allow ACL，原因仍未确证，不能归因杀毒软件。部分解压目录和没有可执行文件的 Steam 登记目录不能充当有效安装。没有改安全设置、权限或重命名运行文件来绕过限制。

## 未运行的真实测试与复核方法

以下仅用于将来具备正常官方 runtime 时复核，本次没有执行。使用独立进程、出厂场景和专用临时用户目录，不能在用户正在编辑的场景中运行。

1. 创建一个新的绝对路径临时根目录，以及互不嵌套的空 config/、scripts/、datafiles/ 子目录；在启动 Blender 前将 BLENDER_USER_CONFIG、BLENDER_USER_SCRIPTS、BLENDER_USER_DATAFILES 分别指向它们。
2. RNA 测试：`blender --background --factory-startup --python-exit-code 1 --python <绝对路径>/tests/test_blender.py`。脚本验证全部映射操作的 RNA、语义参数类型/允许值、8 修改器类型、14 对属性、图标、所有捕获元数据及两轮注册/注销。测试物体与 mesh 均在 finally 清理，并恢复原选择和 active。
3. 安装测试另用一组新的空隔离目录：`blender --background --factory-startup --python-exit-code 1 --python <绝对路径>/tests/test_install_blender.py -- <最终ZIP绝对路径> <隔离根绝对路径>`。脚本核对 Blender 实际用户路径、拒绝已有安装、以 overwrite=False 安装，从 ZIP AST 读取版本并验证实际导入位置及两轮启禁。它不保存偏好或场景；测试安装文件留在隔离目录。
4. 每项须退出码 0 且分别输出 BLGUIDE_REAL_BLENDER_OK / BLGUIDE_ZIP_INSTALL_OK 才能记录真实通过。缺少 runtime 的命令错误不是测试结果。
5. 另在独立出厂 UI 中观察面板、搜索、分类、中文详情、窗口缩放、插件工具提示及原生属性/操作右键。后台脚本不能替代鼠标与实际排版观察。

中文悬停仅覆盖插件面板按钮；原生控件通过右键说明。未收录功能回退内置描述；不提供全局原生控件悬停查询。debug 与发布均未改动用户场景、Blender 设置或现有插件。源码及安装包以 MIT 许可证公开发布。
