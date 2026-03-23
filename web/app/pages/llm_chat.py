import streamlit as st
from ..utils.message_bubble import message, inject_css
from streamlit_scroll_to_top import scroll_to_here
from ..utils.pre_agent import BestDesignerPlaner
from ..utils.log_info_load import add_log_info


def llm_chat_page():
    inject_css()

    # 存历史
    if "history" not in st.session_state:
        st.session_state.history = [
            ("user", "你好，世界！"),
            ("bot",  "Hello, world!"),
        ]

    # 渲染历史
    with st.container(border=False, height=st.session_state.page_info["history_chat_height"], key="llm_chat_history_container", gap=None):
        for _ind, (_role, _text) in enumerate(st.session_state.history):
            message(_role, _text, _key=f"hist_{_ind}")
        _final_rel, _final_text = st.session_state.history[-1]

        scroll_to_here(delay=0)

        if _final_rel == "user":
            add_log_info("***MAGIC is Thinking...***")
            # 最后一个是用户消息，补一个机器人空消息占位
            _best_designer_planer = BestDesignerPlaner()
            _bot_response = _best_designer_planer.design(_final_text)
            for _resp in _bot_response:
                st.session_state.history.append(("bot", _resp))
                message("bot", _resp, _key=f"hist_{len(st.session_state.history)-1}")
            st.session_state.disable_best_designer_help = False
            st.rerun()

    # 输入框
    _user_input = st.chat_input("Please enter your needs")

    if _user_input:
        # 用户消息
        st.session_state.history.append(("user", _user_input))
        st.rerun()


if __name__ == "__main__":
    llm_chat_page()
