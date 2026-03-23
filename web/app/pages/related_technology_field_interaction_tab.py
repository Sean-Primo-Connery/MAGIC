import streamlit as st
from ..utils.reset_info import reset_from_tech_interaction


def _show_tech_field():
    st.subheader("Related Technology Field")
    for _tech_field in st.session_state.solution_info["selected_field_cpc_subclass"]:
        st.markdown(
            f"- **{_tech_field}**: {st.session_state.solution_info["related_field_cpc_subclass"][_tech_field]["cpc_definition"]}")


def _select_all_tech_field_interactions():
    st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"] = []
    for _tech_fields in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
        st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"].append(_tech_fields)
        st.session_state[f"checkbox_related_tech_field_interaction_{_tech_fields}"] = True
    reset_from_tech_interaction()
    st.rerun()


def _clean_all_tech_field_interactions():
    st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"] = []
    for _tech_fields in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
        st.session_state[f"checkbox_related_tech_field_interaction_{_tech_fields}"] = False
    reset_from_tech_interaction()
    st.rerun()


def _select_some_tech_field_interactions():
    st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"] = []
    for _tech_fields in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
        if st.session_state[f"checkbox_related_tech_field_interaction_{_tech_fields}"]:
            st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"].append(_tech_fields)
    reset_from_tech_interaction()
    st.rerun()


def _best_designer_help_select_tech_field_interactions():
    st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"] = []
    st.session_state.history.append(("user", "Help me filter relevant technology convergence trends"))
    st.session_state.disable_best_designer_help = True
    reset_from_tech_interaction()
    st.rerun()


def _re_init_tech_field_interaction_checkbox_states():
    _help_mark = st.session_state.best_designer_help_mark.get("filter_tech_field_interaction", False)
    if _help_mark:
        for _tech_field_interaction in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
            if _tech_field_interaction in st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]:
                st.session_state[f"checkbox_related_tech_field_interaction_{_tech_field_interaction}"] = True
            else:
                st.session_state[f"checkbox_related_tech_field_interaction_{_tech_field_interaction}"] = False
        st.session_state.best_designer_help_mark["filter_tech_field_interaction"] = False


def _reset_tech_field_interaction_checkbox_states():
    if st.session_state.reset_mark.get("tech_interaction", False):
        for _tech_field_interaction in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
            if f"checkbox_related_tech_field_interaction_{_tech_field_interaction}" in st.session_state:
                st.session_state[f"checkbox_related_tech_field_interaction_{_tech_field_interaction}"] = False
        st.session_state.reset_mark["tech_interaction"] = False


def _select_related_tech_field_interaction():
    _disabled_clean_all = not st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]
    _disabled_select_all = len(st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]) == len(st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"])

    _re_init_tech_field_interaction_checkbox_states()
    _reset_tech_field_interaction_checkbox_states()

    st.write("Please select related technology convergence trends:")

    _col1, _col2, _col3, _col4 = st.columns([2, 2, 2, 2])
    with _col1:
        if st.button("Select", width="stretch", key="select_some_tech_field_interactions"):
            _select_some_tech_field_interactions()
    with _col2:
        if st.button("Select All", width="stretch", key="select_all_tech_field_interactions"):
            _select_all_tech_field_interactions()
    with _col3:
        if st.button("Clear All", width="stretch", disabled=_disabled_clean_all, key="clear_all_tech_field_interactions"):
            _clean_all_tech_field_interactions()
    with _col4:
        if st.button("MAGIC Help", width="stretch", key="best_designer_help_select_tech_field_interactions", type="primary", disabled=st.session_state.disable_best_designer_help):
            _best_designer_help_select_tech_field_interactions()

    for _key, _data in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"].items():
        _label = f"**{_key}**: {_data['analysis']['Integration_Potential']}"
        st.checkbox(
            _label,
            key=f"checkbox_related_tech_field_interaction_{_key}",
        )


def related_technology_field_interaction_tab():
    if st.session_state.solution_info["related_field_cpc_subclass"] and not st.session_state.solution_info["selected_field_cpc_subclass"]:
        st.write("Please select your area of interest in the technology fields above to proceed with the design.")
    elif st.session_state.solution_info["selected_field_cpc_subclass"]:
        _show_tech_field()
        st.divider()
        if not st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
            st.write("If you wish to analyze the relevant technology convergence trends, please click the button below")
            if st.button("Analyze Technology Convergence Trends", type="primary", use_container_width=True, disabled=st.session_state.disable_best_designer_help):
                st.session_state.disable_best_designer_help = True
                st.session_state.history.append(("user", "Help me analyze technology convergence trends"))
                st.rerun()
        else:
            with st.expander("Select Related Technology Convergence Trends", expanded=False):
                _select_related_tech_field_interaction()
    else:
        pass
