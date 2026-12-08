"""本地自查（不用开游戏）：把 Mod 的补丁真的打到游戏原文件上，检查选择器都能命中、连接路径都能走通。

用法：python tools/check_mod.py <游戏星图文件目录>
  目录 = extract_maps.bat 解出来的 _deps/maps_ref（里面有 base/ 和 ego_dlc_*/），
  另外需要 base/libraries/{mapdefaults,region_definitions}.xml 和 base/index/macros.xml（可选）。
"""
import re
import sys
from pathlib import Path
from lxml import etree

MOD = Path(__file__).resolve().parents[1] / "newdawn_sector"
errors = []


def err(msg):
    errors.append(msg)
    print("  ✗", msg)


def apply_diff(base_root, diff_path):
    diff = etree.parse(str(diff_path)).getroot()
    for op in diff:
        if not isinstance(op.tag, str):
            continue
        sel = op.get("sel")
        hits = base_root.getroottree().xpath(sel)
        if len(hits) != 1:
            err(f"{diff_path.name}: <{op.tag} sel=\"{sel}\"> 命中 {len(hits)} 处（应为 1）")
            continue
        h = hits[0]
        if op.tag == "add":
            for child in op:
                if isinstance(child.tag, str):
                    h.append(child)
        elif op.tag == "replace":
            if isinstance(h, etree._ElementUnicodeResult) or isinstance(h, str):
                h.getparent().set(h.attrname, op.text)
            else:
                h.getparent().replace(h, op[0])
        elif op.tag == "remove":
            h.getparent().remove(h)
    return base_root


def macros_by_name(*roots):
    out = {}
    for r in roots:
        for m in r.iter("macro"):
            if m.get("name"):
                out[m.get("name").lower()] = m
    return out


