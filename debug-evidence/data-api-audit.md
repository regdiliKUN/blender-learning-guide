# Blender guide: complete data / API static audit

Scope: manually read all 72 seven-field tutorial records, all mapped operator concepts/semantic parameters, 8 modifier type mappings and 14 property-owner pairs. This is a static source/data audit. It is NOT live bpy/RNA, UI rendering, or installation evidence.

## Findings

- Confirmed wrong mode matching: transform.translate/rotate/resize only checked VIEW_3D, so EDIT_ARMATURE / EDIT_CURVE / POSE could receive object/mesh tutorials. Capture original context.mode and accept only OBJECT / EDIT_MESH for these three tutorials; unknown captured modes fall back. Keep the direct legacy resolver default separately if compatibility requires it.
- Confirmed dead alias: mesh.merge_by_distance is absent from mesh operator registration and bundled startup/keyconfig in v3.6.23 and v4.2.0; the actual Merge by Distance operation is mesh.remove_doubles. Remove the invented alias from the exact-identity map. This is dead mapping cleanup, not an observed Blender crash.
- No further definite tutorial knowledge error found. Concept-level instructions are allowed to describe the normal interactive entry point even where a low-level operator omits a modal move.
- Existing semantic gates for select_all action, render animation/write_still, normals inside, hide unselected, loop ring and origin type correctly reject meaning-changing variants. Transform value/axis/orientation constraints remain the same concept and need no extra gate.

## API / identity evidence

- Tutorial records: 72; distinct slugs: 72; categories: 8. Every record has exactly seven nonempty strings.
- Every tutorial icon identifier appears in BOTH official tagged UI_icons source files. This checks identifier existence only, not actual rendered layout.
- Every real operator mapping has C registration or official bundled startup/keyconfig references in BOTH versions. The one dead alias above is the exception in the original 0.1.2 map.
- All 8 modifier identifiers occur in BOTH official modifier enum source files.
- All 14 property-owner pairs are declared in their corresponding RNA definitions in BOTH versions. Full per-owner/property line evidence is raw-source-audit.json; this is not an evaluated RNA ownership test.
- API documentation URLs returned HTTP 403; web open also failed. No pass was inferred from that failure. Official raw GitHub tagged C/C++ and in-memory reading of the already-downloaded official archives supplied evidence instead. No archive extraction or binary download occurred in this audit.

## Every tutorial reviewed

