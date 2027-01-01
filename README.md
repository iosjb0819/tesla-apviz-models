# 自车模型订阅仓库（Tesla Model 3 MCU2 / apviz）

> **当前订阅状态：暂停分发。** 2027-01-01 在 Model 3 Intel MCU2（2026.26.200.11）上反馈 Cybertruck 无法正常显示、AE86 与 Harrier GR7 主体配色异常、Roadster 2 高清版车窗联动异常，现已从订阅清单移除上述模型。下文为上游原始说明与署名留档，不表示实车兼容。

供 [MCU2-Model-Manager（车辆模型）](https://github.com/DooperJ/MCU2-Model-Manager) 订阅的自车模型仓库模板。
把 [DooperJ/tesla-apviz-models](https://github.com/DooperJ/tesla-apviz-models) 的自车模型（如 F1 RB22 / SF-26）或你自己做的模型，
按增量文件格式整理到这里，就能在车机「车辆模型 → 订阅」里添加本仓库链接并下载切换。

- 适用车型：Tesla Model 3（`load_ego:MODEL_3`），**仅 Intel Atom / MCU2 车机**，不适用于 AMD Ryzen / MCU3。
- 仅包含 `Ego/` 与 `.import/` 下的**新增 / 替换文件**，不包含原厂 `ap_visualization.zip`、原厂资产或源模型。
- 应用通过 `apviz.json` 读取模型清单，逐文件核对大小与 SHA-256；每个模型单独下载、单独切换。

## 仓库结构

```text
.
├── README.md
├── apviz.json                    # 模型清单（名称、版本、适用范围、文件校验值）
├── docs/format.md                # 格式说明与适配要点
├── tools/
│   ├── new_model.py              # 往 apviz.json 里新增一条模型骨架
│   ├── import_model.py           # 从成品包 / 增量包（zip 或目录）提取 Ego/ 与 .import/
│   ├── merge_repo.py             # 从别的订阅仓库（本地目录或 GitHub 链接）整模型收录
│   └── pack.py                   # 回填 / 校验 apviz.json（--check 只检查不修改）
├── models/
│   └── <id>/
│       ├── resources/            # 路径与 ap_visualization.zip 根目录一一对应（含隐藏的 .import/）
│       └── preview/              # spin_00…71.jpg（每 5° 一张）+ shot_*.jpg
└── .github/workflows/validate.yml # 推送时自动运行 pack.py --check
```

## 当前已收录的模型

前三个来自 [Zhangtaiy/tesla-apviz-models-ty](https://github.com/Zhangtaiy/tesla-apviz-models-ty)（模型与预览图原样收录，条目文本做了整理），`roadster2` 与 `roadster2hd` 为本仓库自行制作的白色 Roadster 2（前者按 6 张白色原型车实拍图从零程序化建模，后者为第三方源模型精修版，两者可任选其一）。
五个模型均面向 **Model 3 Intel MCU2**，原厂包哈希对应 `2026.26.200.11` / `2025.45.32.1`，**均未实车上车验证**，建议先在 P 挡试用、异常时切回原厂。

| id | 名称 | 版本 | 增量文件 | 预览图 | 说明 / 署名 |
|---|---|---|---|---|---|
| `roadster2hd` | Roadster 2 白色 高清 | 1.0 | 73 | 72 环绕 + 10 状态 | `roadster2` 的精修高清版：高面数车身 + 清理过的车漆/玻璃/尾灯贴图；车门（前排双门前开）/前备箱/尾门可动并带深色内腔；细长黑色灯罩 + 白色日行灯条、分段式贯穿尾灯、倒车灯、TESLA 字标与前 T 标、侧面琥珀/红反光板、轮毂刹车盘；含开门与前后备箱状态图。源模型同 `roadster2`（asiphy007，CC BY 4.0） |
| `roadster2` | Roadster 2 白色（参考图重制版） | 5.1 | 77 | 72 环绕 + 10 状态 | 按 6 张白色 Roadster 2 原型车实拍图整体重做的高细节版（4.32×1.90 m）：低矮宽扁车头 + 隆起翼子板/凹陷机盖，车头转角一对大型黑色楔形大灯灯腔（内尖外宽、沿转角下垂成竖翼）+ 灯腔内细白 DRL/主灯灯带与琥珀转向段，薄黑前唇 + 宽梯形黑色进气口（白色圆角过渡）；翼子板体色切口通风斜槽与琥珀/红侧标；上收鸭尾 + 尾沿细黑唇缝 + 两侧大号水滴形黑色尾灯舱（橙色 LED 沿下缘并在转角向上勾起）+ 加粗 TESLA 字标 + 大梯形牌照槽（折线阴影）+ 摄像头点；黑色拱形扩散器（竖鳍）与两角上翘翼片；水滴形黑色全景座舱与窄侧窗（黑窗框）；机盖/尾门/车门缝；5 组双辐枪灰轮毂 + 红卡钳 + 打孔刹车盘 + MICHELIN 胎壁字；车门/前备箱/尾门可动并带深色内腔，前后灯光随车机信号点亮。预览为 Blender Cycles 棚拍产品图（无缝浅灰摄影棚 + 清漆白漆 + 深色玻璃 + 灯光光晕）。只参考实拍图，不使用第三方模型 |
| `cybertruck` | Cybertruck 金属A档 | 1.3 | 161 | 72 环绕 + 3 状态 | 四门/前备箱/尾门/车窗/后视镜/充电口动画；Ty / 钢铁侠 转换 |
| `ae86` | Toyota AE86 Trueno (Initial D) | 1.5 | 88 | 72 环绕 + 3 状态 | 翻灯、机盖、尾门、车门动画；源模型 [Flamestroke](https://sketchfab.com/3d-models/toyota-trueno-ae86-initial-d-40c0a445f8fa42568c7ecf208b6d97bd)，CC-BY-4.0，Ty 转换 |
| `harrier-gr7` | Harrier GR7 鹞式战斗机 | 1.7 | 120 | 72 环绕 + 3 状态 | 开门=起落架放下、前备箱=座舱盖、后备箱=减速板；源模型 [UraTera](https://sketchfab.com/3d-models/harrier-gr7-7c274e5c4e4145af86c479aa73e7f027)，CC BY，Ty 转换 |

> 关于 Roadster：公开的 apviz 订阅仓库里没有 Roadster 成品包，因此 `roadster2` / `roadster2hd` 是本地用 Godot 3.2.2 制作的版本。`roadster2`（2.0 起不再使用第三方源模型；3.0 起参照白色原型车实拍参考图整体重做；4.0 压低车顶、外扩轮眉、改刃形大灯与双辐轮毂并改用 Blender Cycles 棚拍预览；5.0 按 6 张白色 Roadster 2 原型车实拍图整体重做外形与比例，补齐大灯灯腔、尾灯舱、扩散器竖鳍、门窗缝线与轮毂/刹车盘/轮胎贴图；5.1 参照实拍图重做车头与车尾外观：黑色楔形大灯灯腔 + 转角竖翼、薄唇 + 宽梯形进气口、细黑唇缝 + 水滴形尾灯舱（橙色 LED 上钩）、TESLA 字标、大梯形牌照槽、拱形扩散器与上翘角翼片）用参数化横截面车身 + 程序化烘焙贴图从零生成，沿用了 `ae86` 的场景节点与灯光接线；`roadster2hd` 则是基于第三方源模型精修的高清版（面板按贴图缝线分区 + 深色内腔实现门/前备箱/尾门开合），由于源模型是双排座 GT 比例而非真车 2+2 中置轮廓，外形为近似复刻。
> 尚未在实车上验证灯光位置与车机信号对应关系；如果你手上有其他 Roadster 成品包，按下面「从成品包转换」一条命令即可收录。

## 快速开始：从别的订阅仓库收录模型

```sh
# 直接从 GitHub 仓库（默认 main 分支，可加 @branch）下载并收录所有新模型
python tools/merge_repo.py . https://github.com/Zhangtaiy/tesla-apviz-models-ty

# 只收录指定 id；已存在的 id 用 --bump 替换并升版本（patch/minor/major）
python tools/merge_repo.py . https://github.com/用户/仓库 --ids roadster,rb22 --bump patch

# 也可以先用 --dry-run 看会收录哪些模型
python tools/merge_repo.py . https://github.com/用户/仓库 --dry-run
```

## 快速开始：从成品包转换

需要准备：**原厂包**（从车机复制的 `/usr/tesla/UI/assets/ap_visualization.zip`，仅本地使用，不要提交）和**成品包**。成品包支持三种形态：

- 完整的 `ap_visualization.zip`（原厂文件 + 模型已合并，Godot 3.2.2 格式）；
- 增量 zip / 目录（只含 `Ego/`、`.import/` 下的新增或替换文件）；
- 与 `ap_visualization.zip` 同布局的目录。

步骤如下（在仓库根目录执行）：

```sh
# 1) 把模型条目写进 apviz.json（id 只含小写字母和数字，发布后不再改）
#    原厂包 SHA-256 用 certutil -hashfile <原厂包> SHA256（Windows）或 sha256sum <原厂包> 得到
python tools/new_model.py mycar "我的车" --car MODEL_3 --base <原厂包sha256>

# 2) 提取并校验（BASE 指向你车上的原厂包；--preview 可选，把 spin_*.jpg / shot_*.jpg 一并复制）
#    Windows PowerShell: $env:BASE = "D:\path\ap_visualization.zip"
#    bash:               export BASE="/path/ap_visualization.zip"
python tools/import_model.py . mycar D:\path\roadster_pack.zip --preview D:\path\preview

# 3) （可选）补齐缺失的预览图后再回填清单
python tools/pack.py .

# 4) 校验清单是最新的
python tools/pack.py --check .
```

`import_model.py` 会拒绝：成品包缺少原厂文件（完整包）、改动 `Ego/` 与 `.import/` 之外的文件、增量包没有替换任何原厂文件等情况。
预览图不会自动渲染（需要 Godot 3.2.2 + Xvfb，见 `docs/format.md`），没有预览图也能正常下载切换，但车机上的 360° 预览会为空。

之后 `git add -A && git commit && git push` 到公开的 GitHub / GitLab 仓库即可。
在车机应用里打开「车辆模型 → 订阅 → 添加仓库」，填入 `https://github.com/<你>/<仓库>`（末尾可加 `@分支或标签`），
信任并添加后在「模型」页下载，驻车（P 挡）点「使用」切换。

> 不想用本仓库工具时，也可以直接复制上游 [`DooperJ/tesla-apviz-models`](https://github.com/DooperJ/tesla-apviz-models)
> 的格式与 `tools/`，本仓库的 `apviz.json` 与它完全兼容。

## `apviz.json` 中手写的字段

```json
{
 "id": "mycar",
 "name": "我的车",
 "version": "1.0",
 "author": "你的名字",
 "description": "两句话以内：是什么车，有哪些动作。",
 "changes": "这一版改了什么，一句话。",
 "requires": {
  "cars": ["MODEL_3"],
  "base_sha256": ["<原厂包 sha256>"]
 },
 "root": "models/mycar/resources",
 "pictures": "models/mycar/preview",
 "shot_titles": {"shot_flaps": "前后翼"}
}
```

- `base_sha256`：在哪些原厂包上测试过。不在列表里时应用会标「当前系统版本未测试」并在切换前提醒。
- `files`、`needs`、`preview`、`download_size` 由 `tools/pack.py` 自动填写，**不要手改**。
- `needs` 是模型引用但没有自带的原厂文件；原厂包缺任何一个、或模型没有替换任何原厂文件时，应用不允许使用。
- 内容变了必须升版本（`1.0` → `1.1`），已发布版本不要改内容。
- 同一时间只用一款模型，各模型在包内可复用相同路径（如 `Ego/F1/`），不会冲突。
- 只放 `Ego/` 和 `.import/` 下的文件；下载任意模型都会拉整个仓库，图片与文件不宜过多。

## 已验证的原厂包

Model 3 MCU2 原厂 `ap_visualization.zip` 的 SHA-256（可在 `new_model.py --base` 中直接使用）：

| 固件 | SHA-256 |
|---|---|
| `2026.26.200.11` | `de19bdb307f9d75a5684745602d7da0356d2a789592e6d827d0462460f74bcce` |
| `2025.45.32.1` | `a2581d407ed84973323ecd858d4871c890270b5e29cbd456a4a6959a6d94d6f7` |

其他固件请在 `apviz.json` 里换成自己车上的包哈希；手动安装或调试前务必备份原厂包。

## 已有的社区模型仓库

| 仓库 | 内容 | 适用 |
|---|---|---|
| [DooperJ/tesla-apviz-models](https://github.com/DooperJ/tesla-apviz-models) | F1 RB22（v1.3）、F1 SF-26（v1.1） | Model 3 MCU2（MODEL_3） |
| [rapRabbit/tesla-apviz-models-y](https://github.com/rapRabbit/tesla-apviz-models-y) | F1 RB22、SF-26 焕新 Y 适配（`Ego/Bayberry/Bayberry.tscn`） | 焕新 Model Y（MODEL_Y） |
| [daaaxie758-sys/tesla-apviz-models](https://github.com/daaaxie758-sys/tesla-apviz-models) | F1 RB22 老款 Y 适配（`Ego/Y/Model_Y_High.tscn`） | 老款 Model Y（MODEL_Y） |
| [Zhangtaiy/tesla-apviz-models-ty](https://github.com/Zhangtaiy/tesla-apviz-models-ty) | Cybertruck、AE86、Harrier（未上车验证） | Model 3 MCU2，需自行确认 |

## 风险提示

- 修改车机可视化资源存在风险：务必在 **P 挡** 操作，应用使用 `mount --bind` 无损覆盖，重启车机即恢复原厂。
- 模型包只允许替换 `Ego/` 与 `.import/` 下的文件，但 Godot 场景可携带脚本，请只订阅你信任的仓库。
- 本项目与 Tesla, Inc. 及各汽车 / 赛事品牌无任何官方关联，模型素材请自行确认授权。
