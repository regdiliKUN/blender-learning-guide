"""Blender Learning Guide: searchable Chinese explanations for Blender tools."""

bl_info = {
    "name": "Blender Learning Guide（中文学习指南）",
    "author": "Blender Learning Guide contributors",
    "version": (0, 1, 5),
    "blender": (3, 6, 0),
    "location": "3D 视图 → 侧栏 N → 学习指南",
    "description": "通过悬停提示、Ctrl+F1 和分步弹窗学习 Blender 常用功能",
    "category": "3D View",
}

import ast
import bpy
import json
import re
import unicodedata
from bpy.props import BoolVectorProperty, EnumProperty, StringProperty

# id, group, label, icon, summary, steps, notes
ITEMS = [
    # 基础操作
    ("select_all", "基础操作", "全选 / 取消全选", "RESTRICT_SELECT_OFF", "选择当前模式下可编辑的全部元素。", "在物体模式或编辑模式中按 A 全选；按 Alt+A 取消选择。", "检查当前模式，避免误以为网格元素和物体会同时被选中。"),
    ("move", "基础操作", "移动", "EMPTY_SINGLE_ARROW", "改变所选物体或元素的位置。", "启动移动后拖动鼠标；按 X、Y 或 Z 限制到对应轴，也可直接输入数值。", "物体模式移动物体，编辑模式移动网格本身。"),
    ("rotate", "基础操作", "旋转", "ORIENTATION_GIMBAL", "绕指定轴旋转所选内容。", "启动旋转后拖动；按 X、Y 或 Z 锁定轴，输入角度可精确旋转。", "编辑模式中的旋转会直接改变网格形状和朝向。"),
    ("scale", "基础操作", "缩放", "ORIENTATION_LOCAL", "改变所选内容的大小。", "启动缩放后拖动；按轴键限制方向，或输入数值控制比例。", "物体缩放未应用时，修改器、倒角和物理模拟可能受影响。"),
    ("pivot_point", "基础操作", "变换枢轴点", "PIVOT_CURSOR", "设置旋转与缩放围绕哪个位置进行。", "打开 3D 视图标题栏中的枢轴菜单，选择中点、活动元素、游标或其他枢轴。", "枢轴点改变变换中心，不会移动物体原点。"),
    ("transform_orientation", "基础操作", "变换方向", "ORIENTATION_GLOBAL", "决定移动、旋转、缩放所使用的坐标方向。", "在 3D 视图标题栏选择全局、局部、法线、视图或自定义方向。", "局部方向跟随物体旋转；法线方向适合沿表面进行编辑。"),
    ("apply_transform", "基础操作", "应用变换", "OBJECT_ORIGIN", "把位置、旋转或缩放写入物体数据，并重置相应变换值。", "物体模式选择物体，按 Ctrl+A 并选择要应用的变换类型。", "应用缩放常用于让倒角和布尔结果更稳定；应用操作难以直接恢复。"),
    ("duplicate", "基础操作", "复制物体", "DUPLICATE", "创建所选物体的副本并进入移动状态。", "选择物体后按 Shift+D 移动副本；右键或 Esc 可取消位移并留在原位。", "Alt+D 创建共享网格数据的关联副本。"),
    ("undo_redo", "基础操作", "撤销与重做", "LOOP_BACK", "返回上一步操作，或重新执行已撤销的操作。", "按 Ctrl+Z 撤销；按 Ctrl+Shift+Z 重做。", "保存文件后仍可撤销有限步操作；关键节点建议另存版本。"),
    ("search_menu", "基础操作", "搜索 Blender 命令", "VIEWZOOM", "按名称快速查找当前上下文可用的操作。", "将鼠标放在目标编辑器中，按 F3 输入命令关键词并选择结果。", "搜索会依据当前编辑器和模式筛选可用操作。"),
    ("add_mesh", "基础操作", "添加网格物体", "MESH_CUBE", "在 3D 游标位置新建立方体、球体、圆柱等基础网格。", "物体模式按 Shift+A，选择网格和具体形状；随后在左下角操作面板调整尺寸和分段。", "新物体出现在 3D 游标处；操作面板在做下一步操作后就无法再调。"),
    ("delete", "基础操作", "删除", "X", "删除所选物体，或删除编辑模式中所选的顶点、边、面。", "物体模式按 X 或 Delete 删除物体；编辑模式按 X 后选择删除顶点、边、面或只删面。", "删除顶点会连带删除相邻的边和面；只想合并表面时改用溶解。"),
    ("cursor_snap", "基础操作", "3D 游标与吸附菜单", "PIVOT_CURSOR", "3D 游标决定新物体的位置，也可作为旋转缩放的中心。", "Shift+右键放置游标；按 Shift+S 打开吸附菜单，可把游标移到所选、把所选移到游标，或游标归位。", "Shift+C 会把游标归到世界中心并框显全部内容。"),
    ("snapping", "基础操作", "吸附", "SNAP_ON", "移动、旋转、缩放时让对象对齐到网格增量、顶点、边或面。", "点 3D 视图顶部的磁铁图标开启，旁边下拉菜单选择吸附目标；变换时按住 Ctrl 临时切换吸附。", "吸附到面时常配合“对齐旋转到目标”；不需要时记得关掉磁铁，避免移动跳格。"),
    ("proportional_edit", "基础操作", "衰减编辑", "PROP_ON", "移动一个点时，周围的点按距离跟着平滑变化，适合调大形。", "按 O 开启或点顶部的衰减图标；变换过程中滚动滚轮调整影响范围，旁边菜单选衰减曲线。", "影响范围可能大到看不见的部分；“仅相连项”可避免影响分离的部件。"),
    # 网格编辑
    ("edit_mode", "网格编辑", "编辑模式", "EDITMODE_HLT", "直接编辑物体网格的顶点、边和面。", "选中网格物体后按 Tab 切换；使用 1、2、3 切换顶点、边、面选择。", "这些数字键在主键盘上切换选择模式；小键盘数字用于视图。"),
    ("extrude", "网格编辑", "挤出区域", "FACESEL", "拉出新的顶点、边或面，同时保留与原网格的连接。", "选择元素后按 E 挤出；移动鼠标或输入距离，点击确认。", "面挤出可沿法线拉伸；右键取消位移时新几何仍留在原位置。"),
    ("inset", "网格编辑", "内插面", "MOD_SOLIDIFY", "在选中的面内部创建边框，可制作凹槽、面板和边框结构。", "选中面后按 I，拖动或输入宽度；按 I 可切换单独内插。", "边界附近空间不足时，宽度过大会产生重叠。"),
    ("bevel", "网格编辑", "倒角", "MOD_BEVEL", "在边或顶点间建立过渡面，软化锐利轮廓或增加支撑边。", "边倒角使用 Ctrl+B，顶点倒角使用 Ctrl+Shift+B；滚轮增加分段，输入数值调整宽度。", "注意应用缩放；倒角宽度过大可能重叠或挤压网格。"),
    ("loop_cut", "网格编辑", "环切并滑移", "MESH_GRID", "沿网格环线添加切线，并快速调整新边的位置。", "在编辑模式按 Ctrl+R，将鼠标移到网格上预览，滚轮增减切线后点击确认。", "三角面、极点或复杂拓扑可能中断环线。"),
    ("subdivide", "网格编辑", "细分网格", "MESH_GRID", "把选中的边或面分成更多网格元素。", "编辑模式选中元素后右键，选择细分；随后可从操作面板调整切割数。", "细分增加几何密度，但不会自动平滑外轮廓。"),
    ("merge_by_distance", "网格编辑", "按距离合并", "AUTOMERGE_ON", "合并彼此靠近的重合顶点，清理重复点并焊接接缝。", "编辑模式选择顶点，按 M 并选按距离；调整操作面板中的阈值。", "阈值过大会把本来分离的薄层或细节也合并。"),
    ("dissolve", "网格编辑", "溶解元素", "X", "移除顶点、边或面，同时尽量保留周围表面。", "选中元素后按 X，选择溶解顶点、边或面。", "溶解边会把相邻区域合成较大的面，检查是否产生扭曲。"),
    ("fill_face", "网格编辑", "创建面", "FACESEL", "用边界顶点填充一个面。", "选择闭合边界的顶点或边后按 F；也可用网格菜单中的填充命令。", "非平面边界可能生成扭曲面；大孔洞可使用网格填充或网格桥接。"),
    ("bridge_edge_loops", "网格编辑", "桥接边循环", "MOD_SKIN", "在两个边界环之间连接并创建面。", "选择两圈对应的边界边，在边菜单中选择桥接边循环。", "两侧边数最好一致；必要时在操作面板调整扭转与分段。"),
    ("recalculate_normals", "网格编辑", "重新计算法线", "NORMALS_FACE", "统一选中表面的朝向，修复部分面朝内导致的显示或布尔问题。", "编辑模式全选网格，按 Shift+N 重新计算外侧法线。", "开放网格或自相交网格可能让“外侧”判断不符合预期。"),
    ("separate", "网格编辑", "分离网格", "UNLINKED", "把所选网格元素拆成新的物体。", "编辑模式选中顶点、边或面，按 P 并选择分离方式。", "按材质或松散部分分离也可从该菜单执行。"),
    ("loop_select", "网格编辑", "循环选择", "EDGESEL", "沿边或面环快速选择一整圈拓扑。", "编辑模式按住 Alt 并左键单击边；Shift+Alt 可添加到当前选择。", "拓扑转折和三角面会影响循环选择的路线。"),
    ("knife", "网格编辑", "切割工具", "MESH_DATA", "在面上自由画线切出新的边和顶点。", "编辑模式按 K，依次点击切割点，按 Enter 或空格确认；按 C 约束角度，按 Z 切穿背面。", "切割线容易产生三角面和 N 边形，切完检查拓扑。"),
    ("spin", "网格编辑", "旋绕", "MOD_SCREW", "把所选轮廓绕 3D 游标旋转复制，生成碗、瓶子等回转体。", "编辑模式选中轮廓，使用旋绕工具或网格菜单中的旋绕；在操作面板调整角度、步数和轴。", "旋转中心和轴向取决于 3D 游标和视图方向；首尾重合时需要按距离合并。"),
    ("rip", "网格编辑", "断离", "MOD_EDGESPLIT", "把所选顶点或边从相邻的面上撕开，形成开口。", "编辑模式选中顶点或边，按 V 后移动鼠标；Alt+V 断离并填充。", "断离后会出现重叠顶点，看起来没变化，移动后才可见。"),
    ("edge_slide", "网格编辑", "边滑移", "EDGESEL", "让所选边或顶点沿相邻边滑动，不改变外轮廓。", "编辑模式选中边后连按两次 G，移动鼠标滑动；按 E 切换均匀滑移。", "只能沿已有的边滑动；遇到三角面或极点时方向可能不符合预期。"),
    ("shrink_fatten", "网格编辑", "法向缩放", "MOD_SOLIDIFY", "让所选面沿各自法线方向整体鼓起或收缩。", "编辑模式选中面后按 Alt+S，拖动鼠标或输入距离。", "法线方向错误时结果会反向；先重新计算法线。"),
    ("tris_quads", "网格编辑", "三角面与四边面互转", "MOD_TRIANGULATE", "把所选三角面合并成四边面，或把面拆成三角面。", "编辑模式选中面，Alt+J 三角面转四边面，Ctrl+T 四边面转三角面。", "转换结果取决于面角度阈值，复杂区域需要手动整理。"),
    # 雕刻
    ("sculpt_mode", "雕刻", "雕刻模式", "SCULPTMODE_HLT", "使用笔刷在模型表面塑形，无需逐个编辑顶点。", "选中雕刻网格，在模式菜单切换到雕刻模式；选择笔刷并拖动。", "增加网格密度可提升细节表现，但也会增加内存和计算开销。"),
    ("sculpt_draw", "雕刻", "绘制笔刷", "BRUSH_DATA", "沿笔触增加或减少表面体积，适合塑造基础形体。", "选择绘制类笔刷并拖动；按住 Ctrl 通常反转笔刷效果。", "先用较低强度塑造大形，再逐步增加细节。"),
    ("sculpt_clay", "雕刻", "黏土笔刷", "BRUSH_DATA", "以类似堆叠黏土的方式增加体块，适合塑造肌肉和大形。", "用较大的半径沿体块方向短笔触绘制；可配合平滑笔刷整理表面。", "注意观察整体轮廓，避免只堆积局部凸起。"),
    ("sculpt_smooth", "雕刻", "平滑笔刷", "BRUSH_DATA", "减弱表面凹凸和笔触痕迹，使邻近顶点分布更均匀。", "按住 Shift 暂时平滑，或选用平滑笔刷并拖动。", "过度平滑会损失边缘、肌肉分界和小细节。"),
    ("sculpt_grab", "雕刻", "抓取笔刷", "BRUSH_DATA", "移动一片表面区域以调整轮廓和体块位置。", "选择抓取笔刷，在希望移动的区域拖动；调整半径控制影响范围。", "适合调整大形，不适合直接雕刻锐利的局部细节。"),
    ("sculpt_mask", "雕刻", "遮罩", "MOD_MASK", "保护被遮罩的区域，让笔刷主要影响未遮罩部分。", "选择遮罩笔刷在模型上绘制；使用遮罩菜单中的清除遮罩（默认 Alt+M）清除可见区域的遮罩。", "遮罩会限制雕刻但不会隐藏几何；反转遮罩可从遮罩菜单操作。"),
    ("sculpt_face_sets", "雕刻", "面组", "FACE_MAPS", "将网格区域分组，帮助隔离、隐藏或组织雕刻区域。", "使用绘制面组工具标记区域；在面组菜单中创建、编辑或显示面组。", "面组是区域标记，不会把网格分离成独立物体。"),
    ("sculpt_dyntopo", "雕刻", "动态拓扑", "MOD_DECIM", "雕刻时根据笔刷影响动态增加或重排局部网格。", "在雕刻模式启用动态拓扑，选择细节类型和细节尺寸后开始雕刻。", "会改变拓扑，可能丢失 UV、形态键或多分辨率信息；先保存副本。"),
    ("sculpt_voxel_remesh", "雕刻", "体素重构", "MOD_REMESH", "按统一体素尺寸重新构建网格，清理拉伸拓扑并连接相邻部分。", "在雕刻模式设置体素尺寸，使用重构命令生成新网格。", "体素尺寸越小细节越多，速度和内存开销也越高。"),
    ("sculpt_symmetry", "雕刻", "雕刻对称", "MOD_MIRROR", "在指定轴的两侧同步应用雕刻笔触。", "在工具设置或顶部工具栏打开 X、Y 或 Z 对称。", "对称中心通常参考物体原点；先确认模型中心和朝向。"),
    ("sculpt_mask_extract", "雕刻", "遮罩提取", "MOD_SOLIDIFY", "从遮罩区域生成新的壳体或分离部件。", "绘制遮罩后在遮罩菜单中选择遮罩提取；按需要启用实体提取，随后调节生成的实体化修改器。", "提取结果可能需要边界整理、平滑或重新网格化。"),
    # 修改器
    ("modifier_subdivision", "修改器", "细分曲面", "MOD_SUBSURF", "通过细分和平滑网格生成圆润表面。", "物体模式添加细分曲面修改器；调节视图级别和渲染级别。", "支撑边或边折痕控制硬边；级别提高会显著增加多边形数量。"),
    ("modifier_mirror", "修改器", "镜像", "MOD_MIRROR", "沿物体局部坐标轴生成对称几何。", "添加镜像修改器，选择轴并按需要启用合并或夹紧选项。", "镜像平面通常经过物体原点；指定镜像物体时则使用该物体的位置和局部轴。"),
    ("modifier_solidify", "修改器", "实体化", "MOD_SOLIDIFY", "为单层表面添加厚度并生成侧壁。", "添加实体化修改器，调节厚度和偏移；必要时检查法线方向。", "厚度过大会导致自相交；应用缩放有助于保持厚度一致。"),
    ("modifier_bevel", "修改器", "倒角修改器", "MOD_BEVEL", "以非破坏性方式给选定边增加倒角。", "添加倒角修改器，设置宽度和分段数，再限制影响边的方式。", "修改器顺序会改变结果；检查物体缩放和重叠几何。"),
    ("modifier_boolean", "修改器", "布尔", "MOD_BOOLEAN", "用另一个物体对目标做并集、差集或交集。", "给目标添加布尔修改器，指定对象并选择运算类型。", "尽量使用封闭且无自交的网格；复杂情况可测试精确求解器。"),
    ("modifier_remesh", "修改器", "重构网格", "MOD_REMESH", "重新采样网格拓扑，可生成均匀网格或雕刻体块。", "添加重构修改器并调节网格尺寸或模式。", "会改变拓扑密度；保留原始网格副本以便回退。"),
    ("modifier_decimate", "修改器", "精简", "MOD_DECIM", "减少网格面数以降低复杂度或准备导出。", "添加精简修改器，在塌陷模式调整比例，并观察结果面数和轮廓变化。", "精简比例过低会破坏轮廓、UV 接缝和细节。"),
    ("modifier_armature", "修改器", "骨架变形", "MOD_ARMATURE", "利用骨架姿势驱动物体网格变形。", "添加骨架修改器并指定骨架对象；检查顶点组与骨骼名称对应关系。", "绑定通常还需要自动权重或手动权重绘制。"),
    ("modifier_order", "修改器", "修改器顺序", "SORT_ASC", "按堆栈顺序依次计算修改器，前后顺序会改变模型结果。", "在修改器面板拖动条目，或使用上移和下移按钮。", "例如镜像、细分、倒角的排列方式会明显改变拓扑和边缘。"),
    ("modifier_array", "修改器", "阵列", "MOD_ARRAY", "按固定间隔重复复制物体，制作链条、栏杆、台阶等。", "添加阵列修改器，设置数量，并用相对偏移、固定偏移或偏移物体控制间距。", "开启合并可焊接相邻副本的接缝；配合曲线修改器可沿路径排列。"),
    ("modifier_shrinkwrap", "修改器", "缩裹", "MOD_SHRINKWRAP", "把网格吸附贴合到另一个物体表面。", "添加缩裹修改器，指定目标物体，选择最近表面点或投射等方式。", "贴合后可能穿插或起伏不均；可用偏移和顶点组限制影响区域。"),
    ("modifier_weld", "修改器", "焊接", "AUTOMERGE_OFF", "以非破坏方式合并距离很近的顶点。", "添加焊接修改器，调节距离阈值，观察顶点数变化。", "阈值过大会合并不该合并的细节；需要永久合并时再应用修改器。"),
    ("modifier_lattice", "修改器", "晶格", "MOD_LATTICE", "用简单的晶格控制框整体变形高面数模型。", "添加晶格物体并包住模型，给模型添加晶格修改器并指定该晶格，再编辑晶格的点。", "晶格分辨率越高控制越细，但越难整体调形。"),
    ("modifier_apply", "修改器", "应用修改器", "CHECKMARK", "把修改器的结果写入网格数据，并移除该修改器。", "在修改器标题栏的下拉菜单选择应用，或鼠标指着修改器按 Ctrl+A。", "应用后无法再调参数；修改器排在上面的先应用，顺序会影响结果。"),
    # 物体与数据
    ("object_join", "物体与数据", "合并物体", "AUTOMERGE_ON", "将多个同类型物体合并到活动物体中。", "物体模式先选要合并的对象，最后选活动目标，按 Ctrl+J。", "这只合并物体数据；需要焊接重合顶点时还要在编辑模式按距离合并。"),
    ("object_parent", "物体与数据", "设置父级", "OUTLINER_OB_GROUP_INSTANCE", "建立父子层级，让子物体跟随父物体变换。", "先选子物体，最后选父物体，按 Ctrl+P 并选择父级类型。", "清除父级可用 Alt+P；父级类型影响变换和骨骼变形方式。"),
    ("object_origin", "物体与数据", "设置物体原点", "OBJECT_ORIGIN", "移动物体的原点，影响旋转、缩放和修改器坐标。", "打开物体菜单的设置原点选项，选择几何中心、游标或其他位置。", "移动原点与移动网格不同；确认所需坐标系和枢轴设置。"),
    ("object_shade_smooth", "物体与数据", "平滑着色", "SHADING_SOLID", "在面与面之间平滑插值法线，让物体看起来更圆润。", "选择物体后右键选择平滑着色，或从物体菜单设置。", "不会增加几何细节；保留硬边时可设置按角度平滑。"),
    ("object_convert", "物体与数据", "转换物体类型", "FILE_REFRESH", "将对象转换成另一种类型或将程序化结果写入网格。", "物体模式使用物体菜单中的转换选项，选择目标类型。", "转换可能失去原类型的可编辑参数；建议先复制备份。"),
    ("object_hide", "物体与数据", "隐藏与显示", "HIDE_OFF", "暂时隐藏选中的物体，减少视图干扰。", "物体模式按 H 隐藏所选物体；按 Alt+H 显示当前视图层中临时隐藏的对象。", "被排除或关闭可见性的集合仍需在 Outliner 中恢复显示。"),
    ("collection", "物体与数据", "集合", "OUTLINER_COLLECTION", "将物体组织到集合中，便于管理、隐藏和场景分组。", "在 Outliner 创建集合，再移动对象；也可用 M 快捷菜单移动所选对象。", "对象可链接到多个集合；隐藏集合会影响其包含对象的可见性。"),
    # 视图与选择
    ("frame_selected", "视图与选择", "聚焦所选内容", "ZOOM_SELECTED", "将视图中心和缩放对准当前选中内容。", "选中物体后按小键盘句点，或使用视图菜单中的聚焦所选。", "若视角异常，可先选中要查看的对象再执行。"),
    ("frame_all", "视图与选择", "框显场景全部内容", "HOME", "缩放视图以显示场景中可见物体。", "在 3D 视图按 Home，或打开视图菜单选择框显全部。", "隐藏物体通常不会计入可见范围。"),
    ("camera_view", "视图与选择", "相机视图", "CAMERA_DATA", "从活动相机角度查看画面构图和渲染边界。", "在 3D 视图按小键盘 0 切换相机视图。", "NumPad 0 用于视图切换；主键盘数字行为取决于键位设置。"),
    ("view_local", "视图与选择", "局部视图", "HIDE_OFF", "暂时只显示选中物体，方便单独编辑或检查。", "选中对象后按小键盘斜杠进入局部视图，再按一次退出。", "局部视图只改变视图显示，不会移动或删除物体。"),
    ("xray", "视图与选择", "透视选择", "XRAY", "允许隔着表面选择后方的网格元素。", "在 3D 视图切换 X 光，或按 Alt+Z；再框选所需元素。", "关闭后只选择可见表面；实心和线框显示也会影响选择体验。"),
    ("wireframe", "视图与选择", "线框显示", "SHADING_WIRE", "以网格线框显示物体，便于观察拓扑和内部结构。", "在视图着色菜单选择线框，或用 Z 打开着色饼菜单。", "线框显示方式不改变物体几何。"),
    ("selection_modes", "视图与选择", "顶点 / 边 / 面选择", "EDITMODE_HLT", "切换编辑模式中选择网格顶点、边或面的方式。", "编辑模式按主键盘 1、2、3 切换；Shift 可组合多种选择方式。", "数字键行为可在首选项的键位映射中修改。"),
    ("view_navigate", "视图与选择", "视图旋转、平移、缩放", "VIEW3D", "改变观察角度，不会移动任何物体。", "按住鼠标中键拖动旋转视图，Shift+中键平移，滚轮缩放；小键盘 1、3、7 切到前、右、顶视图。", "没有中键的鼠标可在偏好设置 > 输入里开启“模拟三键鼠标”。"),
    ("box_select", "视图与选择", "框选与刷选", "SELECT_SET", "拖出矩形或用圆形笔刷一次选中多个物体或元素。", "按 B 拖出矩形框选；按 C 用圆形刷选，滚轮调大小，右键或 Esc 结束。", "未开启透视时只能选中可见的元素；Shift 加选，Ctrl 减选。"),
    ("select_linked", "视图与选择", "选择相连项", "LINKED", "选中与当前元素连在一起的整块网格。", "编辑模式鼠标指着某块网格按 L，或先选一部分再按 Ctrl+L。", "接缝、锐边等分界设置会影响选择范围，可在操作面板里调整。"),
    # 材质与渲染
    ("material_slot", "材质与渲染", "材质槽", "MATERIAL", "管理物体所引用的材质，并指定面使用哪个材质。", "在材质属性新建或选择材质；编辑模式可为所选面分配材质槽。", "材质槽是物体与材质数据的引用关系。"),
    ("material_preview", "材质与渲染", "材质预览", "MATERIAL_DATA", "在视图中预览材质、纹理与基本灯光效果。", "点击视图右上角材质预览着色球，等待着色器编译。", "复杂场景预览较慢；切换到实体模式可提升视图速度。"),
    ("render_preview", "材质与渲染", "渲染预览", "SHADING_RENDERED", "在视口中近似显示当前渲染引擎的灯光与材质结果。", "切换到渲染着色模式并确认活动相机、世界和灯光设置。", "实时渲染会使用显卡或处理器资源；性能取决于场景复杂度。"),
    ("render_image", "材质与渲染", "渲染图像", "RENDER_STILL", "根据当前相机、渲染器与输出设置生成单帧图像。", "确认活动相机、分辨率和输出路径，按 F12 开始渲染。", "渲染完成后需保存图像；保存 .blend 不会自动保存渲染结果。"),
    ("render_engine", "材质与渲染", "渲染引擎", "SCENE", "决定场景使用哪种渲染方法和功能集。", "在渲染属性中选择实时或路径追踪引擎，再检查对应采样和光照选项。", "切换引擎可能改变材质节点和渲染效果。"),
    ("world_shader", "材质与渲染", "世界背景", "WORLD", "设置场景环境颜色、环境纹理和照明来源。", "打开世界属性，修改颜色或连接环境纹理节点。", "世界背景也会影响金属、玻璃等材质的反射外观。"),
    ("color_management", "材质与渲染", "色彩管理", "COLOR", "控制渲染图像的显示变换、曝光和对比度。", "在属性编辑器的渲染属性 → 色彩管理中调整视图变换和曝光。", "色彩管理影响显示结果，不会直接改动物体材质或灯光能量。"),
    ("uv_unwrap", "材质与渲染", "UV 展开", "GROUP_UVS", "将三维表面映射为二维坐标，以便绘制或使用贴图。", "编辑模式标记接缝，选择面后按 U 并选择展开方式。", "检查 UV 拉伸、重叠与纹理空间利用率。"),
    ("mark_seam", "材质与渲染", "标记缝合边", "UV_DATA", "告诉 UV 展开从哪些边剪开，像裁衣服的剪口。", "编辑模式选中边，右键或 U 菜单选择标记缝合边；清除时选择清除缝合边。", "缝合边放在不显眼的位置；缝太少会拉伸，太多会让贴图碎块过多。"),
    ("uv_smart_project", "材质与渲染", "智能 UV 投射", "UV", "按面角度自动分块展开 UV，不需要手动标缝合边。", "编辑模式全选面，按 U 选择智能 UV 投射，调整角度限制和岛间距。", "适合硬表面和快速烘焙；分块多、接缝位置不可控，角色贴图更适合手动标缝。"),
    # 动画与绑定
    ("keyframe", "动画与绑定", "插入关键帧", "KEY_HLT", "记录当前帧的物体或属性状态，以便后续插值动画。", "移动时间线播放头，在需要动画的属性上按 I 或悬停属性后按 I。", "确认要记录的位置、旋转、缩放或属性已启用关键帧。"),
    ("play_animation", "动画与绑定", "播放 / 暂停", "PLAY", "从当前帧开始预览时间线上已有动画。", "在时间线或 3D 视图按空格键播放，再按空格暂停。", "播放速度受场景复杂度和视口性能影响。"),
    ("timeline", "动画与绑定", "时间线", "TIME", "显示当前帧、关键帧标记和动画播放范围。", "拖动播放头切换帧；在时间线上右键可管理关键帧。", "帧率和起止帧在输出属性中设置。"),
    ("armature_pose", "动画与绑定", "姿态模式", "ARMATURE_DATA", "通过移动骨骼控制已绑定角色或网格的姿势。", "选择骨架切换到姿态模式；选骨骼后使用移动、旋转或缩放。", "姿态变形依赖权重和骨架修改器设置。"),
    ("parent_armature", "动画与绑定", "绑定到骨架", "ARMATURE_DATA", "把网格与骨架连接，使骨骼动画可以驱动网格变形。", "先选网格，再选骨架，按 Ctrl+P 并选择自动权重或其他绑定方式。", "检查权重结果和修改器顺序；复杂关节常需要手动修权重。"),
    ("shape_key", "动画与绑定", "形态键", "SHAPEKEY_DATA", "保存同一网格的不同形状，可用于表情、口型和局部变形。", "在物体数据属性添加基础形态键和形态键，再编辑目标形状并调整数值。", "形态键通常要求顶点数量及顺序保持一致。"),
    ("graph_editor", "动画与绑定", "曲线编辑器", "GRAPH", "以曲线方式查看和调整动画属性随时间变化的规律。", "在图表编辑器选择关键帧，拖动控制点或曲线调整速度变化。", "插值、手柄类型和曲线斜率都会影响动画节奏。"),
]

