import sys
import time
import requests
from bs4 import BeautifulSoup
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

OUT = Path(__file__).parent.parent / "data" / "lectures"
OUT.mkdir(parents=True, exist_ok=True)

BASE = "https://www.feynmanlectures.caltech.edu"

CHAPTERS = [
    ("I_01", "vol1_ch01_atoms_in_motion"),
    ("I_02", "vol1_ch02_basic_physics"),
    ("I_03", "vol1_ch03_relation_physics_other_sciences"),
    ("I_04", "vol1_ch04_conservation_energy"),
    ("I_06", "vol1_ch06_probability"),
    ("I_22", "vol1_ch22_algebra"),
    ("I_37", "vol1_ch37_quantum_behavior"),
    ("I_38", "vol1_ch38_relation_wave_particle"),
    ("II_01", "vol2_ch01_electromagnetism"),
    ("III_01", "vol3_ch01_quantum_behavior"),
]


def fetch(url: str) -> str | None:
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        return r.text
    except Exception as e:
        print(f"  FAILED {url}: {e}")
        return None


def extract(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup.find_all(["script", "style", "nav", "header", "footer"]):
        tag.decompose()
    body = soup.find("div", class_="body") or soup.find("article") or soup.body
    text = body.get_text(separator="\n") if body else soup.get_text(separator="\n")
    lines = [l.strip() for l in text.splitlines()]
    return "\n".join(l for l in lines if l)


def main():
    for chap_id, name in CHAPTERS:
        url = f"{BASE}/{chap_id}.html"
        print(f"Fetching {url}")
        html = fetch(url)
        if not html:
            continue
        text = extract(html)
        (OUT / f"{name}.txt").write_text(text, encoding="utf-8")
        print(f"  Saved {len(text):,} chars")
        time.sleep(0.8)
    print(f"Done — {OUT}")


if __name__ == "__main__":
    main()