| Slug | Category | Review |
| --- | --- | --- |
| select_all | 基础操作 | A / Alt+A matches default keymap; INVERT must remain native fallback. |
| move | 基础操作 | Correct for OBJECT / EDIT_MESH; captured other modes must fall back. |
| rotate | 基础操作 | Correct for OBJECT / EDIT_MESH; mesh-specific note requires mode gate. |
| scale | 基础操作 | Correct for object/mesh use; same conservative mode gate as other transforms. |
| pivot_point | 基础操作 | Pivot and origin distinction is correct. |
| transform_orientation | 基础操作 | Global/local/normal/view distinctions are correct; mode availability varies. |
| apply_transform | 基础操作 | Concept and Ctrl+A route correct; undo remains possible, caution is conservative. |
| duplicate | 基础操作 | Shift+D duplicate plus cancelled displacement retains duplicate; Alt+D shared data correct. |
| undo_redo | 基础操作 | Ctrl+Z / Ctrl+Shift+Z correct under default Blender keymap. |
| search_menu | 基础操作 | F3 and editor context explanation correct. |
| edit_mode | 网格编辑 | Tab and main-keyboard 1/2/3 correct for mesh edit mode. |
| extrude | 网格编辑 | E/default mesh extrude, constrained movement and retained geometry on cancelled movement correct. |
| inset | 网格编辑 | I and repeated I individual inset correct. |
| bevel | 网格编辑 | Ctrl+B / Ctrl+Shift+B and wheel segments correct. |
| loop_cut | 网格编辑 | Ctrl+R preview/count/topology caveats correct. |
| subdivide | 网格编辑 | Subdivide is geometric splitting, not subdivision surface smoothing. |
| merge_by_distance | 网格编辑 | Teaching correct; operator name stays mesh.remove_doubles in both supported versions. |
| dissolve | 网格编辑 | Distinguishes dissolve from deletion correctly. |
| fill_face | 网格编辑 | F and non-planar boundary caveat correct. |
| bridge_edge_loops | 网格编辑 | Boundary-loop bridge and twist/count caution correct. |
| recalculate_normals | 网格编辑 | Shift+N outside, open/self-intersecting caveat correct; inside variant fallback. |
| separate | 网格编辑 | Selected/material/loose variants intentionally taught together. |
| loop_select | 网格编辑 | Alt-click loop vs ring distinction preserved by ring=False allowlist. |
| sculpt_mode | 雕刻 | Mesh sculpt start and density cost correct. |
| sculpt_draw | 雕刻 | Ctrl inversion qualified as usual, not universal. |
| sculpt_clay | 雕刻 | Clay buildup description is appropriately general across versions. |
| sculpt_smooth | 雕刻 | Shift temporary smoothing and loss of detail caveat correct. |
| sculpt_grab | 雕刻 | Regional displacement and radius guidance correct. |
| sculpt_mask | 雕刻 | Alt+M visible mask clearing matches BOTH official default keymaps. |
| sculpt_face_sets | 雕刻 | Face Sets regional organization is distinct from mesh separation. |
| sculpt_dyntopo | 雕刻 | Topology/data-loss caution correct; no hard-coded version-sensitive shortcut. |
| sculpt_voxel_remesh | 雕刻 | Uniform voxel rebuild/size vs cost correct. |
| sculpt_symmetry | 雕刻 | XYZ tool settings/topbar and origin reference correct. |
| sculpt_mask_extract | 雕刻 | Mask Extract menu exists both versions; solidify extraction correctly qualified. |
| modifier_subdivision | 修改器 | Viewport/render levels and support topology correct. |
| modifier_mirror | 修改器 | Local axes / object origin / mirror object reference correct. |
| modifier_solidify | 修改器 | Thickness, offset, normals and scale caveats correct. |
| modifier_bevel | 修改器 | Width/segments/limits and stack order correct. |
| modifier_boolean | 修改器 | Object operand plus union/difference/intersection correct. |
| modifier_remesh | 修改器 | Modes/sampling/topology caveat correct without obsolete version-specific controls. |
| modifier_decimate | 修改器 | Ratio explicitly limited to collapse mode; detail caveat correct. |
| modifier_armature | 修改器 | Armature target and matching vertex groups correct. |
| modifier_order | 修改器 | Sequential stack evaluation and drag/reorder route correct. |
| object_join | 物体与数据 | Same-type selection and active-object target correct; no implied welding. |
| object_parent | 物体与数据 | Selection order and parenting variants correctly qualified. |
| object_origin | 物体与数据 | Origin vs mesh distinction correct; unsupported low-level variants stay native. |
| object_shade_smooth | 物体与数据 | Normal interpolation distinct from extra geometry; angle option generic across versions. |
| object_convert | 物体与数据 | Type conversion/data parameter-loss caution correct. |
| object_hide | 物体与数据 | H / Alt+H and collection exclusions correct; unselected variant fallback. |
| collection | 物体与数据 | M organization and multiple collection links correct. |
| frame_selected | 视图与选择 | Numpad period route correct; works on selected editable content too. |
| frame_all | 视图与选择 | Home visible-content framing correct. |
| camera_view | 视图与选择 | Numpad 0 distinction correct. |
| view_local | 视图与选择 | Numpad slash toggle and non-destructive visibility correct. |
| xray | 视图与选择 | Alt+Z and through-surface mesh selection correct in appropriate shading context. |
| wireframe | 视图与选择 | Z shading pie and display-vs-geometry distinction correct. |
| selection_modes | 视图与选择 | 1/2/3 and Shift combined selection modes match keymap. |
| material_slot | 材质与渲染 | Material references and edit-mode assignment correct. |
| material_preview | 材质与渲染 | Preview sphere/compilation/resource guidance correct. |
| render_preview | 材质与渲染 | Viewport rendered shading remains approximate; camera/world/light preparation valid. |
| render_image | 材质与渲染 | F12 single-frame render and save-image caveat correct for allowed render flags. |
| render_engine | 材质与渲染 | Render properties and engine support differences correct. |
| world_shader | 材质与渲染 | World properties / nodes and reflection relation correct. |
| color_management | 材质与渲染 | RENDER_PT_color_management exists in Render properties both versions. |
| uv_unwrap | 材质与渲染 | Seams, selected faces, U menu and stretch/overlap checks correct. |
| keyframe | 动画与绑定 | Hovered-property I route exists both versions, avoiding changed viewport I/K menu behavior. |
| play_animation | 动画与绑定 | Space default playback correct; user keymap preference can change it. |
| timeline | 动画与绑定 | Current frame/keyframes/range and Output FPS settings correct. |
| armature_pose | 动画与绑定 | Pose transforms plus deform weights/modifier dependencies correct. |
| parent_armature | 动画与绑定 | Mesh-first/armature-active parenting order correct. |
| shape_key | 动画与绑定 | Basis/targets and vertex count/order condition correct. |
| graph_editor | 动画与绑定 | FCurve keyframes/handles/slope timing description correct. |

