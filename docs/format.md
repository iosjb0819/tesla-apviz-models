# 模型仓库格式与适配要点

适用于给 [车辆模型 / MCU2-Model-Manager](https://github.com/DooperJ/MCU2-Model-Manager) 车机应用订阅的仓库，
GitHub 和 GitLab 都可以。

## 目录结构

```text
README.md
apviz.json                    # 清单，每个模型一项
models/<id>/resources/        # 与原厂包不同的文件，路径与 ap_visualization.zip 内一致（含隐藏的 .import/）
models/<id>/preview/          # spin_00…71.jpg 环绕图（每 5° 一张），shot_*.jpg 状态图，960×600
```

- `<id>`：小写字母和数字，发布后不再改，例如 `rb22`、`sf26`。应用靠它认出是同一个模型。
- 只放 `Ego/` 和 `.import/` 下的文件。不要放完整的 `ap_visualization.zip`、源模型、参考照片或原厂文件。
- 不能删除原厂包里的文件。
- 同一时间只用一个模型，所以各模型在包内可以都用 `Ego/F1/` 这样的路径，不会冲突。
- 版本按 `1.0`、`1.1` 递增。**内容变了就要升版本**，已发布的版本不改内容。
- 下载任何一个模型都会取整个仓库，图片和文件不宜过多。

## `apviz.json` 里手写的部分

```json
{
 "id": "sf26", "name": "F1 SF-26", "version": "1.0", "author": "DooperJ",
 "description": "两句话以内：是什么车，有哪些动作。",
 "changes": "这一版改了什么，一句话。",
 "requires": {
  "cars": ["MODEL_3"],
  "base_sha256": ["de19bdb307f9d75a5684745602d7da0356d2a789592e6d827d0462460f74bcce"]
 },
 "root": "models/sf26/resources", "pictures": "models/sf26/preview",
 "shot_titles": {"shot_flaps": "前后翼"}
}
```

- `base_sha256`：在哪些原厂包上测试过。车机的原厂包不在其中时仍可使用，但应用会标出“当前系统版本未测试”，并在切换前提醒。
- `wheels`：可以不写。写了就只允许这些轮毂配置的车使用；更好的做法是让模型不受轮毂配置影响，见下文。
- `files`、`needs`、`preview`、`download_size` 由 `tools/pack.py` 填写，不要手改。
- `needs` 是模型用到的原厂文件；车机的原厂包里缺少任何一个，或模型没有替换任何原厂文件，应用就不允许使用。
- 基座文件引用（`res://...`）由 `pack.py` 扫描 `resources/` 下的场景/材质/脚本自动得出，写到 `needs`。

## 兼容不同固件和轮毂

- **轮毂**：车辆脚本会按轮毂配置加载 `Ego/Wheels/` 里的场景。在 `Ego/3/Model_3.tscn` 的根节点上、
  `wheel_type` 之前写 `wheel_model_path_override = "res://…"`，就始终加载自己的车轮。
  转向和滚动作用在四个 `Wheel_*_Spatial` 节点上，不受影响。
- **固件**：节点路径写错或缺少时，原厂脚本不会报错，只是对应的灯不亮。
  `2025.45` 与 `2026.26` 的差别：旧版的后雾灯和倒车灯各只有一个节点
  （`fog_rear_lights_global_path`、`reverse_lights_global_path`），尾灯和后转向灯没有单独的节点。
  上游的 F1 模型用 `Ego/F1/F1_Lamps.gd` 处理，在新版上它什么都不做。
- **其他车型**：不同车型的自车场景与根脚本不同，例如
  - Model 3（MODEL_3）：`res://Ego/3/Model_3.tscn`，`wheel_type` 等见原厂场景。
  - 焕新 Model Y（MODEL_Y / Bayberry）：`res://Ego/Bayberry/Bayberry.tscn`，根脚本 `Model_Y.gd`，24 个轮毂场景。
  - 老款 Model Y（MODEL_Y）：`res://Ego/Y/Model_Y_High.tscn`，根脚本 `Model_Y.gd`，`local_dir = "Ego/Y"`。
  需要按对应车型原厂包重新适配（替换对应自车场景并补齐 lights / wheels 节点路径），不能直接套用 Model 3 的包。

## 导入一个成品包

需要自己车上的原厂 `ap_visualization.zip`。本仓库的 `tools/import_model.py` 只提取增量并校验，
不强制依赖 `godot`；预览图需另备（可用车机上的 `/usr/bin/godot` + `Xvfb` 按上游 `render_preview.sh` 渲染，
或用 `--preview DIR` 复制现成的 `spin_*.jpg` / `shot_*.jpg`）。

```sh
# 先在 apviz.json 写好该模型的条目（new_model.py 或手写）
BASE=<原厂包> python tools/import_model.py . <id> <成品包> [--preview <预览图目录>]
python tools/pack.py --check .
```

成品包可以是完整 `ap_visualization.zip`、只含 `Ego/` 与 `.import/` 的增量 zip/目录，或同布局目录。
完整包缺原厂文件、改动 `Ego/`、`.import/` 以外文件、增量包没有任何替换时都会报错退出。

从别的订阅仓库收录模型（本地目录或 GitHub 链接）：

```sh
python tools/merge_repo.py . https://github.com/用户/仓库 [--ids id1,id2] [--bump patch] [--dry-run]
```

手工改过文件或图片后，运行 `python tools/pack.py .` 更新清单。

## 校验与发布

- 每次提交前运行 `python tools/pack.py --check .`，确保 `apviz.json` 与实际文件一致。
- 仓库推送到 GitHub 后，`.github/workflows/validate.yml` 会自动执行同一校验。
- 在车机「订阅」页填写的仓库链接：`https://github.com/用户/仓库`、`https://gitlab.com/组/仓库`、
  `gitlab+https://自建地址/组/仓库`，末尾可加 `@分支或标签`。
- 也可以直接编辑车机上的 `/home/thirdparty/apviz-models/data/state/sources.json`
  （`{"sources":[{"link":"…"}]}`），再执行 `pkill -HUP -x apviz-modelsd` 热加载。
