import pathlib
from types import SimpleNamespace as N
from google import genai
from google.auth.credentials import AnonymousCredentials
from rag import Library, answer, cosine, make_embed, split
DOCS = str(pathlib.Path(__file__).parent / "docs")
WORDS = ["refund", "days", "open", "hour", "shop"]
fake = lambda text, task: [float(text.lower().count(w)) for w in WORDS]

def test_finds_right_document():
    assert Library(fake, DOCS).search("When do you open the shop?")[0]["source"] == "hours.md"
def test_prompt_has_docs_and_rules():
    seen = {}
    c = N(models=N(generate_content=lambda **k: seen.update(k) or N(text="ok")))
    out = answer(c, Library(fake, DOCS), "refund days?")
    assert "refunds.md" in seen["contents"] and "do not know" in seen["config"].system_instruction
    assert out["sources"]
def test_split_and_zero():
    assert len(split("a", "\n\n".join(["x" * 500] * 4))) == 4
    assert cosine([0, 0], [1, 1]) == 0.0
def test_real_client_accepts_the_call(monkeypatch):
    c = genai.Client(enterprise=True, project="p", location="global", credentials=AnonymousCredentials())
    got = {}
    monkeypatch.setattr(c._api_client, "request", lambda m, path, body, o=None: got.update(path=path, body=body) or (_ for _ in ()).throw(KeyError("stop")))
    try: make_embed(c)("hi", "RETRIEVAL_QUERY")
    except KeyError: pass
    assert "gemini-embedding-2" in got["path"]
