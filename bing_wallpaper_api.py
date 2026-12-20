# -*- coding: utf-8 -*-
"""
必应每日一图 · 多国家/地区采集版
数据源全部使用必应官方 API

数据源（官方）：
    https://www.bing.com/hp/api/model?mkt=<市场>      主接口，字段齐全
    https://www.bing.com/HPImageArchive.aspx?...      备用接口（主接口失败时回退）

存储结构（统一放在 JSON 目录下，再按 地区/年/月/日 分类）：
    JSON/<mkt>/<YYYY>/<MM>/<DD>.json
    例：JSON/zh-CN/2026/12/20.json、JSON/en-US/2026/12/20.json

JSON 字段（在原 8 字段基础上增加 copyright / urlbase / hsh，共 11 个）：
    date / headline / title / description /
    image_url / image_url_jpg / image_url_uhd / main_text /
    copyright / urlbase / hsh
    其中 copyright/urlbase/hsh 来自 HPImageArchive 接口

每次采集完成后，用当天 zh-CN 壁纸自动刷新 README.md 顶部的图片、
Today 行和 UpdateTime，使仓库首页的展示图每天更新。

用法：
    python bing_wallpaper_api.py            # 采集 MARKETS 中所有市场
    python bing_wallpaper_api.py en-US ja-JP  # 只采集指定市场

注意：
    必应会按访问 IP 的市场本地化结果。若运行在中国大陆 IP 上，mkt 参数可能被
    忽略，导致所有市场拿到同一张中文壁纸；部署到 GitHub Actions（海外 IP）即正常。
    脚本会检测并打印警告。
"""

import json
import os
import re
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urljoin

import requests

# 北京时间时区：优先用系统 tzdata，缺失时回退到固定 UTC+8（避免依赖 tzdata 包）
try:
    from zoneinfo import ZoneInfo
    CN_TZ = ZoneInfo("Asia/Shanghai")
except Exception:
    CN_TZ = timezone(timedelta(hours=8))

# ------------------------- 配置区 -------------------------
# 要采集的必应市场（国家/地区），可自行增删
MARKETS = [
    "zh-CN",
    "en-US", "en-GB", "en-CA",
    "ja-JP",
    "de-DE", "fr-FR", "it-IT", "es-ES", "pt-BR",
    "hi-IN",
]

# 使用 cn.bing.com 域名的市场（其余用 www.bing.com，与示例仓库图片域名风格一致）
CN_MARKETS = {"zh-CN"}

# 数据输出根目录：脚本所在目录下的 JSON 文件夹
# 最终结构：JSON/<市场>/<年>/<月>/<日>.json
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "JSON")

# 采集完成后用当天 zh-CN 壁纸刷新 README 顶部的图片与文字
README_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "README.md")
README_MARKET = "zh-CN"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
TIMEOUT = 15
RETRY = 3
# ---------------------------------------------------------


