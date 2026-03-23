import streamlit as st


def _reset_adjusted_conceptual_design_proposal():
    st.session_state.reset_mark["init_function_module"] = True
    st.session_state.reset_mark["init_solution_info"] = True
    st.session_state.solution_info["adjusted_conceptual_design_proposal"] = {}
    st.session_state.solution_info["adjusted_conceptual_design_proposal_cpc_info"] = {}


def _reset_conceptual_design_proposal():
    st.session_state.reset_mark["show_conceptual_solution_adjustment_page"] = False
    st.session_state.solution_info["conceptual_design_proposal"] = {}


def _reset_knowledge_recommendation_cpc():
    st.session_state.reset_mark["knowledge_recommendation_cpc"] = True
    st.session_state.solution_info["knowledge_recommendation_cpc"] = {}
    st.session_state.solution_info["selected_recommend_cpc"] = []


def _reset_knowledge_recommendation_patent():
    st.session_state.reset_mark["knowledge_recommendation_patent"] = True
    st.session_state.solution_info["knowledge_recommendation_patent"] = {}
    st.session_state.solution_info["selected_recommend_patent"] = []


def _reset_knowledge_recommendation():
    _reset_knowledge_recommendation_cpc()
    _reset_knowledge_recommendation_patent()


def _reset_tech_opportunity():
    st.session_state.reset_mark["tech_opportunity"] = True
    st.session_state.solution_info["tech_opportunity"] = {}
    st.session_state.solution_info["selected_tech_opportunity"] = ""


def _reset_tech_interaction():
    st.session_state.reset_mark["tech_interaction"] = True
    st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"] = {}
    st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"] = []


def _reset_tech_field():
    st.session_state.reset_mark["tech_field"] = True
    st.session_state.solution_info["related_field_cpc_subclass"] = {}
    st.session_state.solution_info["selected_field_cpc_subclass"] = []


def reset_from_conceptual_design_proposal():
    _reset_adjusted_conceptual_design_proposal()


def reset_from_knowledge_recommendation():
    _reset_conceptual_design_proposal()
    reset_from_conceptual_design_proposal()


def reset_from_tech_opportunity():
    _reset_knowledge_recommendation()
    reset_from_knowledge_recommendation()


def reset_from_tech_interaction():
    _reset_tech_opportunity()
    reset_from_tech_opportunity()


def reset_from_tech_field():
    _reset_tech_interaction()
    reset_from_tech_interaction()


def reset_from_requirement():
    _reset_tech_field()
    reset_from_tech_field()
