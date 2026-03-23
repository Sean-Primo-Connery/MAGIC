import streamlit as st


def check_enabled(_check_key: str):
    _info_ket_map = {
        "filter_tech_field": "related_field_cpc_subclass",
        "analyze_tech_field_interaction": "selected_field_cpc_subclass",
        "filter_tech_field_interaction": "hot_tech_trend_cpc_subclass_pair",
        "discovery_tech_opportunity": "selected_tech_trend_cpc_subclass_pair",
        "filter_tech_opportunity": "tech_opportunity",
        "recommend_knowledge": "selected_tech_opportunity",
        "selected_recommend_cpc": "knowledge_recommendation_cpc",
        "selected_recommend_patent": "knowledge_recommendation_patent",
        "design_conceptual_solution": ("selected_recommend_cpc", "selected_recommend_patent")
    }

    if _check_key == "design_conceptual_solution":
        if st.session_state.solution_info.get(_info_ket_map[_check_key][0], False) and st.session_state.solution_info.get(_info_ket_map[_check_key][1], False):
            return True
        else:
            return False
    else:
        if st.session_state.solution_info.get(_info_ket_map[_check_key], False):
            return True
        else:
            return False