CATEGORIES = list(dict.fromkeys(item[1] for item in ITEMS))
CATEGORY_IDS = {
    "BASIC": "基础操作",
    "MESH": "网格编辑",
    "SCULPT": "雕刻",
    "MODIFIERS": "修改器",
    "OBJECT_DATA": "物体与数据",
    "VIEW_SELECTION": "视图与选择",
    "MATERIAL_RENDER": "材质与渲染",
    "ANIMATION_RIGGING": "动画与绑定",
}
# Use static, persistent enum items: Blender does not support a string default
# with a dynamic items callback. ASCII identifiers remain stable when category
# labels or their display order change.
CATEGORY_ITEMS = tuple(
    [("ALL", "全部分类", "显示所有分类")]
    + [(identifier, name, f"只显示{name}") for identifier, name in CATEGORY_IDS.items()]
)


# English names as shown in Blender's default (English) interface, so the
# search box also finds a guide by the menu or tool name a tutorial uses.
ENGLISH_TERMS = {
    "select_all": "select all none deselect", "move": "move grab translate", "rotate": "rotate",
    "scale": "scale resize", "pivot_point": "pivot point", "transform_orientation": "transform orientation global local normal",
    "apply_transform": "apply transform location rotation scale", "duplicate": "duplicate objects linked",
    "undo_redo": "undo redo history", "search_menu": "menu search operator search f3",
    "edit_mode": "edit mode tab", "extrude": "extrude region", "inset": "inset faces", "bevel": "bevel edges vertices",
    "loop_cut": "loop cut and slide", "subdivide": "subdivide", "merge_by_distance": "merge by distance remove doubles weld",
    "dissolve": "dissolve vertices edges faces", "fill_face": "fill new face from edges",
    "bridge_edge_loops": "bridge edge loops", "recalculate_normals": "recalculate outside normals flip",
    "separate": "separate selection loose parts", "loop_select": "loop select edge loops select loops",
    "sculpt_mode": "sculpt mode", "sculpt_draw": "draw brush", "sculpt_clay": "clay strips brush",
    "sculpt_smooth": "smooth brush", "sculpt_grab": "grab brush", "sculpt_mask": "mask brush clear mask",
    "sculpt_face_sets": "face sets", "sculpt_dyntopo": "dynamic topology dyntopo", "sculpt_voxel_remesh": "voxel remesh",
    "sculpt_symmetry": "symmetry mirror sculpt", "sculpt_mask_extract": "mask extract",
    "modifier_subdivision": "subdivision surface subsurf modifier", "modifier_mirror": "mirror modifier",
    "modifier_solidify": "solidify modifier thickness", "modifier_bevel": "bevel modifier",
    "modifier_boolean": "boolean modifier union difference intersect", "modifier_remesh": "remesh modifier",
    "modifier_decimate": "decimate modifier collapse", "modifier_armature": "armature modifier",
    "modifier_order": "modifier stack order", "object_join": "join objects", "object_parent": "parent set clear parent",
    "object_origin": "set origin", "object_shade_smooth": "shade smooth flat auto smooth",
    "object_convert": "convert to mesh", "object_hide": "hide unhide show hidden", "collection": "collection outliner move to collection",
    "frame_selected": "frame selected view selected", "frame_all": "frame all view all home", "camera_view": "camera view",
    "view_local": "local view isolate", "xray": "x-ray xray toggle", "wireframe": "wireframe shading",
    "selection_modes": "vertex edge face select mode", "material_slot": "material slot assign",
    "material_preview": "material preview shading", "render_preview": "rendered viewport shading",
    "render_image": "render image f12", "render_engine": "render engine eevee cycles workbench",
    "world_shader": "world background environment hdri", "color_management": "color management view transform exposure filmic agx",
    "uv_unwrap": "uv unwrap seams", "keyframe": "insert keyframe", "play_animation": "play animation playback",
    "timeline": "timeline frame", "armature_pose": "pose mode armature", "parent_armature": "armature deform automatic weights",
    "shape_key": "shape keys", "graph_editor": "graph editor f-curve curves",
    "add_mesh": "add mesh cube uv sphere cylinder plane primitive shift+a", "delete": "delete vertices edges faces only faces",
    "cursor_snap": "3d cursor snap cursor to selected selection to cursor shift+s", "snapping": "snap snapping increment vertex face magnet",
    "proportional_edit": "proportional editing falloff connected only", "knife": "knife tool cut",
    "spin": "spin lathe screw", "rip": "rip vertices fill", "edge_slide": "edge slide vertex slide",
    "shrink_fatten": "shrink fatten alt+s", "tris_quads": "triangulate faces tris to quads triangles",
    "modifier_array": "array modifier", "modifier_shrinkwrap": "shrinkwrap modifier", "modifier_weld": "weld modifier merge",
    "modifier_lattice": "lattice modifier", "modifier_apply": "apply modifier",
    "view_navigate": "orbit pan zoom navigate emulate 3 button mouse numpad", "box_select": "box select circle select",
    "select_linked": "select linked pick", "mark_seam": "mark seam clear seam uv", "uv_smart_project": "smart uv project",
}

