import streamlit as st
from ..utils.reset_info import reset_from_knowledge_recommendation


def _show_tech_opportunity():
    st.subheader("Related Technology Opportunity")
    _tech_opportunity = st.session_state.solution_info["selected_tech_opportunity"]
    _data = st.session_state.solution_info["tech_opportunity"][_tech_opportunity]
    _tech_opportunity_str = f"**Technology Opportunity**: {_tech_opportunity}\n\n"
    _tech_opportunity_str += f"**Benefits**: {_data['discovery']['Interaction_Benefits']}\n\n"
    _tech_opportunity_str += f"**Interaction Opportunities**:\n\n"
    for _io in _data['discovery']['Interaction_Opportunities']:
        _tech_opportunity_str += f"- {_io}\n"
    st.markdown(_tech_opportunity_str)


def _select_all_recommend_cpc():
    st.session_state.solution_info["selected_recommend_cpc"] = []
    for _cpc in st.session_state.solution_info["knowledge_recommendation_cpc"]:
        st.session_state.solution_info["selected_recommend_cpc"].append(_cpc)
        st.session_state[f"checkbox_recommend_cpc_{_cpc}"] = True
    reset_from_knowledge_recommendation()
    st.rerun()


def _select_some_recommend_cpc():
    st.session_state.solution_info["selected_recommend_cpc"] = []
    for _cpc in st.session_state.solution_info["knowledge_recommendation_cpc"]:
        if st.session_state[f"checkbox_recommend_cpc_{_cpc}"]:
            st.session_state.solution_info["selected_recommend_cpc"].append(_cpc)
    reset_from_knowledge_recommendation()
    st.rerun()


def _clean_all_recommend_cpc():
    st.session_state.solution_info["selected_recommend_cpc"] = []
    for _cpc in st.session_state.solution_info["knowledge_recommendation_cpc"]:
        st.session_state[f"checkbox_recommend_cpc_{_cpc}"] = False
    reset_from_knowledge_recommendation()
    st.rerun()


def _best_designer_help_select_recommend_cpc():
    st.session_state.solution_info["selected_recommend_cpc"] = []
    st.session_state.history.append(("user", "Help me filter relevant CPC"))
    reset_from_knowledge_recommendation()
    st.session_state.disable_best_designer_help = True
    st.rerun()


def _re_init_recommend_cpc_checkbox_states():
    _help_mark = st.session_state.best_designer_help_mark.get("filter_knowledge_recommendation_cpc", False)
    if _help_mark:
        for _cpc in st.session_state.solution_info["knowledge_recommendation_cpc"]:
            if _cpc in st.session_state.solution_info["selected_recommend_cpc"]:
                st.session_state[f"checkbox_recommend_cpc_{_cpc}"] = True
            else:
                st.session_state[f"checkbox_recommend_cpc_{_cpc}"] = False
        st.session_state.best_designer_help_mark["filter_knowledge_recommendation_cpc"] = False


def _reset_recommend_cpc_checkbox_states():
    if st.session_state.reset_mark.get("knowledge_recommendation_cpc", False):
        for _cpc in st.session_state.solution_info["knowledge_recommendation_cpc"]:
            if f"checkbox_recommend_cpc_{_cpc}" in st.session_state:
                st.session_state[f"checkbox_recommend_cpc_{_cpc}"] = False
        st.session_state.reset_mark["knowledge_recommendation_cpc"] = False


def _select_related_cpc():
    _disabled_clean_all = not st.session_state.solution_info["selected_recommend_cpc"]
    _disabled_select_all = len(st.session_state.solution_info["selected_recommend_cpc"]) == len(st.session_state.solution_info["knowledge_recommendation_cpc"])

    _re_init_recommend_cpc_checkbox_states()
    _reset_recommend_cpc_checkbox_states()

    st.write("Please select related CPCs:")

    _col1, _col2, _col3, _col4 = st.columns([2, 2, 2, 2])
    with _col1:
        if st.button("Select", width="stretch", key="select_some_recommend_cpc"):
            _select_some_recommend_cpc()
    with _col2:
        if st.button("Select All", disabled=_disabled_select_all, width="stretch", key="select_all_recommend_cpc"):
            _select_all_recommend_cpc()
    with _col3:
        if st.button("Clean All", disabled=_disabled_clean_all, width="stretch", key="clean_all_recommend_cpc"):
            _clean_all_recommend_cpc()
    with _col4:
        if st.button("MAGIC Help", type="primary", key="best_designer_help_select_recommend_cpc", width="stretch", disabled=st.session_state.disable_best_designer_help):
            _best_designer_help_select_recommend_cpc()
    for _key, _data in st.session_state.solution_info["knowledge_recommendation_cpc"].items():
        _label = f"**{_key}**: {_data['cpc_definition']}"
        _help_text = f"**Technology Scope**: {_data['Technical_Scope']}\n\n"
        _help_text += f"**Children CPCs**:\n{_data['cpc_children']}"
        st.checkbox(
            label=_label,
            help=_help_text,
            key=f"checkbox_recommend_cpc_{_key}"
        )


