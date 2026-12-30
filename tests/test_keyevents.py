from types import SimpleNamespace
from unittest import mock

import pytest
import wx

import tests.u as u
import trelby.config as config
import trelby.opts as opts
import trelby.translations as translations
import trelby.util as util
from trelby.trelbyctrl import MyCtrl

_ = translations.trelby_translations_load()

# tests how the editor widget handles keyboard events and mouse clicks


# editor widget without a window behind it
class Ctrl(MyCtrl):
    def __init__(self):
        self.sp = u.load()

        cfgGl = config.ConfigGlobal()
        cfgGl.addShiftKeys()

        kbdCommands = {key: cmd for cmd in cfgGl.commands for key in cmd.keys}
        self.gd = mock.Mock(
            cfgGl=cfgGl, mainFrame=mock.Mock(kbdCommands=kbdCommands)
        )
        self.gd.vm.pos2linecol.return_value = (2, 0)

        self.mouseSelectActive = False
        self.updateScreen = mock.Mock()
        self.makeLineVisible = mock.Mock()
        self.SetFocus = mock.Mock()

    def pos(self):
        return (self.sp.line, self.sp.column)

    # press a key and return the event sent for it
    def press(self, keyCode, unicodeKey=0, ctrl=False, alt=False, shift=False):
        ev = wx.KeyEvent(wx.wxEVT_CHAR)
        ev.SetKeyCode(keyCode)
        ev.SetUnicodeKey(unicodeKey)
        ev.SetControlDown(ctrl)
        ev.SetAltDown(alt)
        ev.SetShiftDown(shift)
        ev.Skip(False)
        self.OnKeyChar(ev)

        return ev


@pytest.fixture
def ctrl(monkeypatch):
    u.init()
    monkeypatch.setattr(opts, "isTest", False, raising=False)

    return Ctrl()


def click():
    return SimpleNamespace(
        GetPosition=lambda: wx.Point(0, 0), LeftIsDown=lambda: True
    )


def testArrowsMoveCursor(ctrl):
    ctrl.press(wx.WXK_DOWN)
    assert ctrl.pos() == (1, 0)
    ctrl.press(wx.WXK_RIGHT)
    assert ctrl.pos() == (1, 1)
    ctrl.press(wx.WXK_LEFT)
    assert ctrl.pos() == (1, 0)
    ctrl.press(wx.WXK_UP)
    assert ctrl.pos() == (0, 0)


def testShiftArrowSelects(ctrl):
    ctrl.press(wx.WXK_RIGHT, shift=True)
    assert ctrl.sp.mark


def testCtrlArrowMovesByWord(ctrl):
    ctrl.press(wx.WXK_RIGHT, ctrl=True)
    assert ctrl.pos()[1] > 1


def testDelete(ctrl):
    text = ctrl.sp.lines[0].text
    ctrl.press(wx.WXK_DELETE)
    assert ctrl.sp.lines[0].text == text[1:]


# wxGTK sends key code 0 for characters outside ASCII
@pytest.mark.parametrize("keyCode, char", [(ord("x"), "x"), (0, "\u00c4")])
def testTyping(ctrl, keyCode, char):
    ctrl.press(keyCode, ord(char))
    assert ctrl.sp.lines[0].text.startswith(char)


# U+013A has the same value as WXK_LEFT
def testUnsupportedCharacterIsNotACommand(ctrl):
    ctrl.press(wx.WXK_RIGHT)
    pos = ctrl.pos()
    ctrl.press(0, wx.WXK_LEFT)
    assert ctrl.pos() == pos


def testMenuCommand(ctrl):
    ctrl.press(wx.WXK_PAGEDOWN, ctrl=True)
    ctrl.gd.mainFrame.OnScriptNext.assert_called_once_with()


@pytest.mark.parametrize("ctrlDown", [False, True])
@pytest.mark.parametrize(
    "key", [wx.WXK_LEFT, wx.WXK_RIGHT, wx.WXK_UP, wx.WXK_DOWN, wx.WXK_TAB]
)
def testUnboundFocusKeyIsNotSkipped(ctrl, key, ctrlDown):
    ctrl.gd.mainFrame.kbdCommands = {}
    assert not ctrl.press(key, ctrl=ctrlDown).GetSkipped()


@pytest.mark.parametrize(
    "key, alt", [(wx.WXK_F10, False), (ord("f"), True), (wx.WXK_LEFT, True)]
)
def testOtherUnboundKeysAreSkipped(ctrl, key, alt):
    assert ctrl.press(key, alt=alt).GetSkipped()


def testClickTakesFocus(ctrl):
    ctrl.OnLeftDown(click())
    ctrl.SetFocus.assert_called_once_with()
    assert ctrl.pos() == (2, 0)


def testDragDoesNotTakeFocus(ctrl):
    ctrl.OnMotion(click())
    ctrl.SetFocus.assert_not_called()


def testMyKeyEvent(ctrl):
    ctrl.OnKeyChar(util.MyKeyEvent(ord("\u00c4")))
    assert ctrl.sp.lines[0].text.startswith("\u00c4")
    ctrl.OnKeyChar(util.MyKeyEvent(wx.WXK_BACK))
    assert not ctrl.sp.lines[0].text.startswith("\u00c4")


def testInsertNbsp(ctrl):
    ctrl.OnInsertNbsp()
    assert ctrl.sp.lines[0].text.startswith("\u00a0")