# Raw editor identifiers are shown in the fallback text; translate the common ones.
AREA_NAMES = {
    "VIEW_3D": "3D 视图", "PROPERTIES": "属性编辑器", "OUTLINER": "大纲视图", "IMAGE_EDITOR": "图像 / UV 编辑器",
    "NODE_EDITOR": "节点编辑器", "SEQUENCE_EDITOR": "视频序列编辑器", "GRAPH_EDITOR": "曲线编辑器",
    "DOPESHEET_EDITOR": "动画摄影表 / 时间线", "NLA_EDITOR": "非线性动画", "TEXT_EDITOR": "文本编辑器",
    "CONSOLE": "Python 控制台", "INFO": "信息", "TOPBAR": "顶栏", "STATUSBAR": "状态栏",
    "FILE_BROWSER": "文件浏览器", "PREFERENCES": "偏好设置", "SPREADSHEET": "电子表格", "CLIP_EDITOR": "影片剪辑编辑器",
}

# Never start a wrapped line with closing punctuation.
_NO_LINE_START = set("，。；：、！？）》」』”’…,.;:!?)]}")


def _area_name(area):
    return AREA_NAMES.get(area, area) if area else "未识别"


def _character_columns(character):
    # Approximate display width without importing a font library. Combining
    # marks stay with their base character instead of starting the next line.
    if unicodedata.combining(character) or unicodedata.category(character) in {'Mn', 'Me', 'Cf'}:
        return 0
    return 2 if unicodedata.east_asian_width(character) in {'W', 'F'} else 1


