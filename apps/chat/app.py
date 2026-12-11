"""Alea chat: Gradio UI with model/setting pickers, inline figures and a trace panel. Start with `make chat`."""

from __future__ import annotations

import gradio as gr

from alea.agent.config import CONFIGS
from alea.ui import Session, chat_messages, trace_markdown

MODELS = sorted(p.stem for p in (CONFIGS / "models").glob("*.yaml"))
SETTINGS = ["s1", "s2", "s3", "s4"]
TITLE = {"fr": "ALEA · tuteur de probabilités", "en": "ALEA · probability tutor"}


def _search(query: str, k: int) -> list[dict]:
    from alea.rag.index import default_index
    from alea.rag.rank import balanced

    return [
        {"id": c.id, "title": c.title, "text": c.text[:600]}
        for c in balanced(default_index(), query, k)
    ]


def build() -> gr.Blocks:
    with gr.Blocks(title="ALEA") as demo:
        state = gr.State(None)
        title = gr.Markdown(f"## {TITLE['fr']}")
        with gr.Row():
            model = gr.Dropdown(MODELS, value="qwen35-4b", label="Modèle / model")
            setting = gr.Dropdown(SETTINGS, value="s4", label="Réglage / setting")
            lang = gr.Radio(["fr", "en"], value="fr", label="Langue / language")
            clear = gr.Button("Nouvelle conversation / new chat")
            pdf = gr.DownloadButton("PDF")
        with gr.Row():
            with gr.Column(scale=3):
                chat = gr.Chatbot(
                    height=560,
                    label="ALEA",
                    latex_delimiters=[
                        {"left": "$$", "right": "$$", "display": True},
                        {"left": "$", "right": "$", "display": False},
                    ],
                )
                box = gr.Textbox(
                    placeholder="Pose ta question… / ask your question…", show_label=False
                )
            with gr.Column(scale=2):
                trace = gr.Markdown("*Trace*", label="Trace")

        def send(msg, history, sess, m, s, lg):
            if not msg.strip():
                return history, sess, gr.update(), ""
            if sess is None or (sess.model, sess.setting, sess.lang) != (m, s, lg):
                sess = Session(model=m, setting=s, lang=lg)
            history = (history or []) + [{"role": "user", "content": msg}]
            rec = sess.ask(msg, search=_search)
            return history + chat_messages(rec), sess, trace_markdown(rec, lg), ""

        box.submit(send, [box, chat, state, model, setting, lang], [chat, state, trace, box])
        clear.click(lambda: ([], None, "*Trace*"), None, [chat, state, trace])

        def export_pdf(sess):
            from alea.export import to_pdf

            if sess is None or sess.last is None:
                return gr.update()
            return to_pdf(sess.last, sess.trace_path.parent / "export" / "solution.pdf")

        pdf.click(export_pdf, state, pdf)
        lang.change(lambda lg: f"## {TITLE[lg]}", lang, title)
    return demo


if __name__ == "__main__":
    build().launch(server_name="127.0.0.1", server_port=7860)
