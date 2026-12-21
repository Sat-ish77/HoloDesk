"""The picture channel: look where='screen', then click by x and y. A fake
pyautogui stands in for the display; nothing here has seen a real screen."""

import pytest
from PIL import Image

from brain.policy import Risk
from brain.tools import ui
from brain.tools.registry import Tool, ToolContext, ToolError
from helpers import call, make_engine, say

CTX = ToolContext(source="text")


class FakeDisplay:
    """A 3840x2160 panel at 200% scaling: pyautogui works in 1920x1080."""

    def __init__(self):
        self.clicks, self.shade = [], 0

    def screenshot(self):
        return Image.new("RGB", (3840, 2160), (self.shade,) * 3)

    def size(self):
        return (1920, 1080)

    def click(self, x, y):
        self.clicks.append((x, y))
        self.shade = 200            # the click changes what is on screen


@pytest.fixture
def display(monkeypatch):
    fake = FakeDisplay()
    monkeypatch.setattr(ui.desktop, "_pyautogui", lambda: fake)
    monkeypatch.setattr(ui, "_work_window", lambda: (7, "Some Game"))
    monkeypatch.setattr(ui, "_name_at", lambda x, y: "")
    monkeypatch.setattr(ui.time, "sleep", lambda s: None)
    monkeypatch.setitem(ui._SHOT, "screen", None)
    monkeypatch.setitem(ui._SHOT, "full", None)
    monkeypatch.setitem(ui._SHOT, "task", None)
    monkeypatch.setitem(ui._SHOT, "origin", (0, 0))
    return fake


def test_looking_at_the_screen_returns_a_picture(display):
    out = ui.look({"where": "screen"}, CTX)
    assert out["screenshot"].startswith("data:image/jpeg;base64,")
    width, height = ui._SHOT["size"]
    assert width < 3840                                      # shrunk for the model, not sent at 4K
    assert f"{width}x{height}" in out["view"]


def test_a_click_in_the_picture_lands_on_the_matching_screen_point(display):
    ui.look({"where": "screen"}, CTX)
    width, height = ui._SHOT["size"]
    out = ui.click({"x": width // 2, "y": height // 2, "target": "Play button"}, CTX)
    (x, y), = display.clicks
    assert abs(x - 960) <= 2 and abs(y - 540) <= 2          # centre of the 1920x1080 space
    assert "screen changed" in out["message"] and out["screenshot"]


def test_a_click_that_changes_nothing_is_reported_as_a_possible_miss(display):
    ui.look({"where": "screen"}, CTX)
    display.click = lambda x, y: None
    assert "may have missed" in ui.click({"x": 10, "y": 10, "target": "Play"}, CTX)["message"]


def test_coordinates_need_a_picture_and_must_be_inside_it(display):
    with pytest.raises(ToolError, match="where='screen'"):
        ui.click({"x": 5, "y": 5, "target": "x"}, CTX)
    ui.look({"where": "screen"}, CTX)
    with pytest.raises(ToolError):
        ui.click({"x": 99999, "y": 5, "target": "x"}, CTX)
    with pytest.raises(ToolError):
        ui.click({"x": 5, "y": 5}, CTX)                      # no target: nothing to judge or confirm
    assert display.clicks == []


def test_a_pixel_click_is_held_when_its_name_or_what_is_under_it_is_risky(display, monkeypatch):
    ui.look({"where": "screen"}, CTX)
    assert ui._click_risk({"x": 5, "y": 5, "target": "Next page"}) == Risk.ACT
    assert ui._click_risk({"x": 5, "y": 5, "target": "Send"}) == Risk.DANGER
    monkeypatch.setattr(ui, "_name_at", lambda x, y: "Delete account")
    assert ui._click_risk({"x": 5, "y": 5, "target": "Next page"}) == Risk.DANGER   # the model's label is not trusted alone


def test_a_private_window_is_not_captured(display, monkeypatch):
    monkeypatch.setattr(ui, "_work_window", lambda: (7, "Bitwarden - Password Manager"))
    with pytest.raises(ToolError, match="private"):
        ui.look({"where": "screen"}, CTX)


def _images(messages):
    return [m for m in messages if isinstance(m.get("content"), list)
            and any(part.get("type") == "image_url" for part in m["content"])]


def test_the_engine_shows_the_model_only_the_newest_picture():
    shots = iter(["data:image/jpeg;base64,AAAA", "data:image/jpeg;base64,BBBB"])
    snap = Tool("look", "Look.", lambda a, c: {"ok": True, "view": "picture attached", "screenshot": next(shots)})
    engine, backend, _ = make_engine([call("look", where="screen"), call("look", where="screen"), say("done")],
                                     extra_tools=[snap])
    assert engine.reply("what is on my screen", source="text").text == "done"
    second, third = backend.calls[1]["messages"], backend.calls[2]["messages"]
    assert [m["content"][1]["image_url"]["url"][-4:] for m in _images(second)] == ["AAAA"]
    assert [m["content"][1]["image_url"]["url"][-4:] for m in _images(third)] == ["BBBB"]
    # The base64 never rides in a tool result, where it would be billed as text.
    assert not any("AAAA" in str(m.get("content")) for m in third if m.get("role") == "tool")