def _wrapped(text, width=54):
    # Count Chinese/full-width glyphs as two columns; prefer English word
    # boundaries when one is available in the latter half of the line.
    width = max(2, int(width))
    lines = []
    for paragraph in text.splitlines() or [text]:
        if not paragraph:
            lines.append("")
            continue
        while paragraph:
            columns, cut, word_break = 0, 0, None
            for index, character in enumerate(paragraph):
                character_width = _character_columns(character)
                if columns + character_width > width:
                    break
                if character.isspace():
                    word_break = (index, columns)
                columns += character_width
                cut = index + 1
            else:
                lines.append(paragraph)
                break
            if not character.isspace() and word_break is not None and word_break[1] >= width // 2:
                cut = word_break[0]
            # A line must not start with closing punctuation such as "。": carry
            # the preceding glyph down with it instead of exceeding the width.
            for _ in range(2):
                if cut > 1 and cut < len(paragraph) and paragraph[cut] in _NO_LINE_START:
                    cut -= 1
            lines.append(paragraph[:cut].rstrip())
            paragraph = paragraph[cut:].lstrip()
    return lines


def _detail_columns(context):
    # A popup cannot reflow labels after Blender moves it within the window.
    # Leave room for its margins and use a conservative scaled column size.
    window = getattr(context, "window", None)
    window_width = getattr(window, "width", 0)
    if not window_width:
        return 54
    preferences = getattr(context, "preferences", None)
    system = getattr(preferences, "system", None)
    ui_scale = max(0.5, getattr(system, "ui_scale", 1.0))
    return max(2, min(54, int((window_width - 80 * ui_scale) / (8 * ui_scale))))


