import streamlit as st
from ..utils.reset_info import reset_from_tech_opportunity


def _show_tech_trend():
    st.subheader("Related Technology Convergence Trends")
    for _tech_trend in st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]:
        _data = st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"][_tech_trend]
        st.markdown(f"- **{_tech_trend}**: {_data['analysis']['Integration_Potential']}")


def _select_tech_opportunity():
    if st.session_state["tech_opportunity_radio"]:
        st.session_state.solution_info["selected_tech_opportunity"] = st.session_state["tech_opportunity_radio"]
    reset_from_tech_opportunity()
    st.rerun()


def _best_designer_help_select_tech_opportunity():
    st.session_state.solution_info["selected_tech_opportunity"] = ""
    st.session_state.history.append(("user", "Help me filter relevant technology opportunities"))
    reset_from_tech_opportunity()
    st.session_state.disable_best_designer_help = True
    st.rerun()


def _re_init_tech_opportunity_checkbox_states():
    _help_mark = st.session_state.best_designer_help_mark.get("filter_tech_opportunity", False)
    _tech_opportunity = st.session_state.solution_info["selected_tech_opportunity"]
    if _help_mark:
        if "tech_opportunity_radio" in st.session_state:
            st.session_state["tech_opportunity_radio"] = _tech_opportunity
            st.session_state.best_designer_help_mark["filter_tech_opportunity"] = False


def _reset_tech_opportunity_checkbox_states():
    if st.session_state.reset_mark.get("tech_opportunity", False) and "tech_opportunity_radio" not in st.session_state:
        st.session_state.reset_mark["tech_opportunity"] = False
    if st.session_state.reset_mark.get("tech_opportunity", False):
        if "tech_opportunity_radio" in st.session_state:
            st.session_state["tech_opportunity_radio"] = None
            st.session_state.reset_mark["tech_opportunity"] = False


def _select_related_tech_opportunity():
    _disabled_clean_all = not st.session_state.solution_info["selected_tech_opportunity"]
    _disabled_select_all = len(st.session_state.solution_info["selected_tech_opportunity"]) == len(st.session_state.solution_info["tech_opportunity"])

    _re_init_tech_opportunity_checkbox_states()
    _reset_tech_opportunity_checkbox_states()

    st.subheader("Please select related technology opportunities:")

    _col1, _col2, _ = st.columns([2, 2, 4])
    with _col1:
        if st.button("Select", disabled=_disabled_select_all, width="stretch", key="select_tech_opportunity"):
            _select_tech_opportunity()
    with _col2:
        if st.button("MAGIC Help", type="primary", key="best_designer_help_select_tech_opportunity", width="stretch", disabled=st.session_state.disable_best_designer_help):
            _best_designer_help_select_tech_opportunity()

    _options = []
    _captions = []
    for _tech_opportunity in st.session_state.solution_info["tech_opportunity"]:
        _options.append(_tech_opportunity)
        _cap_str = f"**Interaction Benefits**: {st.session_state.solution_info['tech_opportunity'][_tech_opportunity]['discovery']['Interaction_Benefits']}\n\n"
        _cap_str += f"**Interaction Opportunities**: \n\n"
        for _io in st.session_state.solution_info['tech_opportunity'][_tech_opportunity]['discovery']['Interaction_Opportunities']:
            _cap_str += f"--> {_io}\n\n"
        _captions.append(_cap_str)
    st.radio(
        label="Technology Opportunities",
        index=None,
        options=_options,
        captions=_captions,
        key="tech_opportunity_radio",
        help="Please select the technology opportunities that are relevant to your design requirements. You can view the details of each technology opportunity in the caption below.",
    )


def related_technology_opportunity_tab():
    if st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"] and not st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]:
        st.write("Please select your area of interest in the technology convergence trends above to proceed with the design.")
    elif st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]:
        _show_tech_trend()
        st.divider()
        if not st.session_state.solution_info["tech_opportunity"]:
            st.write("If you want to explore potential technology opportunities, please click the button below:")
            if st.button("Explore Technology Opportunities", type="primary", use_container_width=True, disabled=st.session_state.disable_best_designer_help):
                st.session_state.disable_best_designer_help = True
                st.session_state.history.append(("user", "Help me identify technology opportunities"))
                st.rerun()
        else:
            with st.expander("Select a Technology Opportunity", expanded=False):
                _select_related_tech_opportunity()
    else:
        pass