## Exact operator mapping checks

| Operator | Tutorial | v3.6.23 | v4.2.0 |
| --- | --- | --- | --- |
| mesh.select_all | select_all | C/Python reference found | C/Python reference found |
| mesh.extrude_region | extrude | C/Python reference found | C/Python reference found |
| mesh.extrude_region_move | extrude | C/Python reference found | C/Python reference found |
| mesh.inset | inset | C/Python reference found | C/Python reference found |
| mesh.bevel | bevel | C/Python reference found | C/Python reference found |
| mesh.loopcut_slide | loop_cut | C/Python reference found | C/Python reference found |
| mesh.subdivide | subdivide | C/Python reference found | C/Python reference found |
| mesh.remove_doubles | merge_by_distance | C/Python reference found | C/Python reference found |
| mesh.merge_by_distance | merge_by_distance | Absent from registration / bundled references | Absent from registration / bundled references |
| mesh.dissolve_mode | dissolve | C/Python reference found | C/Python reference found |
| mesh.dissolve_verts | dissolve | C/Python reference found | C/Python reference found |
| mesh.dissolve_edges | dissolve | C/Python reference found | C/Python reference found |
| mesh.dissolve_faces | dissolve | C/Python reference found | C/Python reference found |
| mesh.edge_face_add | fill_face | C/Python reference found | C/Python reference found |
| mesh.bridge_edge_loops | bridge_edge_loops | C/Python reference found | C/Python reference found |
| mesh.normals_make_consistent | recalculate_normals | C/Python reference found | C/Python reference found |
| mesh.separate | separate | C/Python reference found | C/Python reference found |
| mesh.loop_multi_select | loop_select | C/Python reference found | C/Python reference found |
| transform.translate | move | C/Python reference found | C/Python reference found |
| transform.rotate | rotate | C/Python reference found | C/Python reference found |
| transform.resize | scale | C/Python reference found | C/Python reference found |
| object.transform_apply | apply_transform | C/Python reference found | C/Python reference found |
| object.duplicate_move | duplicate | C/Python reference found | C/Python reference found |
| object.join | object_join | C/Python reference found | C/Python reference found |
| object.parent_set | object_parent | C/Python reference found | C/Python reference found |
| object.origin_set | object_origin | C/Python reference found | C/Python reference found |
| object.shade_smooth | object_shade_smooth | C/Python reference found | C/Python reference found |
| object.convert | object_convert | C/Python reference found | C/Python reference found |
| object.hide_view_set | object_hide | C/Python reference found | C/Python reference found |
| view3d.view_selected | frame_selected | C/Python reference found | C/Python reference found |
| view3d.view_all | frame_all | C/Python reference found | C/Python reference found |
| view3d.view_camera | camera_view | C/Python reference found | C/Python reference found |
| view3d.localview | view_local | C/Python reference found | C/Python reference found |
| view3d.toggle_xray | xray | C/Python reference found | C/Python reference found |
| sculpt.dynamic_topology_toggle | sculpt_dyntopo | C/Python reference found | C/Python reference found |
| object.voxel_remesh | sculpt_voxel_remesh | C/Python reference found | C/Python reference found |
| render.render | render_image | C/Python reference found | C/Python reference found |