def _show_detail(context, item):
    _, category, label, icon, summary, steps, notes = item
    width = _detail_columns(context)
    def draw(menu, _context):
        col = menu.layout.column(align=True)
        col.label(text=category, icon=icon)
        for line in _wrapped(summary, width):
            col.label(text=line)
        col.separator()
        col.label(text="怎么使用", icon='PLAY')
        for line in _wrapped(steps, width):
            col.label(text=line)
        col.separator()
        col.label(text="注意事项", icon='INFO')
        for line in _wrapped(notes, width):
            col.label(text=line)
    context.window_manager.popup_menu(draw, title=label, icon=icon)


_OPERATOR_SLUGS = {
    "mesh.select_all": "select_all", "mesh.extrude_region": "extrude",
    "mesh.extrude_region_move": "extrude", "mesh.inset": "inset",
    "mesh.bevel": "bevel", "mesh.loopcut_slide": "loop_cut",
    "mesh.subdivide": "subdivide", "mesh.remove_doubles": "merge_by_distance",
    "mesh.dissolve_mode": "dissolve",
    "mesh.dissolve_verts": "dissolve", "mesh.dissolve_edges": "dissolve",
    "mesh.dissolve_faces": "dissolve", "mesh.edge_face_add": "fill_face",
    "mesh.bridge_edge_loops": "bridge_edge_loops", "mesh.normals_make_consistent": "recalculate_normals",
    "mesh.separate": "separate", "mesh.loop_multi_select": "loop_select",
    # Blender 5.0 renamed Select Loops > Edge Loops; Alt+click is mesh.loop_select.
    "mesh.select_edge_loop_multi": "loop_select", "mesh.loop_select": "loop_select",
    "transform.translate": "move", "transform.rotate": "rotate", "transform.resize": "scale",
    "object.transform_apply": "apply_transform", "object.duplicate_move": "duplicate",
    "object.join": "object_join", "object.parent_set": "object_parent",
    "object.origin_set": "object_origin", "object.shade_smooth": "object_shade_smooth",
    "object.convert": "object_convert", "object.hide_view_set": "object_hide",
    "view3d.view_selected": "frame_selected", "view3d.view_all": "frame_all",
    "view3d.view_camera": "camera_view", "view3d.localview": "view_local",
    "view3d.toggle_xray": "xray",
    "sculpt.dynamic_topology_toggle": "sculpt_dyntopo",
    "object.voxel_remesh": "sculpt_voxel_remesh",
    "render.render": "render_image",
    # 0.1.5: commands of existing guides that had no native match yet.
    "wm.search_menu": "search_menu", "ed.undo": "undo_redo", "ed.redo": "undo_redo",
    "object.editmode_toggle": "edit_mode",
    # Mask Extract moved from mesh.* (3.6-4.x) to sculpt.* in Blender 5.0.
    "mesh.paint_mask_extract": "sculpt_mask_extract", "sculpt.paint_mask_extract": "sculpt_mask_extract",
    "object.hide_view_clear": "object_hide", "object.move_to_collection": "collection",
    "object.material_slot_add": "material_slot", "object.material_slot_assign": "material_slot",
    "uv.unwrap": "uv_unwrap", "anim.keyframe_insert": "keyframe", "anim.keyframe_insert_menu": "keyframe",
    "screen.animation_play": "play_animation", "object.shape_key_add": "shape_key",
    # 0.1.5 guides.
    "mesh.primitive_cube_add": "add_mesh", "mesh.primitive_uv_sphere_add": "add_mesh",
    "mesh.primitive_ico_sphere_add": "add_mesh", "mesh.primitive_cylinder_add": "add_mesh",
    "mesh.primitive_plane_add": "add_mesh", "mesh.primitive_cone_add": "add_mesh",
    "mesh.primitive_torus_add": "add_mesh", "mesh.primitive_monkey_add": "add_mesh",
    "object.delete": "delete", "mesh.delete": "delete",
    "view3d.snap_cursor_to_selected": "cursor_snap", "view3d.snap_cursor_to_center": "cursor_snap",
    "view3d.snap_selected_to_cursor": "cursor_snap", "view3d.snap_cursor_to_grid": "cursor_snap",
    "mesh.knife_tool": "knife", "mesh.spin": "spin", "mesh.rip_move": "rip", "mesh.rip_edge_move": "rip",
    "transform.edge_slide": "edge_slide", "transform.vert_slide": "edge_slide",
    "transform.shrink_fatten": "shrink_fatten",
    "mesh.tris_convert_to_quads": "tris_quads", "mesh.quads_convert_to_tris": "tris_quads",
    "object.modifier_apply": "modifier_apply",
    "view3d.select_box": "box_select", "view3d.select_circle": "box_select",
    "mesh.select_linked": "select_linked", "mesh.select_linked_pick": "select_linked",
    "mesh.mark_seam": "mark_seam", "uv.smart_project": "uv_smart_project",
}

