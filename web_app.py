"""
FastAPI web server that exposes the DSL agent via HTTP APIs and serves a
lightweight chat front-end.
"""

import os
import uuid
from pathlib import Path
from typing import Dict, Optional, List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from interpreter.dsl_runtime import DSLRuntime
from interpreter.llm_intent import LLMIntentRecognizer
from interpreter.script_loader import load_scripts

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "frontend"


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None


class ResetRequest(BaseModel):
    session_id: Optional[str] = None


class SessionState:
    """Stores runtime state for a single chat session."""

    def __init__(self, session_id: str, ast: Dict[str, List[dict]]):
        self.id = session_id
        self.runtime = DSLRuntime(ast)
        self.last_intent: Optional[str] = None


def _build_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="DSL Agent Web API",
        description="Serve DSL-powered customer service agent with a web UI.",
        version="1.0.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Global shared state
    try:
        ast = load_scripts(str(BASE_DIR / "scripts"))
    except Exception as exc:  # pragma: no cover - startup guard
        raise RuntimeError(f"Failed to load DSL scripts: {exc}") from exc

    api_key = os.environ.get("DOUBAO_API_KEY", "demo-key")
    intent_recognizer = LLMIntentRecognizer(api_key=api_key)
    sessions: Dict[str, SessionState] = {}

    def _get_or_create_session(session_id: Optional[str]) -> SessionState:
        sid = session_id or str(uuid.uuid4())
        if sid not in sessions:
            sessions[sid] = SessionState(sid, ast)
        return sessions[sid]

    def _process_message(session: SessionState, message: str) -> Dict:
        """Run the DSL runtime with the incoming user message."""
        runtime = session.runtime
        collected: List[str] = []
        recognized: Optional[str] = None
        user_lower = message.lower().strip()
        cancel_tokens = ["取消", "退货", "退单", "退款", "不想要", "不要了"]
        manual_tokens = ["转人工", "人工客服", "真人客服", "人工帮助", "人工服务"]

        if not message.strip():
            raise HTTPException(status_code=400, detail="message cannot be empty")

        if runtime.is_active():
            # 对正在进行的会话，优先识别取消或转人工并强制切换
            if any(tok in user_lower for tok in cancel_tokens) and runtime.current_intent != "ORDER_CANCEL":
                runtime.reset()
                recognized = "ORDER_CANCEL"
                reply = runtime.start_intent("ORDER_CANCEL", initial_input=message)
            elif any(tok in user_lower for tok in manual_tokens) and runtime.current_intent != "MANUAL_SUPPORT":
                runtime.reset()
                recognized = "MANUAL_SUPPORT"
                reply = runtime.start_intent("MANUAL_SUPPORT", initial_input=message)
            else:
                reply = runtime.execute_step(message)
        else:
            pending = runtime.variables.pop("__auto_intent", None)
            if pending:
                pref = runtime.start_intent(pending)
                if pref:
                    collected.append(pref)
                reply = runtime.execute_step(message)
            else:
                # 重新开始新意图前先清理上一次对话的变量，防止旧变量串扰
                runtime.reset()
                # 新对话优先直连取消或人工，避免 LLM 误判
                if any(tok in user_lower for tok in manual_tokens):
                    recognized = "MANUAL_SUPPORT"
                elif any(tok in user_lower for tok in cancel_tokens):
                    recognized = "ORDER_CANCEL"
                else:
                    recognized = intent_recognizer.recognize_intent(message)
                session.last_intent = recognized
                reply = runtime.start_intent(recognized, initial_input=message)

        if reply:
            collected.append(reply)

        # Handle chained auto intents if the previous intent ended early
        while not runtime.is_active():
            auto_intent = runtime.variables.pop("__auto_intent", None)
            if not auto_intent:
                break
            follow = runtime.start_intent(auto_intent)
            if follow:
                collected.append(follow)

        # 选择可用的意图状态返回给前端
        current_intent = runtime.current_intent
        if current_intent:
            session.last_intent = current_intent
        intent_for_ui = current_intent or recognized or session.last_intent

        return {
            "messages": collected,
            "intent": intent_for_ui,
            "waiting_for_input": runtime.waiting_for_input,
            # expose user variables only (skip internal leading underscore)
            "variables": {
                k: v for k, v in runtime.variables.items() if not str(k).startswith("_")
            },
        }

    @app.get("/api/health")
    def health() -> Dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/intents")
    def list_intents() -> Dict[str, List[str]]:
        return {"intents": sorted(ast.keys())}

    @app.post("/api/chat")
    def chat(payload: ChatRequest) -> Dict:
        session = _get_or_create_session(payload.session_id)
        try:
            result = _process_message(session, payload.message)
        except HTTPException:
            raise
        except Exception as exc:  # pragma: no cover - runtime guard
            raise HTTPException(status_code=500, detail=str(exc)) from exc

        return {
            "session_id": session.id,
            **result,
        }

    @app.post("/api/session/reset")
    def reset_session(payload: ResetRequest) -> Dict[str, str]:
        if payload.session_id and payload.session_id in sessions:
            del sessions[payload.session_id]
        return {"status": "reset"}

    if STATIC_DIR.exists():
        app.mount("/web", StaticFiles(directory=str(STATIC_DIR), html=True), name="web")

        @app.get("/")
        def root() -> RedirectResponse:
            return RedirectResponse(url="/web/")
    else:  # pragma: no cover - fallback if assets missing
        @app.get("/")
        def root_fallback() -> Dict[str, str]:
            return {"message": "Front-end not built yet."}

    return app


app = _build_app()


if __name__ == "__main__":  # pragma: no cover
    import uvicorn

    uvicorn.run("web_app:app", host="0.0.0.0", port=8000, reload=True)
