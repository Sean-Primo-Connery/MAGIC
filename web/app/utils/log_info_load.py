from datetime import datetime
import streamlit as st
from streamlit_scroll_to_top import scroll_to_here


def render_tool_logs():
    _placeholder = st.session_state.get("tool_log_placeholder")
    with _placeholder.container(
            border=True,
            height=st.session_state.page_info["terminal_height"],
            gap=None,
    ):
        _all_msg_str = ""
        for _msg in st.session_state.log_info:
            _all_msg_str += _msg + "  \n"
        st.markdown(_all_msg_str)
        scroll_to_here(delay=0)


def add_log_info(_info: str | tuple[str, str]):
    """
    添加日志信息到session_state的log_info列表中
    :param _info: 日志信息字符串
    """
    _current_time = datetime.now().strftime("%H:%M:%S")
    if len(_info) == 2:
        _operator, _action = _info
        _msg = f"[{_current_time}] **{_operator}** is working on **{_action}**..."
    else:
        _msg = f"[{_current_time}] {_info}"

    st.session_state.log_info.append(_msg)
    render_tool_logs()
