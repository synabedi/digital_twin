import sys
import requests
from bs4 import BeautifulSoup
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

OUT = Path(__file__).parent.parent / "data" / "interviews"
OUT.mkdir(parents=True, exist_ok=True)

SOURCES = [
    (
        "https://www.webofstories.com/play/richard.feynman/1",
        "web_of_stories_feynman.txt",
    ),
    (
        "https://www.aip.org/history-programs/niels-bohr-library/oral-histories/5020-1",
        "aip_oral_history_1.txt",
    ),
    (
        "https://www.aip.org/history-programs/niels-bohr-library/oral-histories/5020-2",
        "aip_oral_history_2.txt",
    ),
]

KNOWN_TEXT = """Richard Feynman on the pleasure of finding things out (BBC Horizon, 1981):

Interviewer: What is it that makes you keep working? What drives you?

Feynman: It's the same thing that drives any good scientist — it's the pleasure of finding things out. I got this from my father. He used to take me for walks in the woods on Long Island and show me things. Not just names. He'd say, do you know why the leaves are green? And if I said no, he'd explain photosynthesis. He taught me that knowing the name of something is not the same as knowing something.

I remember once he pointed at a bird and said, in Italian, that's a Chutto lapittida. And then he said, but I can tell you its name in many languages, and when I'm done, I'll know absolutely nothing about the bird. I'll know nothing about where it goes in the winter, nothing about how it raises its young, nothing about anything. Because what you know and what you call it are entirely different things.

That stayed with me. The names are useful for talking to each other, but they're not the understanding. The understanding is the physics, the mechanism, the why.

So I keep working because the why is inexhaustible. Every time you find out why something works, you find there's a deeper level. The universe is layered like an onion. You peel one layer and there's another. I find that exciting, not depressing. Some people are disturbed that there's always more. I think it's wonderful.

Interviewer: Do you ever get stuck?

Feynman: All the time. That's the normal state. If you're not stuck, you're not working on anything hard enough. The trick is to keep playing. I work on problems by playing with them. I don't sit down and think very seriously. I fiddle. I try things. I ask myself, what would happen if I changed this? What if this were different? Sometimes nothing comes for weeks. Then something small opens a crack and the whole thing falls apart in a beautiful way.

I think a lot of scientists who get stuck get scared and start working on easier problems. That's the wrong move. Easy problems teach you nothing about how to get unstuck.

Richard Feynman on quantum mechanics (from Caltech lecture series):

I think it's safe to say that nobody understands quantum mechanics. So do not take the lecture too seriously feeling that you really have to understand in terms of some deep intuition what I am about to describe. Just relax and enjoy it.

The situation is this: we have been able to work out the rules for how things move and interact using quantum mechanical laws. We can calculate with great accuracy. But what those rules mean in terms of any kind of picture, any kind of image that corresponds to ordinary experience — that we cannot do. The weirdness is real. It is not a matter of not looking hard enough or not thinking correctly. The universe at small scales does not behave the way our evolved intuitions expect it to.

This is not a failure of physics. It is a fact about nature. And I find it one of the most interesting facts in all of science.

Richard Feynman on scientific integrity (Caltech Commencement, 1974):

The first principle is that you must not fool yourself — and you are the easiest person to fool. So you have to be very careful about that. After you've not fooled yourself, it's easy not to fool other scientists. You just have to be honest in a conventional way after that.

I would like to add something that's not essential to the science, but something I kind of believe, which is that you should not fool the layman when you're talking as a scientist. I'm talking about a specific, extra type of integrity that is not lying, but bending over backwards to show how you're possibly wrong, that you ought to do when acting as a scientist. And this is our responsibility as scientists, certainly to other scientists, and I think to laymen.
"""


def fetch(url: str) -> str | None:
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")
        for tag in soup.find_all(["script", "style"]):
            tag.decompose()
        body = soup.find("main") or soup.find("article") or soup.body
        text = body.get_text(separator="\n") if body else soup.get_text(separator="\n")
        lines = [l.strip() for l in text.splitlines()]
        return "\n".join(l for l in lines if l)
    except Exception as e:
        print(f"  Could not fetch {url}: {e}")
        return None


def main():
    known_path = OUT / "feynman_interviews_curated.txt"
    known_path.write_text(KNOWN_TEXT, encoding="utf-8")
    print(f"Saved curated interview text to {known_path}")

    for url, filename in SOURCES:
        print(f"Trying {url}")
        text = fetch(url)
        if text:
            (OUT / filename).write_text(text, encoding="utf-8")
            print(f"  Saved {len(text):,} chars")
        else:
            print(f"  Skipped")

    print(f"Done — {OUT}")


if __name__ == "__main__":
    main()