class BingWallpaper:
    def __init__(self, mkt: str) -> None:
        self.mkt = mkt
        self.base = "https://cn.bing.com/" if mkt in CN_MARKETS else "https://www.bing.com/"
        self.headers = {
            "User-Agent": USER_AGENT,
            "Accept-Language": f"{mkt},en;q=0.8",
        }

    # ---------- 通用 GET(JSON) ----------
    def _get_json(self, url: str):
        for attempt in range(1, RETRY + 1):
            try:
                resp = requests.get(url, headers=self.headers, timeout=TIMEOUT)
                resp.raise_for_status()
                return resp.json()
            except Exception as e:
                print(f"  [{self.mkt}] 请求失败({attempt}/{RETRY}) {url}: {e}")
                if attempt < RETRY:
                    time.sleep(2)
        return None

    # ---------- 官方接口 A：hp/api/model ----------
    def get_hp_model(self):
        model_url = f"{self.base}hp/api/model?mkt={self.mkt}&setmkt={self.mkt}"
        return self._get_json(model_url)

    # ---------- 官方接口 B：HPImageArchive（备用） ----------
    def get_archive(self):
        url = (
            f"{self.base}HPImageArchive.aspx?format=js&idx=0&n=1&mkt={self.mkt}"
        )
        return self._get_json(url)

    @staticmethod
    def _date_from_ssd(ssd: str) -> str:
        """Ssd: 20261220 -> 2026-12-20"""
        s = (ssd or "").strip()
        if len(s) >= 8 and s[:8].isdigit():
            return f"{s[:4]}-{s[4:6]}-{s[6:8]}"
        return datetime.now(CN_TZ).strftime("%Y-%m-%d")

    @staticmethod
    def _img_id_from_url(url: str) -> str:
        """从 Image.Url 提取图片 ID，用于拼 UHD 地址"""
        if "?id=" not in url:
            return ""
        return url.split("?id=")[-1].split("&")[0].rsplit("_", 1)[0]

    def parse_model(self, data: dict, archive: dict = None) -> dict:
        """把官方 model JSON 解析成示例仓库的字段格式；
        archive 用于补充 copyright / urlbase / hsh（这三个字段只在 HPImageArchive 里有）"""
        media = (data.get("MediaContents") or [])
        if not media:
            return None
        item = media[0]
        ic = item.get("ImageContent") or {}
        image = ic.get("Image") or {}

        url_webp = urljoin(self.base, image.get("Url", ""))
        url_jpg = urljoin(self.base, image.get("Wallpaper", image.get("Url", "")))

        img_id = self._img_id_from_url(image.get("Url", ""))
        url_uhd = (
            f"https://cn.bing.com/th?id={img_id}_UHD.jpg" if img_id else url_jpg
        )

        date_str = self._date_from_ssd(item.get("Ssd", ""))
        quick = ic.get("QuickFact") or {}

        # 从 archive 接口补 copyright / urlbase / hsh；拿不到时用 model 里的信息兜底
        arch_im = {}
        if archive and archive.get("images"):
            arch_im = archive["images"][0]
        copyright = arch_im.get("copyright", "") or ic.get("Copyright", "")
        urlbase = arch_im.get("urlbase", "") or (f"/th?id={img_id}" if img_id else "")
        hsh = arch_im.get("hsh", "")

        return {
            "date": date_str,
            "headline": ic.get("Headline", ""),
            "title": ic.get("Title", ""),
            "description": ic.get("Description", ""),
            "image_url": url_webp,
            "image_url_jpg": url_jpg,
            "image_url_uhd": url_uhd,
            "main_text": quick.get("MainText", ""),
            "copyright": copyright,
            "urlbase": urlbase,
            "hsh": hsh,
        }

    def parse_archive(self, data: dict) -> dict:
        """备用接口解析：该接口字段较少，仅 ImageContent 无 description/main_text"""
        images = data.get("images") or []
        if not images:
            return None
        im = images[0]
        urlbase = im.get("urlbase", "")
        url_webp = urljoin(self.base, im.get("url", ""))
        url_jpg = f"https://cn.bing.com{urlbase}_1920x1200.jpg" if urlbase else url_webp
        url_uhd = f"https://cn.bing.com{urlbase}_UHD.jpg" if urlbase else url_webp
        full = im.get("fullstartdate", "")
        return {
            "date": self._date_from_ssd(full[:8]),
            "headline": im.get("title", ""),
            "title": im.get("copyright", "").split(" (©")[0],
            "description": "",
            "image_url": url_webp,
            "image_url_jpg": url_jpg,
            "image_url_uhd": url_uhd,
            "main_text": "",
            "copyright": im.get("copyright", ""),
            "urlbase": urlbase,
            "hsh": im.get("hsh", ""),
        }

    # ---------- 获取并解析 ----------
    def get_bing_img(self) -> dict:
        model = self.get_hp_model()
        if model and model.get("MediaContents"):
            # 检测 IP 本地化：若官方返回的市场与请求市场不符，给出警告
            returned_market = ""
            try:
                returned_market = model["MediaContents"][0].get("Market", "")
            except Exception:
                pass
            if returned_market and returned_market.lower() != self.mkt.lower():
                print(
                    f"  [{self.mkt}] 警告：官方返回市场为 {returned_market}，"
                    f"与请求市场不一致（多半是 IP 本地化所致）"
                )
            # 额外请求 archive 接口，补充 copyright / urlbase / hsh
            archive = self.get_archive()
            return self.parse_model(model, archive)

        print(f"  [{self.mkt}] 主接口无数据，回退 HPImageArchive")
        archive = self.get_archive()
        return self.parse_archive(archive) if archive else None

    # ---------- 存储 ----------
    def save(self, result: dict) -> str:
        date = datetime.strptime(result["date"], "%Y-%m-%d")
        year = date.strftime("%Y")
        dirname = date.strftime("%Y/%m")          # 年/月
        filename = date.strftime("%d") + ".json"  # 日.json
        out_dir = os.path.join(OUTPUT_DIR, self.mkt, dirname)
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, filename)
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(result, fp, ensure_ascii=False, indent=4)

        # GitHub 网页会把「只有子目录、没有文件」的层级折叠成 a/b/c 一行显示。
        # 在中间层放占位文件，让它逐级展开：JSON -> 市场 -> 年 -> 月 -> 日.json
        for keep_path in (
            os.path.join(OUTPUT_DIR, ".gitkeep"),
            os.path.join(OUTPUT_DIR, self.mkt, ".gitkeep"),
            os.path.join(OUTPUT_DIR, self.mkt, year, ".gitkeep"),
        ):
            if not os.path.exists(keep_path):
                with open(keep_path, "w", encoding="utf-8") as fp:
                    fp.write("")
        return path


