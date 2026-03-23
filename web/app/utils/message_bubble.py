import time
import base64
import pathlib
from typing import Iterable, Optional

import markdown as _md
import streamlit as st

# ╭───────────────────────────── 可调参数 │ Tunables ─────────────────────────────╮
# 气泡外观 ───────────────────────────────────────────────────────────────────────
_BUBBLE_BG = "#F3F4F6"  # 气泡背景色
_BUBBLE_FG = "#111827"  # 气泡文字颜色
_BUBBLE_RADIUS_PX = 8  # 圆角半径（px）
_BUBBLE_SHADOW = "0 2px 4px rgba(0,0,0,.25)"  # box-shadow
_BUBBLE_MAX_W_PCT = 80  # 气泡最大宽度（%）

# 行间距（每条消息之间的垂直间隔，避免重叠） ───────────────────────────────────────
_ROW_GAP_PX = 16

# 动画 / 打字 ────────────────────────────────────────────────────────────────────
_TYPING_SPEED_S = 0.005  # 打字速度（秒 / 字符）
_CURSOR_CHAR = "▍"  # 光标符号
_CURSOR_BLINK_S = 0.25  # 光标闪烁周期（秒）

# 头像 URL ──────────────────────────────────────────────────────────────────────
_BASE_DIR = pathlib.Path(__file__).resolve().parents[1] / "web_image"
_USER_PNG = _BASE_DIR / "icons8-human-100.png"  # 用户头像
_BOT_PNG = _BASE_DIR / "icons8-robot-100.png"  # 机器人头像


def _png2data_uri(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return "data:image/png;base64," + base64.b64encode(data).decode()


_USER_AVATAR = _png2data_uri(_USER_PNG)
_BOT_AVATAR = _png2data_uri(_BOT_PNG)

_AVATAR_RADIUS_PX = 2

# 页面底部留白 ───────────────────────────────────────────────────────────────────
_BOTTOM_PAD_PX = 32  # 页面底部留白（px），避免最后一条消息被遮挡
# ╰──────────────────────────────────────────────────────────────────────────────╯


# ────────────────────────────── 核心 CSS │ Base Style ───────────────────────────
_CSS = fr"""
<style>
/* —— 气泡 —— */
.chat-bubble{{
  background:{_BUBBLE_BG} !important;
  color:{_BUBBLE_FG} !important;
  border-radius:{_BUBBLE_RADIUS_PX}px;
  box-shadow:{_BUBBLE_SHADOW};
  padding:8px 12px;
  font-size:.85rem;
  line-height:1.4;
  text-align:left;
  max-width:{_BUBBLE_MAX_W_PCT}%;
  margin:4px 0px;
}}
.chat-bubble p{{margin:0}}
@keyframes blink{{50%{{opacity:0}}}}

/* —— 关键：给主体 block-container 加下内边距 —— */
.block-container {{
  padding-bottom:{_BOTTOM_PAD_PX}px !important;
}}
</style>
"""


def inject_css() -> None:
    """重复注入同一段 `<style>` 没副作用；最简可靠。"""
    st.markdown(_CSS, unsafe_allow_html=True)


# ─────────────────────────────── 工具函数 │ Helpers ──────────────────────────────
def _md2html(_md_text: str) -> str:
    """Markdown → HTML，保留单换行"""
    return _md.markdown(
        _md_text.rstrip(),
        extensions=["fenced_code", "tables", "nl2br"],
    ).strip()


def _append_cursor(_html: str) -> str:
    """在 HTML 末尾追加闪烁光标"""
    _span = (f"<span style='display:inline-block;width:1ch;"
             f"animation:blink {_CURSOR_BLINK_S}s steps(1) infinite'>{_CURSOR_CHAR}</span>")
    return _html[:-4] + _span + "</p>" if _html.endswith("</p>") else _html + _span


def _bubble_html(
        _role: str,
        _body_html: str,
        _avatar_url: str,
        *,
        _cursor: bool = False,
) -> str:
    """生成完整一条气泡的 HTML"""
    if _cursor:
        _body_html = _append_cursor(_body_html)

    _bubble = f"<div class='chat-bubble'>{_body_html}</div>"
    _avatar_tag = (f"<img src='{_avatar_url}' style='width:32px;height:32px;"
                   f"border-radius:{_AVATAR_RADIUS_PX}px;flex-shrink:0;'>")

    if _role == "user":  # 右侧
        _inner, _align = f"{_bubble}{_avatar_tag}", "flex-end"
    else:  # 左侧
        _inner, _align = f"{_avatar_tag}{_bubble}", "flex-start"

    # 关键改动：
    #   • align-items:flex-start  →  头像与气泡“顶”对齐
    #   • margin-top:_ROW_GAP_PX  →  行间加垂直间隔，彻底杜绝重叠
    return (f"<div style='display:flex;align-items:flex-start;gap:6px;"
            f"margin-top:{_ROW_GAP_PX}px;"
            f"width:100%;justify-content:{_align};'>{_inner}</div>")


def _type_iter(_text: str) -> Iterable[str]:
    """逐字符迭代，用于打字流效果"""
    for _ch in _text:
        yield _ch
        time.sleep(_TYPING_SPEED_S)


# ─────────────────────────────── Public API ─────────────────────────────────────
def message(
        _role: str,
        _content: str,
        *,
        _key: Optional[str] = None,
        _stream: bool = False,
        _allow_html: bool = False,
) -> None:
    """
    渲染一条聊天气泡。

    Parameters
    ----------
    _role : {'user', 'bot'}
        'user' → 右对齐；'bot' → 左对齐
    _content : str
        文本（Markdown 可用）。若 `_allow_html=True` 则直接按 HTML 渲染
    _key : str | None
        Streamlit widget key
    _stream : bool
        是否启用逐字符打字效果
    _allow_html : bool
        True ➜ `_content` 已是 HTML
    """
    if _role not in {"user", "bot"}:
        raise ValueError("_role must be 'user' or 'bot'")

    _avatar = _USER_AVATAR if _role == "user" else _BOT_AVATAR
    _container = st.container() if _key is None else st.container(key=_key)

    # —— 即时渲染 —— #
    if not _stream:
        _html = _content if _allow_html else _md2html(_content)
        _container.markdown(
            _bubble_html(_role, _html, _avatar),
            unsafe_allow_html=True,
        )
        return

    # —— 流式渲染 —— #
    _placeholder, _buf = _container.empty(), ""
    for _ch in _type_iter(_content):
        _buf += _ch
        _html = _buf if _allow_html else _md2html(_buf)
        _placeholder.markdown(
            _bubble_html(_role, _html, _avatar, _cursor=True),
            unsafe_allow_html=True,
        )

    _final_html = _buf if _allow_html else _md2html(_buf)
    _placeholder.markdown(
        _bubble_html(_role, _final_html, _avatar),
        unsafe_allow_html=True,
    )
