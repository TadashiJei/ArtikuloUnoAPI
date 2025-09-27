from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.core.config import settings
from app.models.answer import AnswerRequest, AnswerResponse, CorpusSource, WebSource
from app.services.rag import RAGService
from app.services.web_search.google_cse import GoogleCSE
from app.services.llm.gemini_provider import GeminiProvider
from app.services.llm.perplexity_provider import PerplexityProvider

router = APIRouter(prefix="/answer", tags=["answer"])


@router.post("", response_model=AnswerResponse)
def answer(req: AnswerRequest):
    rag = RAGService()
    if rag.store.count() == 0:
        raise HTTPException(status_code=503, detail="Vector index not built yet. Run scripts/build_index.py first.")

    corpus_texts, scores, urls, doc_ids, titles, chunk_ids = rag.retrieve(req.question, k=req.top_k)

    web_sources = []
    web_snippets = []
    if req.use_cse and settings.GOOGLE_CSE_API_KEY and settings.GOOGLE_CSE_CX:
        cse = GoogleCSE(settings.GOOGLE_CSE_API_KEY, settings.GOOGLE_CSE_CX)
        items = cse.search(req.question, num=req.web_k)
        for it in items:
            web_sources.append(WebSource(title=it.get("title"), url=it.get("url"), snippet=it.get("snippet")))
            if it.get("snippet"):
                web_snippets.append(f"{it.get('title','')} - {it.get('snippet')}\nURL: {it.get('url')}")

    prompt = RAGService.build_prompt(req.question, corpus_texts, web_snippets)

    if settings.RAG_PROVIDER.lower() == "gemini":
        if not settings.GEMINI_API_KEY:
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured")
        provider = GeminiProvider(api_key=settings.GEMINI_API_KEY, model=settings.GEMINI_MODEL)
    elif settings.RAG_PROVIDER.lower() == "perplexity":
        if not settings.PERPLEXITY_API_KEY:
            raise HTTPException(status_code=500, detail="PERPLEXITY_API_KEY not configured")
        provider = PerplexityProvider(api_key=settings.PERPLEXITY_API_KEY, model=settings.PERPLEXITY_MODEL)
    else:
        raise HTTPException(status_code=400, detail="Unsupported RAG provider")

    answer_text = provider.generate(prompt)

    corpus_sources = []
    for i, text in enumerate(corpus_texts):
        corpus_sources.append(
            CorpusSource(
                doc_id=doc_ids[i],
                url=urls[i],
                title=(titles[i] if i < len(titles) else None),
                score=float(scores[i]) if i < len(scores) else None,
            )
        )

    return AnswerResponse(answer=answer_text, corpus_sources=corpus_sources, web_sources=web_sources)


@router.post("/stream")
def answer_stream(req: AnswerRequest):
    rag = RAGService()
    if rag.store.count() == 0:
        raise HTTPException(status_code=503, detail="Vector index not built yet. Run scripts/build_index.py first.")

    corpus_texts, scores, urls, doc_ids, titles, chunk_ids = rag.retrieve(req.question, k=req.top_k)

    web_snippets = []
    if req.use_cse and settings.GOOGLE_CSE_API_KEY and settings.GOOGLE_CSE_CX:
        cse = GoogleCSE(settings.GOOGLE_CSE_API_KEY, settings.GOOGLE_CSE_CX)
        items = cse.search(req.question, num=req.web_k)
        for it in items:
            if it.get("snippet"):
                web_snippets.append(f"{it.get('title','')} - {it.get('snippet')}\nURL: {it.get('url')}")

    prompt = RAGService.build_prompt(req.question, corpus_texts, web_snippets)

    if settings.RAG_PROVIDER.lower() == "gemini":
        if not settings.GEMINI_API_KEY:
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured")
        provider = GeminiProvider(api_key=settings.GEMINI_API_KEY, model=settings.GEMINI_MODEL)
    elif settings.RAG_PROVIDER.lower() == "perplexity":
        if not settings.PERPLEXITY_API_KEY:
            raise HTTPException(status_code=500, detail="PERPLEXITY_API_KEY not configured")
        provider = PerplexityProvider(api_key=settings.PERPLEXITY_API_KEY, model=settings.PERPLEXITY_MODEL)
    else:
        raise HTTPException(status_code=400, detail="Unsupported RAG provider")

    def sse_events():
        try:
            for chunk in provider.stream_generate(prompt):
                if chunk:
                    yield f"data: {chunk}\n\n"
        except Exception as e:
            yield f"event: error\n" f"data: {str(e)}\n\n"

    return StreamingResponse(sse_events(), media_type="text/event-stream")


@router.get("/stream")
def answer_stream_get(
    question: str,
    top_k: int = 5,
    use_cse: bool = True,
    web_k: int = 3,
):
    rag = RAGService()
    if rag.store.count() == 0:
        raise HTTPException(status_code=503, detail="Vector index not built yet. Run scripts/build_index.py first.")

    corpus_texts, scores, urls, doc_ids, titles, chunk_ids = rag.retrieve(question, k=top_k)

    web_snippets = []
    if use_cse and settings.GOOGLE_CSE_API_KEY and settings.GOOGLE_CSE_CX:
        cse = GoogleCSE(settings.GOOGLE_CSE_API_KEY, settings.GOOGLE_CSE_CX)
        items = cse.search(question, num=web_k)
        for it in items:
            if it.get("snippet"):
                web_snippets.append(f"{it.get('title','')} - {it.get('snippet')}\nURL: {it.get('url')}")

    prompt = RAGService.build_prompt(question, corpus_texts, web_snippets)

    if settings.RAG_PROVIDER.lower() == "gemini":
        if not settings.GEMINI_API_KEY:
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured")
        provider = GeminiProvider(api_key=settings.GEMINI_API_KEY, model=settings.GEMINI_MODEL)
    elif settings.RAG_PROVIDER.lower() == "perplexity":
        if not settings.PERPLEXITY_API_KEY:
            raise HTTPException(status_code=500, detail="PERPLEXITY_API_KEY not configured")
        provider = PerplexityProvider(api_key=settings.PERPLEXITY_API_KEY, model=settings.PERPLEXITY_MODEL)
    else:
        raise HTTPException(status_code=400, detail="Unsupported RAG provider")

    def sse_events():
        try:
            for chunk in provider.stream_generate(prompt):
                if chunk:
                    yield f"data: {chunk}\n\n"
        except Exception as e:
            yield f"event: error\n" f"data: {str(e)}\n\n"

    return StreamingResponse(sse_events(), media_type="text/event-stream")
