# 生命周期、异常与上下文匹配专项审查

审查对象：0.1.2 `__init__.py`、`tests/test_mock.py`、`tests/test_blender.py`、README。完整读取交接文件后执行。未修改共享源码与既有测试，未运行 Blender，未接触用户场景或设置。

## 可复现缺陷

以下证据均为使用既有 `AddonTest` fixture 的独立故障注入；属于确定的 Python 控制流与状态管理缺陷，不代表已经在真实 Blender 中观察到相应错误。

复现：`python work/lifecycle_repro.py`；结构化结果：`work/lifecycle-repro.json`。

| 编号 | 触发与结果 | 位置（0.1.2） | 修复建议 |
|---|---|---|---|
| L1 | `MESH_OT_normals_make_consistent.inside` getter 抛 `ReferenceError`。捕获后仍保留有效 `key/kind`，但 `parameters=""`。`_supported_operator_variant` 把空字符串当兼容缺参默认，最终误显示“外侧法线”教程，而参数实际未知。 | `_context_button_metadata` 311–348；`_supported_operator_variant` 357–372 | 对实时捕获错误使用明确的不支持标记（如 JSON `null`），保持原名称/说明但回退原生。区分“旧调用未传参数”与“读取失败”，不要把这两种状态合并。 |
| L2 | `menu.remove` 注入 `RuntimeError`；回调仍在列表，但 `finally` 无条件将 `_button_context_menu` 清空。第二次 `unregister()` 无法重试，遗留回调。 | `_unregister_button_context_menu` 446–454 | 移除成功或确证回调原已不存在时才清空跟踪。未知失败保留跟踪并报告，让后续调用可重试。 |
| L3 | `unregister_class` 对面板类注入 `RuntimeError`；类仍注册，但已先从 `_registered_classes` 弹出。错误被吞掉，后续重试无法清理此类。 | `unregister` 557–562 | 失败时保留类跟踪。区分“已经不存在”和“仍注册但注销失败”，继续处理其他资源并报告未完成清理。 |
| L4 | 删除 `WindowManager.blguide_category` 注入 `RuntimeError`。该属性先被弹出跟踪，错误又中断后续清理，因此第一次留下两属性和74类；修复注入后再次 `unregister()` 仍留下无法追踪的 category。 | `unregister` 553–556 | 先尝试删除再更新跟踪；失败项保留，继续清理其他项，收集并报告错误。 |

四项原始结果中 `bug=true`，L1 返回 `recalculate_normals`；L2 回调数 1/跟踪 false；L3 面板仍注册/跟踪为空；L4 重试后 category 仍存在。

相关约束：若异常清理保留资源，`register()` 必须在重试注册前重试或明确拒绝残留资源，不能只依赖 `_is_registered=False`。注册失败回滚再次失败时，应保留最初错误的异常链，防止替换掉原始原因。

## 逐项检查结果

- `ITEMS`/分类常量：本专项核对数据进入动态类/搜索/弹窗的路径。72项均生成固定类，7字段格式由既有测试覆盖。内容准确性、图标和 RNA 所属的外部事实交由独立数据/API专项核对。
- `_character_columns`、`_wrapped`、`_detail_columns`：检查空段落、中文与全宽字符、组合字符、英文分词、最小宽度、缺少窗口/偏好设置的默认。未发现会影响当前知识库文本的确定额外缺陷。字体宽度仍是近似，实际弹窗、标题宽度、缩放和高度需要真实 UI。
- `_show_detail`：闭包固定捕获 item 和宽度，按摘要/步骤/注意事项分别绘制，不调用建模操作。当前 mock 能检查调用结构，不能证明真实字体或布局表现。
- `_operator_id`：精确 RNA/Python 操作ID转换保留下划线；不使用标签/描述模糊匹配。输入来自 RNA 字符串或内部 StringProperty；未将任意恶意类型输入当作必需支持范围。
- `_context_button_metadata`：在原菜单绘制时捕获 key/label/description/owner/area/kind 和允许的语义参数，执行时不重读瞬时按钮上下文。L1 是读取异常后状态缺失的确定问题；修改器 type 失败导致空类型回退原生，并未错误匹配细分教程。
- `_context_subject`：单纯返回兼容五字段视图，无独立状态。
- `_supported_operator_variant`：严格比较类型和值，可拒绝非法 JSON、非字典、布尔冒充枚举。空参数兼容默认本身按既有契约保留；需要结合L1区分失败状态。
- `_resolve_context_help`：精确操作ID、修改器type、owner+property匹配；变换只在原 VIEW_3D 匹配；未知控件保留原描述。不从后续活动按钮选择教程。完整模式/参数语义在独立专项核查。
- `BLGUIDE_OT_explain_context_button`、`_draw_button_context_menu`：8项 StringProperty 与 metadata字段一致，SKIP_SAVE，不注册全局快捷键。只有捕获到kind才添加说明入口；执行只弹窗。
- `_register_button_context_menu`：先保存菜单对象再append，append后抛错仍有清理目标，既有测试覆盖该情形。菜单类型不存在时按README约定跳过入口。
- `_make_help_operator`、动态 `_HELP_CLASSES`：每类闭包绑定对应item，`__module__`和`bl_idname`正确，不修改场景。
- `BLGUIDE_PT_learning_panel.draw`：搜索和分类对全部数据过滤，保留数据顺序，空结果有提示；不使用3.6不支持的placeholder参数。`op`赋值未使用仅为风格问题，不当作缺陷。
- `register`/`unregister`：正常重复启停、前段类注册失败、属性定义失败、末段菜单append失败已有测试；注销失败路径新发现L2–L4。
- `tests/test_blender.py`：确实检查真实RNA注册、图标、菜单捕获和两次启停，并只在隔离进程factory场景添加/删除测试物体；其脚本存在不等于已运行通过。不能将其替代实际安装和鼠标右键行为。
- 脚本重载：没有把“未先unregister便直接importlib.reload”认定为本插件保证的行为，未扩大成热重载功能需求。常规禁用/启用流程在修复后的最终测试中仍需检查。

## 限制与结论

本专项完成只读审查与4项独立复现。尚未修改任何共享文件。真实 Blender RNA/原生右键菜单/字体布局/安装不能由这些mock结果确认；交接记录中的普通解压PermissionError阻塞仍有效，不重复下载或尝试绕开系统限制。
