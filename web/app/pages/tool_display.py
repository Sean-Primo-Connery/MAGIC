import streamlit as st
from ..utils.log_info_load import render_tool_logs
from .related_technology_field_tab import related_technology_field_tab
from .related_technology_field_interaction_tab import related_technology_field_interaction_tab
from .related_technology_opportunity_tab import related_technology_opportunity_tab
from .related_knowledge_recommendation_tab import related_knowledge_recommendation_tab
from .related_concept_solution_tab import conceptual_solution_design_tab


def tool_display_page():
    with st.container(border=True, height=st.session_state.page_info["tool_height"], key="tool_display_container",
                      gap=None):
        related_technology_field_tab()
        related_technology_field_interaction_tab()
        related_technology_opportunity_tab()
        related_knowledge_recommendation_tab()
        conceptual_solution_design_tab()

    if "tool_log_placeholder" not in st.session_state:
        st.session_state.tool_log_placeholder = st.empty()
    render_tool_logs()
