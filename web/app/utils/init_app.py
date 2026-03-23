import streamlit as st
from streamlit_javascript import st_javascript
from ...config import config


def _set_page_info(_viewport_h):
    """
    设置页面信息到 session_state
    """
    st.session_state.page_info = {
        "viewport_height": _viewport_h,
        "terminal_height": config.TERMINAL_HEIGHT,
        "tool_height": int(_viewport_h - config.TERMINAL_HEIGHT - config.GAP_HEIGHT),
        "history_chat_height": int(_viewport_h - config.CHAT_INPUT_HEIGHT),
        "input_chat_height": int(config.CHAT_INPUT_HEIGHT)
    }


def _set_solution_info():
    """
    设置概念方案相关信息到 session_state
    """
    st.session_state.solution_info = {
        "requirement": "",  # 设计需求
        "related_field_cpc_subclass": {},  # 相关技术领域
        "selected_field_cpc_subclass": [],  # 选中的相关技术领域
        "hot_tech_trend_cpc_subclass_pair": {},  # 热门技术趋势
        "selected_tech_trend_cpc_subclass_pair": [],  # 选中的热门技术趋势
        "tech_opportunity": {},  # 技术机会
        "selected_tech_opportunity": "",  # 选中的技术机会
        "knowledge_recommendation_cpc": {},  # 知识推荐-cpc
        "knowledge_recommendation_patent": {},  # 知识推荐-专利
        "selected_recommend_cpc": [],  # 选中的推荐知识-cpc
        "selected_recommend_patent": [],  # 选中的推荐知识-专利
        "conceptual_design_proposal": {},  # 概念设计方案
        "adjusted_conceptual_design_proposal": {},  # 调整后的概念设计方案
        "adjusted_conceptual_design_proposal_cpc_info": {},  # 调整后的概念设计方案涉及的CPC信息
    }


def _set_history_chat():
    """
    设置历史聊天记录到 session_state
    """
    st.session_state.history = [
        ("bot", "Welcome to ***MAGIC***! Please tell me your design requirements. Based on your input, I will analyze the relevant **Technology Fields**, **Technology Trends**, and **Technology Opportunities**, and develop a **Conceptual Design Proposal** for you!")
    ]


def _set_log_info():
    """
    设置日志信息到 session_state
    """
    st.session_state.log_info = []


def _set_filter_info():
    """
    设置筛选数量信息到 session_state
    """
    st.session_state.filter_info = {
        "subclass_cpc_top_k": 30,
        "patent_top_k": 100,
        "subclass_cpc_pair_top_k": 20,
        "tech_opportunity_top_k": 20,
        "recommendation_cpc_top_k": 50,
        "recommendation_patent_top_k": 50,
        "filter_tech_comb_top_k": 30,
    }


def _set_best_designer_help_mark():
    """
    设置帮助标记到 session_state
    """
    st.session_state.best_designer_help_mark = {
        "filter_tech_field": False,
        "filter_tech_field_interaction": False,
        "filter_tech_opportunity": False,
        "filter_knowledge_recommendation_cpc": False,
        "filter_knowledge_recommendation_patent": False,
    }
    st.session_state.disable_best_designer_help = False


def _set_reset_mark():
    """
    设置重置标记到 session_state
    """
    st.session_state.reset_mark = {
        "tech_field": False,
        "tech_interaction": False,
        "tech_opportunity": False,
        "knowledge_recommendation_cpc": False,
        "knowledge_recommendation_patent": False,
        "show_conceptual_solution_adjustment_page": False,
        "init_function_module": True,
        "change_function_module": False,
        "init_solution_info": True,
        "change_solution_info": False,
    }


def init_app():
    # 初始化页面
    st.set_page_config(page_title="MAGIC", page_icon="✨", layout="wide")

    viewport_h = st_javascript(
        "(function () {return window.parent.innerHeight})()", key="vh_probe"
    )
    if int(viewport_h) < 20:
        st.stop()
    viewport_h = int(viewport_h) - 20

    _set_page_info(viewport_h)

    # if "init_complete" not in st.session_state or not st.session_state.init_complete:
    if not st.session_state.get("init_complete", False):
        _set_solution_info()
        _set_history_chat()
        _set_log_info()
        _set_filter_info()
        _set_best_designer_help_mark()
        _set_reset_mark()

    st.session_state.init_complete = True