def main(argv):
    ref = Path(argv[0]) if argv else Path("_deps/maps_ref")
    base = ref / "base" / "maps" / "xu_ep2_universe"
    print("1) 星图补丁 galaxy.xml")
    galaxy = etree.parse(str(base / "galaxy.xml")).getroot()
    dlc_galaxies = sorted(ref.glob("ego_dlc_*/maps/xu_ep2_universe/galaxy.xml"))
    for d in dlc_galaxies:
        apply_diff(galaxy, d)
    occupied = {}
    for c in galaxy.iter("connection"):
        if c.get("ref") == "clusters":
            p = c.find("offset/position")
            xy = (float(p.get("x")), float(p.get("z"))) if p is not None else (0.0, 0.0)
            occupied[xy] = c.get("name")
    apply_diff(galaxy, MOD / "maps/xu_ep2_universe/galaxy.xml")
    mine = galaxy.xpath("//connection[@name='NewDawn_Cluster_connection']/offset/position")[0]
    pos = (float(mine.get("x")), float(mine.get("z")))
    if pos in occupied:
        err(f"新星域的位置 {pos} 已经被 {occupied[pos]} 占了")
    else:
        near = sorted((abs(complex(*pos) - complex(*p)) / 1e6, n) for p, n in occupied.items())[:3]
        print(f"  ✓ 新星域 {pos} 空着；最近的邻居 {[(round(d, 2), n) for d, n in near]}")

    print("2) 连接路径（加速器门）")
    clusters = [etree.parse(str(f)).getroot() for f in [base / "clusters.xml", base / "sectors.xml", base / "zones.xml"]]
    for f in ref.glob("ego_dlc_*/maps/xu_ep2_universe/*.xml"):
        if f.name != "galaxy.xml":
            try:
                clusters.append(etree.parse(str(f)).getroot())
            except Exception:
                pass
    mymap = etree.parse(str(MOD / "maps/newdawn/newdawn_map.xml")).getroot()
    macros = macros_by_name(galaxy, mymap, *clusters)

    def walk(names):
        """从银河开始按连接名一路往下走，最后应该是 ref=gates 的连接"""
        cur = macros["xu_ep2_universe_macro"]
        for i, n in enumerate(names):
            conn = cur.xpath(f"connections/connection[@name='{n}']")
            if not conn:
                return f"在 {cur.get('name')} 里找不到连接 {n}"
            conn = conn[0]
            if i == len(names) - 1:
                return None if conn.get("ref") == "gates" else f"{n} 不是门（ref={conn.get('ref')}）"
            ref_ = conn.find("macro").get("ref")
            if not ref_ or ref_.lower() not in macros:
                return f"找不到宏 {ref_}"
            cur = macros[ref_.lower()]
        return None

    def split_path(path):
        return [p for p in path.split("/") if p and p != ".."]

    for c in galaxy.xpath("//connection[@ref='destination']"):
        if not ("NewDawn" in etree.tostring(c, encoding=str) or c.get("name") == "ClusterGate014To029"):
            continue
        a = split_path(c.get("path"))
        b = split_path(c.find("macro").get("path"))
        for side in (a, b):
            r = walk(side)
            if r:
                err(f"{c.get('name')}: {'/'.join(side)} → {r}")
            else:
                print(f"  ✓ {c.get('name')}: …/{side[-1]}")
    # 每个原版门只能被连一次
    used = {}
    for c in galaxy.xpath("//connection[@ref='destination']"):
        for p in (c.get("path"), c.find("macro").get("path")):
            gate = split_path(p)[-1]
            used.setdefault(gate, []).append(c.get("name"))
    dup = {g: v for g, v in used.items() if len(v) > 1}
    if dup:
        err(f"有门被连了不止一次：{dup}")
    else:
        print("  ✓ 每个门只连了一条")

    print("3) 其他补丁")
    lib = ref / "base" / "libraries"
    md = etree.parse(str(lib / "mapdefaults.xml")).getroot()
    apply_diff(md, MOD / "libraries/mapdefaults.xml")
    for name in ("NewDawn_Cluster_macro", "NewDawn_Sector_macro"):
        if not md.xpath(f"//dataset[@macro='{name}']"):
            err(f"mapdefaults 里没有 {name}")
    rd = etree.parse(str(lib / "region_definitions.xml")).getroot()
    apply_diff(rd, MOD / "libraries/region_definitions.xml")
    for r in mymap.xpath("//region/@ref"):
        if not rd.xpath(f"//region[@name='{r}']"):
            err(f"区域定义 {r} 不存在")
    known = set(re.findall(r'resourcearea amount="\d+" ref="([^"]+)"', (lib / "mapdefaults.xml").read_text(encoding="utf-8")))
    for r in md.xpath("//dataset[@macro='NewDawn_Sector_macro']//resourcearea/@ref"):
        if r not in known:
            err(f"资源区 {r} 原版没用过")
    idx = ref / "base" / "index" / "macros.xml"
    if idx.exists():
        ix = etree.parse(str(idx)).getroot()
        pats = [e.get("name") for e in ix.iter("entry") if "*" in e.get("name", "")]
        for m in macros_by_name(mymap):
            for p in pats:
                if re.fullmatch(p.lower().replace("*", ".*"), m):
                    err(f"{m} 会被原版通配 {p} 抢走")
        apply_diff(ix, MOD / "index/macros.xml")
    texts = {}
    for f in (MOD / "t").glob("*.xml"):
        t = etree.parse(str(f)).getroot()
        for pg in t.iter("page"):
            for x in pg.iter("t"):
                texts.setdefault(f.name, set()).add((pg.get("id"), x.get("id")))
    for f, ids in texts.items():
        for ref_ in re.findall(r"\{(73500),\s*(\d+)\}", (MOD / "libraries/mapdefaults.xml").read_text(encoding="utf-8")):
            if ref_ not in ids:
                err(f"{f} 缺文字 {ref_}")
    print("4) 用游戏自带的 schema 校验（有 xsd 才做：base/libraries/{libraries,common,region_definitions,diff}.xsd）")
    def xsd(name):
        f = lib / name
        return etree.XMLSchema(etree.parse(str(f))) if f.exists() else None
    dx = xsd("diff.xsd")
    if dx is not None:
        for f in ["maps/xu_ep2_universe/galaxy.xml", "libraries/mapdefaults.xml",
                  "libraries/region_definitions.xml", "index/macros.xml"]:
            if not dx.validate(etree.parse(str(MOD / f))):
                err(f"{f} 不符合补丁格式：{dx.error_log.last_error}")
        print("  ✓ 补丁格式（diff.xsd）") if not errors else None
    lx = xsd("libraries.xsd")
    if lx is not None:
        if lx.validate(md.getroottree()):
            print("  ✓ mapdefaults 打完补丁后符合 libraries.xsd（元素顺序、属性取值）")
        else:
            err(f"mapdefaults 打完补丁后不合格：{lx.error_log.last_error}")
    rx = xsd("region_definitions.xsd")
    if rx is not None:
        if rx.validate(rd.getroottree()):
            print("  ✓ region_definitions 打完补丁后符合 region_definitions.xsd")
        else:
            err(f"region_definitions 打完补丁后不合格：{rx.error_log.last_error}")
    print("完成：" + ("全部通过" if not errors else f"{len(errors)} 个问题"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