_MODIFIER_SLUGS = {
    "SUBSURF": "modifier_subdivision", "MIRROR": "modifier_mirror",
    "SOLIDIFY": "modifier_solidify", "BEVEL": "modifier_bevel",
    "BOOLEAN": "modifier_boolean", "REMESH": "modifier_remesh",
    "DECIMATE": "modifier_decimate", "ARMATURE": "modifier_armature",
    "ARRAY": "modifier_array", "SHRINKWRAP": "modifier_shrinkwrap",
    "WELD": "modifier_weld", "LATTICE": "modifier_lattice",
}
# These parameters change the meaning of otherwise identical operator IDs.
# Only these parameter values have a matching tutorial; keep other variants on
# native help instead of showing instructions for a different action.
# A tuple allows several equivalent values; its first value is the fallback
# when older callers do not supply captured parameters.
_OPERATOR_GUIDE_PARAMETERS = {
    "mesh.select_all": {"action": ("TOGGLE", "SELECT", "DESELECT")},
    "render.render": {"animation": False, "write_still": False},
    "mesh.normals_make_consistent": {"inside": False},
    "object.hide_view_set": {"unselected": False},
    "mesh.loop_multi_select": {"ring": False},
    # Blender 4.x exposes ring on loop_select; 5.x moved ring selection elsewhere.
    "mesh.loop_select": {"ring": False},
    "object.origin_set": {"type": "ORIGIN_GEOMETRY"},
    # Clear Seam / deselect-linked are the opposite actions.
    "mesh.mark_seam": {"clear": False},
    "mesh.select_linked_pick": {"deselect": False},
}
# Operators/parameters that exist only in some supported Blender series.
# Each group must have at least one member in any supported version.
_VERSIONED_OPERATOR_GROUPS = (("mesh.loop_multi_select", "mesh.select_edge_loop_multi"),
                              ("mesh.paint_mask_extract", "sculpt.paint_mask_extract"))
_OPTIONAL_OPERATOR_PARAMETERS = {("mesh.loop_select", "ring")}
_TRANSFORM_OPERATORS = {"transform.translate", "transform.rotate", "transform.resize"}
_ITEMS_BY_SLUG = {item[0]: item for item in ITEMS}

# Match both property identifier and RNA owner. Labels such as "Scale" or
# "Mirror" occur in many unrelated contexts and must not select an operator.
# Values are (title, summary, steps, caution); only confirmed pairs are included.
_PROPERTY_GUIDANCE = {
    ("Object", "location"): (
        "物体位置", "控制物体相对于父级或场景坐标系的位置。",
        "在物体模式的变换面板输入 X、Y、Z 数值；移动物体也会更新这些值。",
        "父级、约束和驱动器会影响最终世界位置。"),
    ("Object", "rotation_euler"): (
        "物体欧拉旋转", "用当前欧拉旋转顺序记录物体在三个轴上的旋转。",
        "在变换面板调整各轴角度，或使用旋转工具。",
        "旋转顺序、父级和约束都会影响结果；动画中需留意万向锁。"),
    ("Object", "scale"): (
        "物体缩放", "记录物体相对于其原始数据的缩放比例。",
        "在变换面板输入各轴比例，或使用缩放工具。",
        "非均匀缩放可能影响厚度、倒角与物理模拟；需要时应用缩放。"),
    ("BevelModifier", "width"): (
        "倒角修改器宽度", "控制倒角的宽度；具体距离含义由宽度类型决定。",
        "调整宽度并观察边缘，配合分段数控制过渡面的数量。",
        "宽度过大会导致重叠；未应用的缩放可能造成宽度不一致。"),
    ("BevelModifier", "segments"): (
        "倒角修改器分段", "控制倒角过渡中使用的分段数。",
        "增加分段可生成更圆滑的倒角轮廓。",
        "分段增加会提高网格复杂度，不会扩大倒角宽度。"),
    ("SubsurfModifier", "levels"): (
        "视图细分级别", "控制细分曲面修改器在视口中的细分次数。",
        "先以较低级别编辑控制笼，再按需要提高视图级别。",
        "每提高一级都会显著增加网格数量；渲染级别是独立设置。"),
    ("SubsurfModifier", "render_levels"): (
        "渲染细分级别", "控制最终渲染时的细分曲面级别。",
        "设置最终图像所需的级别，并先用小图测试。",
        "高渲染级别会增加渲染内存与计算时间。"),
    ("SolidifyModifier", "thickness"): (
        "实体化厚度", "控制实体化修改器生成壳体的厚度。",
        "调整厚度与偏移，并检查模型内外侧。",
        "薄小区域可能自相交；原网格法线与物体缩放会影响结果。"),
    ("DecimateModifier", "ratio"): (
        "精简比例", "在精简修改器的塌陷模式中控制保留几何的比例。",
        "逐步降低比例，同时检查轮廓、面数与细节。",
        "数值过低会破坏形状和细节；保留源网格副本。"),
    ("BooleanModifier", "operation"): (
        "布尔运算类型", "决定目标网格与操作物体进行并集、差集还是交集。",
        "选择运算类型，再指定布尔对象并检查结果。",
        "尽量使用无自交的封闭网格，检查求解器和修改器顺序。"),
    ("ToolSettings", "transform_pivot_point"): (
        "变换枢轴点", "决定旋转与缩放围绕哪个位置进行。",
        "根据需要选择中点、活动元素、3D 游标或其他枢轴。",
        "改变枢轴不会直接移动物体原点。"),
    ("RenderSettings", "engine"): (
        "渲染引擎", "决定场景采用的渲染方法和功能集。",
        "在渲染属性中选择引擎，再检查其采样与灯光选项。",
        "切换引擎可能改变材质支持范围和渲染结果。"),
    ("ColorManagedViewSettings", "view_transform"): (
        "视图变换", "将场景线性色彩转换成适合显示的图像。",
        "在渲染属性的色彩管理中选择视图变换，并检查高光和色彩。",
        "此项改变显示映射，不会直接改动物体材质或灯光能量。"),
    ("ColorManagedViewSettings", "exposure"): (
        "色彩管理曝光", "在显示变换前以档数调节场景图像的曝光。",
        "在色彩管理中调整曝光，观察高光和暗部。",
        "此项不是相机快门设置，也不会改变灯光能量。"),
    ("ToolSettings", "use_snap"): (
        "吸附开关", "开启后，移动、旋转、缩放会对齐到所选的吸附目标。",
        "点磁铁图标开关，在旁边的下拉菜单选择吸附到增量、顶点、边或面。",
        "变换时按住 Ctrl 可临时反转吸附开关。"),
    ("ToolSettings", "use_proportional_edit"): (
        "衰减编辑（编辑模式）", "编辑网格时让周围的点按距离跟着平滑变化。",
        "按 O 开关；变换时滚动滚轮调整影响范围。",
        "影响范围可能超出视野；“仅相连项”可避免影响分离的部件。"),
    ("ToolSettings", "use_proportional_edit_objects"): (
        "衰减编辑（物体模式）", "移动一个物体时，附近的物体按距离跟着变化。",
        "物体模式按 O 开关；变换时滚动滚轮调整影响范围。",
        "适合布置碎石、草丛等大量散布的物体。"),
    ("ArrayModifier", "count"): (
        "阵列数量", "阵列修改器生成的副本总数（包含原物体）。",
        "调整数量，再用相对偏移或固定偏移控制间距。",
        "数量很大时面数成倍增长，视图可能变慢。"),
    ("MirrorModifier", "use_clip"): (
        "镜像范围限制", "阻止中线上的顶点被移动到镜像平面另一侧。",
        "建模对称物体时开启，中线顶点会贴在镜像平面上。",
        "需要把中线顶点移开时临时关掉。"),
}


def _operator_id(identifier):
    """Normalize only actual operator IDs, retaining function underscores."""
    identifier = identifier.strip()
    if re.fullmatch(r"[A-Z][A-Z0-9_]*_OT_[A-Za-z0-9_]+", identifier):
        namespace, name = identifier.split("_OT_", 1)
        return namespace.lower() + "." + name.lower()
    if re.fullmatch(r"[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*", identifier):
        return identifier
    return ""


def _context_button_metadata(context):
    """Copy button RNA while Blender is drawing the original context menu."""
    data = dict(key="", label="", description="", owner="", area="",
                operator_type="", kind="", parameters="", mode="UNKNOWN")
    try:
        operator = context.button_operator
        if operator is not None:
            rna = operator.bl_rna
            data.update(key=getattr(rna, "identifier", ""),
                        label=getattr(rna, "name", ""),
                        description=getattr(rna, "description", ""), kind="OPERATOR")
            # `name` is a parameter on many operators, not their UI name. Use
            # the RNA label above; capture the modifier type independently.
            operator_id = _operator_id(data["key"])
            if operator_id == "object.modifier_add":
                data["operator_type"] = getattr(operator, "type", "")
            defaults = _OPERATOR_GUIDE_PARAMETERS.get(operator_id)
            if defaults:
                # Reading stale RNA is different from an older caller omitting
                # parameters. Keep an unsupported sentinel until every value
                # is captured, so an exception cannot select a default guide.
                data["parameters"] = "null"
                rna_properties = getattr(getattr(operator, "bl_rna", None), "properties", None)
                present = (lambda name: True) if rna_properties is None else (
                    lambda name: name in rna_properties.keys())
                # A parameter missing from this Blender version cannot select
                # another variant; the default guide applies.
                data["parameters"] = json.dumps({
                    name: getattr(operator, name) for name in defaults if present(name)
                }, sort_keys=True)
    except (AttributeError, TypeError, RuntimeError, ReferenceError):
        pass
    try:
        prop = context.button_prop
        pointer = getattr(context, "button_pointer", None)
        if prop is not None:
            data.update(key=getattr(prop, "identifier", ""),
                        label=getattr(prop, "name", ""),
                        description=getattr(prop, "description", ""),
                        owner=getattr(getattr(pointer, "bl_rna", None), "identifier", ""),
                        operator_type="", kind="PROPERTY", parameters="")
    except (AttributeError, TypeError, RuntimeError, ReferenceError):
        pass
    try:
        area = getattr(context, "area", None)
        data["area"] = getattr(area, "type", "") if area else ""
        data["mode"] = getattr(context, "mode", "UNKNOWN")
    except (AttributeError, TypeError, RuntimeError, ReferenceError):
        pass
    return data


