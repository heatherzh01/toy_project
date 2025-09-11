from app.retrievers.rewrite import rewrite_query
from app.retrievers.hybrid import hybrid_search
from app.memory.vectorstore import VectorStore


def test_rewrite_identity():
    q = "What is consent?"
    out = __import__('asyncio').get_event_loop().run_until_complete(rewrite_query(q))
    assert out.strip() == q


def test_hybrid_returns_list(tmp_path):
    vs = VectorStore(persist_directory=str(tmp_path / ".chroma"))
    vs.add_texts(["consent is important"], [{"title": "doc1"}])
    res = hybrid_search("consent", vs, k=1)
    assert isinstance(res, list)
    assert res
