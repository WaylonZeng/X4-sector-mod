# 新纪元星区（New Dawn Sector）

《X4：基石》（X4: Foundations）**9.0** 的独立 Mod。在 **Argon 之都（Argon Prime）** 和 **希望之歌的选择 I（Hatikvah's Choice I）** 之间加一个无主星区「新纪元 / New Dawn」，原来连接两地的超级高速公路改道穿过它。

星区里没有 NPC 空间站，有矿石、硅、冰、Nividium，以及氢、氦、甲烷。日照 1.5，适合当作玩家总部自己建站。

和 [AI 通讯 Mod](https://github.com/WaylonZeng/X4-MOD) 无关，可以单独安装、单独关闭。

| | |
|---|---|
| **游戏** | X4: Foundations 9.0（本体即可，不依赖官方 DLC） |
| **版本** | 001（2026-11-06） |
| **语言** | 英文、简体中文 |
| **许可** | [MIT](LICENSE)（本仓库原创文件）。游戏资源版权归 Egosoft |
| **实测** | 按 9.0 的星图数据结构写完，并用游戏 schema 做过离线校验。**还没有进游戏实测。** |

## 安装

1. 把文件夹 `newdawn_sector` 复制到游戏目录的 `extensions\newdawn_sector`（里面要能直接看到 `content.xml`）。
2. **完全退出并重新启动游戏。** 改星图不能在游戏里热重载。
3. 先用旧存档看地图：Argon 之都右上方应出现新星区，高速公路应改道经过它。门的连接是开局时生成的，旧存档里可能不变，那时请开新档。

`content.xml` 里 `save="true"`：用过这个 Mod 的存档以后不能关掉它，否则该存档读不了。

## 会改到什么

只改原版这对加速器门的**目的地**，不移动 Argon 之都和希望之歌里原有的门：

- `ClusterGate014To029` 改连到新星区朝向 Argon 的门
- 新连接 `NewDawnGateToHatikvah` 连到希望之歌原来的那扇门

星区属性 `god="false"`、`factionlogic="false"`，用来挡住原版往无主星区投放的海盗 / SCA 工厂，以及势力脚本来这里扩张。

和其他会改 `ClusterGate014To029` 或占用同一格星图坐标 `(-75000000, 43300000)` 的 Mod 会冲突。文字页 id 是 `73500`，如果另一个 Mod 用了同一页，游戏内名字会被盖掉。

## 本地校验（开发）

不要把游戏原文件提交进仓库。设置环境变量 `X4_GAME` 为 X4 安装目录（含 `*.cat` 的那一层），然后：

```bat
extract_maps.bat
pip install lxml
python tools/check_mod.py _deps/maps_ref
```

`extract_maps.bat` 也可以直接带上安装路径。解出来的文件在 `_deps/maps_ref/`，已被 `.gitignore` 排除。

设计记录见 [docs/plan.md](docs/plan.md)，维护笔记见 [CLAUDE.md](CLAUDE.md)。

## English

**New Dawn Sector** adds one unclaimed sector between Argon Prime and Hatikvah's Choice I and reroutes that superhighway through it. No NPC stations. Ore, silicon, ice, nividium, hydrogen, helium, and methane are present. Sunlight is 1.5.

Copy `newdawn_sector` into `extensions\newdawn_sector` and fully restart the game. Saves that load this mod need it forever (`save="true"`). Existing saves may keep the old gate link; start a new game if the sector or the highway does not update.

Written against the 9.0 map format and checked offline against the game schemas. It has not been tested in-game yet.