def _context_subject(context):
    """Backward-compatible five-field view of the captured metadata."""
    data = _context_button_metadata(context)
    return tuple(data[name] for name in ("key", "label", "description", "owner", "area"))


def _supported_operator_variant(operator_id, parameters):
    defaults = _OPERATOR_GUIDE_PARAMETERS.get(operator_id)
    if not defaults:
        return True
    try:
        values = json.loads(parameters) if parameters else {}
    except (TypeError, ValueError):
        return False
    if not isinstance(values, dict):
        return False
    for name, rule in defaults.items():
        choices = rule if isinstance(rule, tuple) else (rule,)
        value = values.get(name, choices[0])
        if not any(type(value) is type(choice) and value == choice for choice in choices):
            return False
    return True


def _resolve_context_help(key, label, description, owner, area, operator_type="", kind="", parameters="", mode=""):
    """Use exact RNA identities; ambiguous or unknown controls keep native help."""
    operator_id = _operator_id(key) if kind != "PROPERTY" else ""
    if operator_id:
        if operator_id == "object.modifier_add":
            slug = _MODIFIER_SLUGS.get(operator_type)
        else:
            slug = _OPERATOR_SLUGS.get(operator_id)
        # Transform operators also manipulate UVs and nodes outside VIEW_3D.
        # Their object/mesh tutorials do not describe those editor actions.
        if operator_id in _TRANSFORM_OPERATORS and (
                area != "VIEW_3D" or mode not in {"", "OBJECT", "EDIT_MESH"}):
            slug = None
        if slug and _supported_operator_variant(operator_id, parameters):
            return _ITEMS_BY_SLUG[slug]
    if kind != "OPERATOR":
        guidance = _PROPERTY_GUIDANCE.get((owner, key))
        if guidance:
            title, summary, steps, notes = guidance
            return ("context_property", "Blender 属性", title, "QUESTION", summary, steps, notes)
    title = label.strip() or key.rsplit(".", 1)[-1].replace("_", " ").strip().title() or "当前界面控件"
    summary = description.strip() or "此 Blender 控件的专属中文说明尚未收录。请结合所在编辑器、面板名称和当前模式判断其作用。"
    if owner:
        summary = f"{summary} 所属数据：{owner}。"
    steps = f"所在编辑器：{_area_name(area)}。查看控件自带提示，并先在保存副本或小范围选择上试用。"
    notes = "不同模式和数据类型下，同一属性或操作可能有不同效果；不确定时先保存文件。"
    return ("context_button", "Blender 原生控件", title, "QUESTION", summary, steps, notes)


class BLGUIDE_OT_explain_context_button(bpy.types.Operator):
    bl_idname = "blguide.explain_context_button"
    bl_label = "说明此控件"
    bl_description = "显示鼠标所在 Blender 原生控件的中文说明或内置描述"
    bl_options = {'INTERNAL'}

    help_key: StringProperty(options={'SKIP_SAVE'})
    help_label: StringProperty(options={'SKIP_SAVE'})
    help_description: StringProperty(options={'SKIP_SAVE'})
    help_owner: StringProperty(options={'SKIP_SAVE'})
    help_area: StringProperty(options={'SKIP_SAVE'})
    help_operator_type: StringProperty(options={'SKIP_SAVE'})
    help_kind: StringProperty(options={'SKIP_SAVE'})
    help_parameters: StringProperty(options={'SKIP_SAVE'})
    help_mode: StringProperty(options={'SKIP_SAVE'})

    def execute(self, context):
        item = _resolve_context_help(
            self.help_key, self.help_label, self.help_description,
            self.help_owner, self.help_area, self.help_operator_type, self.help_kind,
            self.help_parameters, self.help_mode)
        _show_detail(context, item)
        return {'FINISHED'}


def _draw_button_context_menu(self, context):
    data = _context_button_metadata(context)
    if not data["kind"]:
        return
    self.layout.separator()
    op = self.layout.operator(BLGUIDE_OT_explain_context_button.bl_idname, text="说明此控件", icon='QUESTION')
    # Capture the hovered control while Blender still exposes its button context.
    for name, value in data.items():
        setattr(op, "help_" + name, value)


HOTKEY_TYPE, HOTKEY_LABEL = "F1", "Ctrl+F1"


def _hovered_property(context):
    """(owner RNA identifier, property identifier, label, description) or None.

    ``context.property`` is set while a key is pressed over a property button
    (Blender 3.x+). Operator buttons expose nothing comparable outside their
    context menu, so those keep the right-click entry.
    """
    try:
        value = getattr(context, "property", None)
    except (AttributeError, TypeError, RuntimeError, ReferenceError):
        return None
    if not value or len(value) < 2:
        return None
    owner, path = value[0], value[1]
    try:
        struct, name = owner, path
        if "." in path:
            struct_path, name = path.rsplit(".", 1)
            struct = owner.path_resolve(struct_path)
        name = re.sub(r"\[.*\]$", "", name)
        prop = struct.bl_rna.properties[name]
        return (struct.bl_rna.identifier, prop.identifier, prop.name, prop.description)
    except (AttributeError, KeyError, TypeError, ValueError, RuntimeError, ReferenceError):
        return None


def _parse_python_command(text):
    """('mesh.bevel', {'affect': 'EDGES'}) from "bpy.ops.mesh.bevel(affect='EDGES')".

    Arguments that are not plain literals make the parameters None, so the
    caller falls back to native help instead of guessing the variant.
    """
    text = (text or "").strip()
    match = re.fullmatch(r"bpy\.ops\.([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)\((.*)\)", text, re.S)
    if not match:
        return None
    operator_id = f"{match.group(1)}.{match.group(2)}"
    try:
        call = ast.parse(text, mode="eval").body
        parameters = {keyword.arg: ast.literal_eval(keyword.value)
                      for keyword in call.keywords if keyword.arg}
    except (SyntaxError, ValueError, TypeError, MemoryError, RecursionError):
        parameters = None
    return operator_id, parameters


def _hovered_command(context):
    """Identify the operator button under the mouse without running it.

    Blender exposes no Python context for the hovered operator button outside
    its context menu, but its own "Copy Python Command" reads exactly that
    button. Use it, then restore the clipboard text immediately.
    """
    copy = getattr(getattr(getattr(bpy, "ops", None), "ui", None), "copy_python_command_button", None)
    wm = getattr(context, "window_manager", None)
    if copy is None or wm is None:
        return None
    try:
        if not copy.poll():
            return None
        previous = wm.clipboard
    except (AttributeError, RuntimeError, TypeError):
        return None
    try:
        wm.clipboard = ""
        copy()
        command = wm.clipboard
    except (AttributeError, RuntimeError, TypeError):
        command = ""
    finally:
        try:
            wm.clipboard = previous
        except (AttributeError, RuntimeError, TypeError):
            pass
    parsed = _parse_python_command(command)
    if parsed is None:
        return None
    operator_id, parameters = parsed
    label, description, defaults = "", "", {}
    try:
        group, name = operator_id.split(".")
        rna = getattr(getattr(bpy.ops, group), name).get_rna_type()
        label, description = rna.name, rna.description
        for key in _OPERATOR_GUIDE_PARAMETERS.get(operator_id, {}):
            if key in rna.properties.keys():
                defaults[key] = rna.properties[key].default
    except (AttributeError, KeyError, RuntimeError, TypeError, ValueError):
        pass
    operator_type = ""
    if parameters is None:
        encoded = "null"
    else:
        operator_type = parameters.get("type", "") if operator_id == "object.modifier_add" else ""
        # The copied command lists only arguments that differ from defaults.
        values = {key: parameters.get(key, default) for key, default in defaults.items()}
        encoded = json.dumps(values, sort_keys=True) if defaults else ""
    return operator_id, label, description, operator_type, encoded


