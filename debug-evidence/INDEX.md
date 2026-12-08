# 0.1.3 证据阅读说明

本目录是 0.1.3 公开证据副本，个人本机绝对路径和用户名已替换为 `<local-addon-source>`、`<local-workspace>` 等占位符；官方 URL、源文件哈希、行引用与历史结果保持不变。最终结论以 [验证记录](../VALIDATION.md)、[最终包校验 JSON](https://github.com/regdiliKUN/blender-learning-guide/releases/download/v0.1.3/release-check.json) 和 [31 项测试日志](https://github.com/regdiliKUN/blender-learning-guide/releases/download/v0.1.3/release-check.log) 为准。

## 本次最终复核

0.1.3 入口和两份真实 Blender 测试脚本完成定点只读复核，未发现需修的确定新问题。源码版本为 0.1.3；新增安装脚本已加入 8 文件打包白名单。两个真实脚本通过 Python 3.10 语法解析，但没有运行 Blender，不能记为真实 RNA/安装 PASS。

最终包构建后，在新临时目录运行包内模拟回归，动态发现并执行 31 项：失败 0、错误 0、跳过 0，退出码 0。校验还包括唯一安全路径、精确 8 条目、CRC、各成员与当前源码字节一致、版本、SHA256 sidecar、Python 3.10 语法。逐成员哈希见 release-check.json。

## 文件与时间语义

| 文件 | 用途与限度 |
| --- | --- |
| data-api-audit.md / .json | 全部 72 项教程审查；记录基线中发现的模式误配与死别名，现已修复 |
| raw-source-audit.json | 固定官方源码 URL、内容哈希与操作/属性/枚举定位 |
| tutorial-keymap-evidence.json | 已有官方包中默认键位与界面 Python 文本证据 |
| lifecycle-audit.md / lifecycle-repro.json | **0.1.2 修复前**四项故障复现；bug=true 属于历史基线，非最终包结果 |
| release-audit.md | 真实脚本改进与安装结构专项复核；7 文件/24 项是旧基线，待办已在最终包落实 |
| runtime36-RESULT.md / runtime36-download-evidence.json | 既有 3.6 官方运行包完整性及普通解压失败记录；当时的本机路径已脱敏 |
| blender-3.6.23.sha256 / blender-4.2.0.sha256 | 既有官方校验文本，不是本插件主包的 SHA256 |
| runtime42-extract-evidence.json | 既有 4.2 普通 Python 解压在 open(wb) 的 PermissionError；FAIL 指环境解压失败 |

本目录未包含数 MB 的官方源码缓存、官方运行 ZIP、用户场景或用户偏好。没有重跑历史故障脚本来覆盖原始证据，也没有重复下载/解压 Blender 或改变系统限制。

真实 Blender 3.6.23 / 4.2.0 RNA、最终 ZIP 安装和交互 UI：**BLOCKED / NOT RUN**。正常解压失败的根因没有确认；不归因于杀毒软件，不将部分解压目录当作有效 runtime。
