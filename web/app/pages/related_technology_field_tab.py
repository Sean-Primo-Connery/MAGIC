import streamlit as st
from ..utils.reset_info import reset_from_tech_field


def _show_requirement():
    st.subheader("Design Requirement")
    st.markdown(f"> {st.session_state.solution_info['requirement']}")


def _select_all_tech_fields():
    st.session_state.solution_info["selected_field_cpc_subclass"] = []
    for _tech_fields in st.session_state.solution_info["related_field_cpc_subclass"]:
        st.session_state.solution_info["selected_field_cpc_subclass"].append(_tech_fields)
        st.session_state[f"checkbox_related_tech_field_{_tech_fields}"] = True
    reset_from_tech_field()
    st.rerun()


def _select_some_tech_fields():
    st.session_state.solution_info["selected_field_cpc_subclass"] = []
    for _tech_fields in st.session_state.solution_info["related_field_cpc_subclass"]:
        if st.session_state[f"checkbox_related_tech_field_{_tech_fields}"]:
            st.session_state.solution_info["selected_field_cpc_subclass"].append(_tech_fields)
    reset_from_tech_field()
    st.rerun()


def _clean_all_tech_fields():
    st.session_state.solution_info["selected_field_cpc_subclass"] = []
    for _tech_fields in st.session_state.solution_info["related_field_cpc_subclass"]:
        st.session_state[f"checkbox_related_tech_field_{_tech_fields}"] = False
    reset_from_tech_field()
    st.rerun()


def _best_designer_help_select_tech_fields():
    st.session_state.solution_info["selected_field_cpc_subclass"] = []
    st.session_state.history.append(("user", "Help me filter relevant technology fields"))
    reset_from_tech_field()
    st.session_state.disable_best_designer_help = True
    st.rerun()


def _re_init_tech_field_checkbox_states():
    _help_mark = st.session_state.best_designer_help_mark.get("filter_tech_field", False)
    if _help_mark:
        for _tech_field in st.session_state.solution_info["related_field_cpc_subclass"]:
            if _tech_field in st.session_state.solution_info["selected_field_cpc_subclass"]:
                st.session_state[f"checkbox_related_tech_field_{_tech_field}"] = True
            else:
                st.session_state[f"checkbox_related_tech_field_{_tech_field}"] = False
        st.session_state.best_designer_help_mark["filter_tech_field"] = False


def _reset_tech_field_checkbox_states():
    if st.session_state.reset_mark.get("tech_field", False):
        for _tech_field in st.session_state.solution_info["related_field_cpc_subclass"]:
            if f"checkbox_related_tech_field_{_tech_field}" in st.session_state:
                st.session_state[f"checkbox_related_tech_field_{_tech_field}"] = False
        st.session_state.reset_mark["tech_field"] = False


def _select_related_tech_fields():
    _disabled_clean_all = not st.session_state.solution_info["selected_field_cpc_subclass"]
    _disabled_select_all = len(st.session_state.solution_info["selected_field_cpc_subclass"]) == len(st.session_state.solution_info["related_field_cpc_subclass"])

    _re_init_tech_field_checkbox_states()
    _reset_tech_field_checkbox_states()

    st.write("Please select related technology fields:")

    _col1, _col2, _col3, _col4 = st.columns([2, 2, 2, 2])
    with _col1:
        if st.button("Select", width="stretch", key="select_some_tech_fields"):
            _select_some_tech_fields()
    with _col2:
        if st.button("Select All", width="stretch", key="select_all_tech_fields"):
            _select_all_tech_fields()
    with _col3:
        if st.button("Clear All", width="stretch", disabled=_disabled_clean_all, key="clear_all_tech_fields"):
            _clean_all_tech_fields()
    with _col4:
        if st.button("MAGIC Help", width="stretch", key="best_designer_help_select_tech_fields", type="primary", disabled=st.session_state.disable_best_designer_help):
            _best_designer_help_select_tech_fields()
    for _key, _data in st.session_state.solution_info["related_field_cpc_subclass"].items():
        _label = f"**{_key}**: {_data['cpc_definition']}"
        _help_text = f"**Technology Scope**: {_data['Technical_Scope']}\n\n"
        _help_text += f"**Children CPCs**:\n{_data['cpc_children']}"
        st.checkbox(
            _label,
            help=_help_text,
            key=f"checkbox_related_tech_field_{_key}"
        )


def related_technology_field_tab():
    if not st.session_state.solution_info["requirement"]:
        st.write("Please enter the design requirements in the left dialog bar first.")
    else:
        _show_requirement()
        st.divider()
        if not st.session_state.solution_info["related_field_cpc_subclass"]:
            st.write("If you want to screen relevant technology fields, please click the button below")
            if st.button("Filter Technology Fields", type="primary", use_container_width=True, disabled=st.session_state.disable_best_designer_help):
                st.session_state.history.append(
                    ("user", f"I want to develop an innovative invention about {st.session_state.solution_info['requirement']}."))
                st.session_state.disable_best_designer_help = True
                st.rerun()
        else:
            with st.expander("Select Related Technology Fields", expanded=False):
                _select_related_tech_fields()
