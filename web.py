import streamlit as st
from web.app.pages.llm_chat import llm_chat_page
from web.app.pages.tool_display import tool_display_page
from web.app.utils.pre_main_page import pre_main_page
from web.app.utils.init_app import init_app


def web_page():
    init_app()

    _llm_chat_col, _tool_col = st.columns(2, gap="small")
    with _tool_col:
        tool_display_page()
    with _llm_chat_col:
        llm_chat_page()

    pre_main_page()


if __name__ == "__main__":
    web_page()