def _select_all_recommend_patent():
    st.session_state.solution_info["selected_recommend_patent"] = []
    for _patent in st.session_state.solution_info["knowledge_recommendation_patent"]:
        st.session_state.solution_info["selected_recommend_patent"].append(_patent)
        st.session_state[f"checkbox_recommend_patent_{_patent}"] = True
    reset_from_knowledge_recommendation()
    st.rerun()


def _select_some_recommend_patent():
    st.session_state.solution_info["selected_recommend_patent"] = []
    for _patent in st.session_state.solution_info["knowledge_recommendation_patent"]:
        if st.session_state[f"checkbox_recommend_patent_{_patent}"]:
            st.session_state.solution_info["selected_recommend_patent"].append(_patent)
    reset_from_knowledge_recommendation()
    st.rerun()


def _clean_all_recommend_patent():
    st.session_state.solution_info["selected_recommend_patent"] = []
    for _patent in st.session_state.solution_info["knowledge_recommendation_patent"]:
        st.session_state[f"checkbox_recommend_patent_{_patent}"] = False
    reset_from_knowledge_recommendation()
    st.rerun()


def _best_designer_help_select_recommend_patent():
    st.session_state.solution_info["selected_recommend_patent"] = []
    st.session_state.history.append(("user", "Help me filter relevant patents"))
    reset_from_knowledge_recommendation()
    st.session_state.disable_best_designer_help = True
    st.rerun()


def _re_init_recommend_patent_checkbox_states():
    _help_mark = st.session_state.best_designer_help_mark.get("filter_knowledge_recommendation_patent", False)
    if _help_mark:
        for _patent in st.session_state.solution_info["knowledge_recommendation_patent"]:
            if _patent in st.session_state.solution_info["selected_recommend_patent"]:
                st.session_state[f"checkbox_recommend_patent_{_patent}"] = True
            else:
                st.session_state[f"checkbox_recommend_patent_{_patent}"] = False
        st.session_state.best_designer_help_mark["filter_knowledge_recommendation_patent"] = False


def _reset_recommend_patent_checkbox_states():
    if st.session_state.reset_mark.get("knowledge_recommendation_patent", False):
        for _patent in st.session_state.solution_info["knowledge_recommendation_patent"]:
            if f"checkbox_recommend_patent_{_patent}" in st.session_state:
                st.session_state[f"checkbox_recommend_patent_{_patent}"] = False
        st.session_state.reset_mark["knowledge_recommendation_patent"] = False


def _select_related_patent():
    _disabled_clean_all = not st.session_state.solution_info["selected_recommend_patent"]
    _disabled_select_all = len(st.session_state.solution_info["selected_recommend_patent"]) == len(st.session_state.solution_info["knowledge_recommendation_patent"])

    _re_init_recommend_patent_checkbox_states()
    _reset_recommend_patent_checkbox_states()

    st.write("Please select related Patents:")

    _col1, _col2, _col3, _col4 = st.columns([2, 2, 2, 2])
    with _col1:
        if st.button("Select", width="stretch", key="select_some_recommend_patent"):
            _select_some_recommend_patent()
    with _col2:
        if st.button("Select All", disabled=_disabled_select_all, width="stretch", key="select_all_recommend_patent"):
            _select_all_recommend_patent()
    with _col3:
        if st.button("Clean All", disabled=_disabled_clean_all, width="stretch", key="clean_all_recommend_patent"):
            _clean_all_recommend_patent()
    with _col4:
        if st.button("MAGIC Help", type="primary", key="best_designer_help_select_recommend_patent", width="stretch", disabled=st.session_state.disable_best_designer_help):
            _best_designer_help_select_recommend_patent()
    for _key, _data in st.session_state.solution_info["knowledge_recommendation_patent"].items():
        _label = f"**{_key}**: {_data['title']}"
        _help_text = f"**Abstract**: {_data['abstract']}\n\n"
        _help_text += f"**CPC**: {', '.join(_data['cpc'])}\n\n"
        st.checkbox(
            label=_label,
            help=_help_text,
            key=f"checkbox_recommend_patent_{_key}"
        )


def related_knowledge_recommendation_tab():
    if st.session_state.solution_info["tech_opportunity"] and not st.session_state.solution_info["selected_tech_opportunity"]:
        st.write("Please select your area of interest in the technology opportunity above to proceed with the design.")
    elif st.session_state.solution_info["selected_tech_opportunity"]:
        _show_tech_opportunity()
        st.divider()
        if not st.session_state.solution_info["knowledge_recommendation_cpc"] or not st.session_state.solution_info["knowledge_recommendation_patent"]:
            st.write("If you want to receive relevant design knowledge recommendations, please click the button below:")
            if st.button("Recommend Related Design Knowledge", type="primary", key="generate_related_knowledge_recommendations", width="stretch", disabled=st.session_state.disable_best_designer_help):
                st.session_state.disable_best_designer_help = True
                st.session_state.history.append(("user", "Recommend some relevant knowledge to me"))
                st.rerun()
        else:
            with st.expander("Select Related CPCs", expanded=False):
                _select_related_cpc()
            with st.expander("Select Related Patents", expanded=False):
                _select_related_patent()
    else:
        pass
