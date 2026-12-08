# 维护说明

独立 Mod：在 Argon Prime 与 Hatikvah's Choice I 之间加星区「新纪元 / New Dawn」。
和 [X4-MOD](https://github.com/WaylonZeng/X4-MOD)（AI 通讯）分开安装、分开开发。

玩家向说明在 README.md。坐标、门和矿的取舍在 docs/plan.md。

## 现状

- 第一版在 `newdawn_sector/`，针对 X4 9.0 的 diff / macro。
- 离线校验（选择器、门路径、schema）在写 Mod 时通过。**还没有进游戏实测。**
- 改星图必须完全重启。旧存档里门连接可能不更新，需要新档。

## 结构

- `content.xml`：id `newdawn_sector`，`save="true"`。这个文件不要写中文。
- `index/macros.xml`：`NewDawn_*` → `maps/newdawn/newdawn_map`。本体通配（`cluster_*` / `zone*` 等）不会抢这些名字。
- `maps/xu_ep2_universe/galaxy.xml`：空格 A `(-75000000, 43300000)` 加星域；`ClusterGate014To029` 改指新星区门 1；新连接 `NewDawnGateToHatikvah` 接希望之歌原版门。
- `maps/newdawn/newdawn_map.xml`：星域（背景借 Cluster_25）、星区、两扇朝向星区内部的原版加速器门。小行星带在西北，星云在东南。
- `libraries/region_definitions.xml`：按官方模板改名，半径 70 km。9.0 起产量不写在这里。
- `libraries/mapdefaults.xml`：名字、日照 1.5、`resourceareas`、`resourcebounds`。元素顺序必须是 identification → resourceareas → resourcebounds → area。
- `t/0001-l086.xml` 简体中文，`t/0001-l044.xml` 与 `t/0001.xml` 英文。文字页 `73500`。

星区 `god="false"` 且 `factionlogic="false"`：原版 `god.xml` 会往无主星区放海盗 / SCA 工厂，势力脚本也会来扩张。本体 md / aiscripts 里没有脚本按名字引用 `ClusterGate014To029` 这对门（当时未扫 DLC 包）。

## 本地检查

游戏原文件不要提交。`X4_GAME` 指向安装目录后运行 `extract_maps.bat`，再：

```bat
python tools/check_mod.py _deps/maps_ref
```

需要 `lxml`，以及解包得到的 `base/libraries`（含 xsd）和 `base/index/macros.xml`。

## 不要写进仓库

本机安装路径、存档目录、日志路径、Egosoft 用户目录编号。这些只留在自己电脑上。