class BLGUIDE_OT_explain_hovered(bpy.types.Operator):
    bl_idname = "blguide.explain_hovered"
    bl_label = "说明鼠标下的控件"
    bl_description = "显示鼠标所指 Blender 原生属性或命令按钮的中文说明"
    bl_options = {'INTERNAL'}

    def execute(self, context):
        found = _hovered_property(context)
        area = getattr(getattr(context, "area", None), "type", "")
        if found is not None:
            owner, key, label, description = found
            _show_detail(context, _resolve_context_help(key, label, description, owner, area, kind="PROPERTY"))
            return {'FINISHED'}
        command = _hovered_command(context)
        if command is not None:
            operator_id, label, description, operator_type, parameters = command
            mode = getattr(context, "mode", "UNKNOWN")
            _show_detail(context, _resolve_context_help(
                operator_id, label, description, "", area, operator_type, "OPERATOR", parameters, mode))
            return {'FINISHED'}
        _show_detail(context, ("context_hint", "学习指南", "这里没有可识别的控件", "QUESTION",
            f"{HOTKEY_LABEL} 认得属性（数值框、勾选框、下拉框）和命令按钮。",
            "鼠标要停在按钮或属性上再按。菜单里的命令：在它上面右键，选择「说明此控件」。也可以在侧栏学习指南里搜索。",
            "插件不会执行任何操作，只显示说明。"))
        return {'CANCELLED'}


_addon_keymaps = []


def _register_keymap():
    wm = getattr(bpy.context, "window_manager", None) if hasattr(bpy, "context") else None
    keyconfig = getattr(getattr(wm, "keyconfigs", None), "addon", None)
    if keyconfig is None:  # background mode has no add-on key configuration
        return
    keymap = keyconfig.keymaps.new(name="User Interface", space_type='EMPTY')
    item = keymap.keymap_items.new(BLGUIDE_OT_explain_hovered.bl_idname, HOTKEY_TYPE, 'PRESS', ctrl=True)
    _addon_keymaps.append((keymap, item))


def _unregister_keymap():
    while _addon_keymaps:
        keymap, item = _addon_keymaps.pop()
        try:
            keymap.keymap_items.remove(item)
        except (ReferenceError, RuntimeError, ValueError):
            pass


def _register_button_context_menu():
    global _button_context_menu
    menu = getattr(bpy.types, "UI_MT_button_context_menu", None)
    if menu:
        _button_context_menu = menu
        menu.append(_draw_button_context_menu)


def _unregister_button_context_menu():
    global _button_context_menu
    if _button_context_menu is not None:
        try:
            _button_context_menu.remove(_draw_button_context_menu)
        except ValueError:
            # Blender's callback list raises ValueError if already removed.
            pass
        # Other failures retain the menu reference for a later cleanup retry.
        _button_context_menu = None


def _strip_note_prefix(notes):
    # Avoid "注意：注意……" when a note itself begins with 注意.
    return notes[2:].lstrip("：:") if notes.startswith("注意") and not notes.startswith("注意事项") else notes


def _make_help_operator(item):
    slug, category, label, icon, summary, steps, notes = item
    class_name = "BLGUIDE_OT_" + re.sub(r"[^a-zA-Z0-9_]", "_", slug)
    tooltip = f"{summary}\n用法：{steps}\n注意：{_strip_note_prefix(notes)}"
    def execute(self, context):
        _show_detail(context, item)
        return {'FINISHED'}
    return type(class_name, (bpy.types.Operator,), {
        "__module__": __name__,
        "bl_idname": "blguide.help_" + slug,
        "bl_label": label,
        "bl_description": tooltip,
        "bl_options": {'INTERNAL'},
        "execute": execute,
    })


_HELP_CLASSES = [_make_help_operator(item) for item in ITEMS]


class BLGUIDE_PT_learning_panel(bpy.types.Panel):
    bl_label = "Blender 学习指南"
    bl_idname = "BLGUIDE_PT_learning_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "学习指南"

    def draw(self, context):
        layout = self.layout
        wm = context.window_manager
        layout.label(text="悬停查看简要提示，点击展开步骤。", icon='QUESTION')
        # Two short lines: the sidebar is narrow and Blender truncates labels.
        hint = layout.column(align=True)
        hint.label(text=f"属性和按钮：指着它按 {HOTKEY_LABEL}", icon='INFO')
        hint.label(text="菜单里的命令：右键 → 说明此控件", icon='BLANK1')
        # Keep the property call compatible with Blender 3.6, whose UILayout
        # does not accept the newer ``placeholder`` keyword.
        layout.prop(wm, "blguide_search", text="", icon='VIEWZOOM')
        layout.prop(wm, "blguide_category", text="分类")

        query = wm.blguide_search.strip().casefold()
        category_filter = wm.blguide_category
        groups = {}
        for item in ITEMS:
            slug, category, label, icon, summary, steps, notes = item
            if category_filter != "ALL" and CATEGORY_IDS.get(category_filter) != category:
                continue
            searchable = " ".join((slug, category, label, summary, steps, notes,
                                   ENGLISH_TERMS.get(slug, ""))).casefold()
            if query and query not in searchable:
                continue
            groups.setdefault(category, []).append(item)

        total = sum(len(items) for items in groups.values())
        layout.label(text=f"找到 {total} 项" if query or category_filter != "ALL" else f"常用功能：{total} 项")
        if not total:
            layout.label(text="没有匹配项，试试其他关键词。", icon='INFO')
            return

        # With no search or category filter, the 72 entries start folded by
        # category so the sidebar is not one long list.
        filtered = bool(query) or category_filter != "ALL"
        expanded = getattr(wm, "blguide_expanded", None)
        for category, items in groups.items():
            box = layout.box()
            index = CATEGORIES.index(category)
            if filtered or expanded is None:
                box.label(text=category, icon=items[0][3])
                is_open = True
            else:
                is_open = bool(expanded[index])
                box.prop(wm, "blguide_expanded", index=index, text=f"{category}（{len(items)}）",
                         icon='TRIA_DOWN' if is_open else 'TRIA_RIGHT', emboss=False)
            if not is_open:
                continue
            col = box.column(align=True)
            for item in items:
                col.operator("blguide.help_" + item[0], text=item[2], icon=item[3])


_CLASSES = (*_HELP_CLASSES, BLGUIDE_OT_explain_context_button, BLGUIDE_OT_explain_hovered,
            BLGUIDE_PT_learning_panel)
_registered_classes = []
_registered_properties = []
_button_context_menu = None
_is_registered = False


def register():
    global _is_registered
    if _is_registered:
        return
    if _registered_classes or _registered_properties or _button_context_menu is not None:
        # A previous rollback may have left resources that could not be
        # removed. Finish that cleanup before attempting any new registration.
        unregister()
    try:
        for cls in _CLASSES:
            bpy.utils.register_class(cls)
            _registered_classes.append(cls)
        bpy.types.WindowManager.blguide_search = StringProperty(
            name="搜索功能", description="按名称、功能或操作步骤搜索", default="", options={'SKIP_SAVE'})
        _registered_properties.append("blguide_search")
        bpy.types.WindowManager.blguide_category = EnumProperty(
            name="分类", description="只显示所选类别", items=CATEGORY_ITEMS, default="ALL", options={'SKIP_SAVE'})
        _registered_properties.append("blguide_category")
        bpy.types.WindowManager.blguide_expanded = BoolVectorProperty(
            name="展开分类", size=len(CATEGORIES), default=(False,) * len(CATEGORIES), options={'SKIP_SAVE'})
        _registered_properties.append("blguide_expanded")
        _register_button_context_menu()
        _register_keymap()
    except Exception as registration_error:
        # Blender may fail partway through registering a class or RNA property.
        # Remove only resources successfully installed by this module.
        try:
            unregister()
        except Exception as cleanup_error:
            raise registration_error from cleanup_error
        raise
    _is_registered = True


def unregister():
    global _is_registered
    _is_registered = False
    errors = []
    try:
        _unregister_keymap()
    except Exception as error:
        errors.append(("keymap", error))
    try:
        _unregister_button_context_menu()
    except Exception as error:
        errors.append(("button context menu", error))
    for prop in reversed(tuple(_registered_properties)):
        try:
            if hasattr(bpy.types.WindowManager, prop):
                delattr(bpy.types.WindowManager, prop)
            _registered_properties.remove(prop)
        except Exception as error:
            errors.append((prop, error))
    for cls in reversed(tuple(_registered_classes)):
        try:
            if getattr(cls, "is_registered", None) is not False:
                bpy.utils.unregister_class(cls)
            _registered_classes.remove(cls)
        except Exception as error:
            errors.append((cls.__name__, error))
    if errors:
        details = "; ".join(f"{name}: {error}" for name, error in errors)
        raise RuntimeError(f"Blender Learning Guide cleanup incomplete: {details}") from errors[0][1]


if __name__ == "__main__":
    register()