## Property owner checks

| Owner | Property | Both tagged RNA definitions |
| --- | --- | --- |
| Object | location | rna_object / rna_object |
| Object | rotation_euler | rna_object / rna_object |
| Object | scale | rna_object / rna_object |
| BevelModifier | width | rna_modifier / rna_modifier |
| BevelModifier | segments | rna_modifier / rna_modifier |
| SubsurfModifier | levels | rna_modifier / rna_modifier |
| SubsurfModifier | render_levels | rna_modifier / rna_modifier |
| SolidifyModifier | thickness | rna_modifier / rna_modifier |
| DecimateModifier | ratio | rna_modifier / rna_modifier |
| BooleanModifier | operation | rna_modifier / rna_modifier |
| ToolSettings | transform_pivot_point | rna_scene / rna_scene |
| RenderSettings | engine | rna_scene / rna_scene |
| ColorManagedViewSettings | view_transform | rna_color / rna_color |
| ColorManagedViewSettings | exposure | rna_color / rna_color |

## Primary sources and reproducible evidence

- `data-api-audit.json`: original data/icon checks and failed documentation attempts.
- `raw-source-audit.json`: per-operator/per-owner/property/modifier matches plus exact source URLs and SHA256.
- `tutorial-keymap-evidence.json`: exact official bundled default-keymap / UI file line excerpts for subtle tutorial claims.
- The scripts in this work directory are read-only relative to the add-on source. They only write these audit reports and downloaded text cache files.

Official icon sources:

- [3.6 icon identifiers](https://raw.githubusercontent.com/blender/blender/v3.6.23/source/blender/editors/include/UI_icons.h) — SHA256 `e17569b0c214a52333f17139fe9e565cb4445e9f86a574131a302e1de22a1a21`
- [4.2 icon identifiers](https://raw.githubusercontent.com/blender/blender/v4.2.0/source/blender/editors/include/UI_icons.hh) — SHA256 `a318492f93d1a3528b77c4624581fa970382efa42e2bedf4fc365f39b0626cd2`

Official RNA and operator registration source links (full set and hashes in JSON):

- [3.6 rna_modifier](https://raw.githubusercontent.com/blender/blender/v3.6.23/source/blender/makesrna/intern/rna_modifier.c)
- [3.6 rna_object](https://raw.githubusercontent.com/blender/blender/v3.6.23/source/blender/makesrna/intern/rna_object.c)
- [3.6 rna_scene](https://raw.githubusercontent.com/blender/blender/v3.6.23/source/blender/makesrna/intern/rna_scene.c)
- [3.6 rna_color](https://raw.githubusercontent.com/blender/blender/v3.6.23/source/blender/makesrna/intern/rna_color.c)
- [3.6 mesh_ops](https://raw.githubusercontent.com/blender/blender/v3.6.23/source/blender/editors/mesh/mesh_ops.c)
- [3.6 transform_ops](https://raw.githubusercontent.com/blender/blender/v3.6.23/source/blender/editors/transform/transform_ops.c)
- [4.2 rna_modifier](https://raw.githubusercontent.com/blender/blender/v4.2.0/source/blender/makesrna/intern/rna_modifier.cc)
- [4.2 rna_object](https://raw.githubusercontent.com/blender/blender/v4.2.0/source/blender/makesrna/intern/rna_object.cc)
- [4.2 rna_scene](https://raw.githubusercontent.com/blender/blender/v4.2.0/source/blender/makesrna/intern/rna_scene.cc)
- [4.2 rna_color](https://raw.githubusercontent.com/blender/blender/v4.2.0/source/blender/makesrna/intern/rna_color.cc)
- [4.2 mesh_ops](https://raw.githubusercontent.com/blender/blender/v4.2.0/source/blender/editors/mesh/mesh_ops.cc)
- [4.2 transform_ops](https://raw.githubusercontent.com/blender/blender/v4.2.0/source/blender/editors/transform/transform_ops.cc)
