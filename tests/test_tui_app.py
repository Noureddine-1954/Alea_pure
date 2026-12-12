"""Full-screen chat (Textual), driven headless with the mock model."""

import asyncio

from alea.tui_app import AleaApp, Answer, Prompt


def drive(tmp_path, steps):
    async def main():
        app = AleaApp("mock", "s4", "en", "dark", str(tmp_path / "t.jsonl"))
        async with app.run_test(size=(100, 34)) as pilot:
            await pilot.pause()
            await steps(app, pilot)

    asyncio.run(main())


async def wait_idle(app, pilot):
    for _ in range(100):
        await pilot.pause(0.05)
        if not app.busy:
            return
    raise AssertionError("answer never finished")


def test_question_answer_history_and_commands(tmp_path):
    async def steps(app, pilot):
        await pilot.press(*"hello")
        await pilot.press("enter")
        await wait_idle(app, pilot)
        answers = app.query(Answer)
        assert len(answers) == 1
        assert "mock" in str(answers.first().query_one(".meta").render())
        assert not app.query("#welcome")  # the examples go once the chat starts
        assert app.query("#logo")  # the logo stays
        await pilot.press("up")  # history recalls the last question
        assert app.query_one(Prompt).text == "hello"
        app.query_one(Prompt).text = ""
        await pilot.press(*"/new", "enter")
        await pilot.pause()
        assert not app.query(Answer) and app.query("#welcome")
        logo = app.query_one("#logo")
        dark = str(logo.content.spans)
        await pilot.press("ctrl+t")
        assert app.theme == "alea-light"
        light = str(logo.content.spans)
        assert "#152740" in light and "#152740" not in dark  # navy → blue gradient now
        assert dark != light  # the logo's gradient follows the theme

    drive(tmp_path, steps)
    assert (tmp_path / "t.jsonl").read_text().count("\n") == 1  # one trace per question


def test_settings_change_keeps_conversation(tmp_path):
    async def steps(app, pilot):
        app.sess.history.append({"role": "user", "content": "x"})
        app._pick("mode", "s1")
        await pilot.pause()
        assert app.setting == "s1" and app.sess.history  # same conversation
        app._pick("lang", "fr")
        await pilot.pause()
        assert app.lang == "fr" and "↵ envoyer" in str(app.query_one("#bar .hint").render())

    drive(tmp_path, steps)