def refresh_readme(result: dict) -> None:
    """用当天 zh-CN 壁纸刷新 README 顶部的图片、标题与更新时间。
    只替换固定标记之间的内容，其余部分保持不变。"""
    if not os.path.exists(README_PATH):
        print("[README] 未找到 README.md，跳过刷新")
        return

    with open(README_PATH, "r", encoding="utf-8") as fp:
        text = fp.read()

    title = result.get("title", "")
    headline = result.get("headline", "")
    image_url = result.get("image_url", "")
    now = datetime.now(CN_TZ).strftime("%Y-%m-%d %H:%M:%S")

    # 图片行
    text = re.sub(
        r"^!\[.*?\]\(.*?\)$",
        f"![{title}]({image_url})",
        text,
        count=1,
        flags=re.M,
    )
    # Today 行
    text = re.sub(
        r"^Today: .*$",
        f"Today: [{title}]({image_url}) - {headline}",
        text,
        count=1,
        flags=re.M,
    )
    # UpdateTime 行
    text = re.sub(
        r"^UpdateTime：.*$",
        f"UpdateTime：{now}",
        text,
        count=1,
        flags=re.M,
    )

    with open(README_PATH, "w", encoding="utf-8") as fp:
        fp.write(text)
    print("[README] 顶部壁纸与信息已刷新")


def main() -> None:
    import sys
    markets = sys.argv[1:] if len(sys.argv) > 1 else MARKETS

    zh_result = None
    for mkt in markets:
        print(f"[{mkt}] 开始采集 ...")
        bot = BingWallpaper(mkt)
        result = bot.get_bing_img()
        if not result:
            print(f"[{mkt}] 未获取到数据，跳过")
            continue
        path = bot.save(result)
        # 相对脚本所在目录显示，路径里带上 JSON 前缀，更直观
        show_path = os.path.relpath(path, os.path.dirname(os.path.abspath(__file__)))
        print(f"[{mkt}] 已保存 -> {show_path}")
        if mkt == README_MARKET:
            zh_result = result

    if zh_result:
        refresh_readme(zh_result)


if __name__ == "__main__":
    main()
