import streamlit as st
from ..utils.reset_info import reset_from_conceptual_design_proposal
from datetime import datetime
from ...agent.cpc_interpreter import cpc_batch_interp
from ...agent.re_generate_concept_solution_overview import concept_solution_overview_generator, concept_solution_overview_format_instructions
from ...agent.re_generate_function_desc import function_desc_generator, function_desc_format_instructions
from ..utils.log_info_load import add_log_info
from copy import deepcopy
import time


def _show_recommend_knowledge():
    st.subheader("Related Recommended Knowledge")
    with st.expander("Related Recommended CPCs:", expanded=False):
        _cpc_str = ""
        for _select_cpc in st.session_state.solution_info["selected_recommend_cpc"]:
            _data = st.session_state.solution_info["knowledge_recommendation_cpc"][_select_cpc]
            _cpc_str += f"**{_select_cpc}**: {_data['cpc_definition']}\n\n"
            _cpc_str += f"**Technology Scope**: {_data['Technical_Scope']}\n\n"
            _cpc_str += f"\n\n"
        st.markdown(_cpc_str)
    with st.expander("Related Recommended Patents:", expanded=False):
        _patent_str = ""
        for _select_patent in st.session_state.solution_info["selected_recommend_patent"]:
            _data = st.session_state.solution_info["knowledge_recommendation_patent"][_select_patent]
            _patent_str += f"**{_select_patent}**: {_data['title']}\n\n"
            _patent_str += f"**Abstract**: {_data['abstract']}\n\n"
            _patent_str += f"**CPC**: {', '.join(_data['cpc'])}\n\n"
            _patent_str += f"\n\n"
        st.markdown(_patent_str)


def _show_conceptual_design_proposal():
    _concept_solutions = st.session_state.solution_info["conceptual_design_proposal"]
    st.markdown(f"##### {_concept_solutions['Title']}")
    st.markdown(f"**Overview**: {_concept_solutions['Overview']}")
    for _module in _concept_solutions['Function_Modules']:
        st.markdown("\n\n")
        st.markdown(f"##### {_module['Module_Name']}")
        st.markdown(f"**Function**: {_module['Function']}")
        st.markdown(f"**Working Principle**: {_module['Working_Principle']}")
        st.markdown(f"**Technology Role**:")
        _modul_str = ""
        for _role in _module['Technology_Role']:
            _modul_str += f"- {_role}: {_module['Technology_Role'][_role]}\n"
        st.markdown(_modul_str)


def _download_conceptual_design_proposal():
    _concept_solutions = st.session_state.solution_info["conceptual_design_proposal"]
    _cs_title = _concept_solutions["Title"]
    _cs_overview = _concept_solutions["Overview"]
    _cs_modules = _concept_solutions["Function_Modules"]

    _download_str = f"# {_cs_title}\n\n"
    _download_str += f"## Overview\n\n{_cs_overview}\n\n"
    _download_str += "## Function Modules\n\n"
    for _modul in _cs_modules:
        _download_str += f"### {_modul['Module_Name']}\n\n"
        _download_str += f"**Function**: {_modul['Function']}\n\n"
        _download_str += f"**Working Principle**: {_modul['Working_Principle']}\n\n"
        _download_str += f"**Technology Role**:\n\n"
        for _role in _modul['Technology_Role']:
            _download_str += f"- {_role}: {_modul['Technology_Role'][_role]}\n\n"

    return _download_str


def _process_adjustment_info():
    add_log_info("Processing adjustment information for the conceptual design proposal.")
    # Step 1: 获得概念方案中的全部CPC代码
    _concept_solutions = st.session_state.solution_info["conceptual_design_proposal"]
    _all_cpc_set = set()
    for _modul in _concept_solutions['Function_Modules']:
        for _cpc in _modul['Related_CPCs']:
            _all_cpc_set.add(_cpc)

    # Step 2: 解释概念方案中的CPC代码
    _all_cpc_list = list(_all_cpc_set)
    _cpc_interpretations, _cpc_interp_data = cpc_batch_interp(
        _all_cpc_list,
        _requirement=st.session_state.solution_info["requirement"],
        _cpc_type="cpc_group"
    )
    _cpc_interp_dict = {}
    for _interp, _data in zip(_cpc_interpretations, _cpc_interp_data):
        _cpc = _data['cpc']
        _fused_data = {**_interp, **_data}
        _cpc_interp_dict[_cpc] = _fused_data
    st.session_state.solution_info["adjusted_conceptual_design_proposal_cpc_info"] = _cpc_interp_dict

    # Step 3: 拷贝概念方案信息
    st.session_state.solution_info["adjusted_conceptual_design_proposal"] = deepcopy(_concept_solutions)


def _show_cpc_info():
    with st.expander("Related CPC Information", expanded=False):
        for _cpc, _data in st.session_state.solution_info["adjusted_conceptual_design_proposal_cpc_info"].items():
            _markdown_str = f"**{_cpc}**: {_data['cpc_definition']}\n\n"
            _help_text = f"**Technology Scope**: {_data['Technical_Scope']}\n\n"
            _help_text += f"**Child CPCs**:\n\n"
            _help_text += f"{_data['cpc_children']}\n\n"
            st.markdown(_markdown_str, help=_help_text)


def _change_concept_solution_overview():
    st.session_state["adjusted_conceptual_design_proposal_title"] = st.session_state.solution_info["adjusted_conceptual_design_proposal"]["Title"]
    st.session_state["adjusted_conceptual_design_proposal_overview"] = st.session_state.solution_info["adjusted_conceptual_design_proposal"]["Overview"]


def _regenerate_concept_solution_overview():
    _cs_functions = st.session_state.solution_info["adjusted_conceptual_design_proposal"]["Function_Modules"]

    _functions_str = ""
    for _module in _cs_functions:
        _functions_str += f"- Module Name: {_module['Module_Name']}\n"
        _functions_str += f"  Function: {_module['Function']}\n"
        _functions_str += f"  Working Principle: {_module['Working_Principle']}\n"
        _functions_str += f"  Related CPCs: "
        for _cpc in _module['Technology_Role']:
            _functions_str += f"  {_cpc}, {_module['Technology_Role'][_cpc]}\n"
        _functions_str += "\n"

    _input_data = {
        "objective": st.session_state.solution_info["requirement"],
        "function_modules": _functions_str,
        "concept_solution_overview_format_instructions": concept_solution_overview_format_instructions
    }

    return concept_solution_overview_generator.invoke(_input_data)


def _concept_solution_overview_module():
    _concept_solutions = st.session_state.solution_info["adjusted_conceptual_design_proposal"]

    if st.session_state.reset_mark["init_solution_info"]:
        _change_concept_solution_overview()
        st.session_state.reset_mark["init_solution_info"] = False

    if st.session_state.reset_mark["change_solution_info"]:
        _change_concept_solution_overview()
        st.session_state.reset_mark["change_solution_info"] = False

    with st.expander("Concept Solution Overview", expanded=True):
        _col_info, _col_button = st.columns([4, 1])
        with _col_info:
            _cs_title = st.text_input(
                label="Concept Solution Title",
                key="adjusted_conceptual_design_proposal_title",
                help="You can adjust the title of the conceptual solution here.",
            )
            _cs_overview = st.text_area(
                label="Concept Solution Overview",
                key="adjusted_conceptual_design_proposal_overview",
                help="You can adjust the overview of the conceptual solution here.",
            )
        with _col_button:
            if st.button("Save", key="title_overview_save_button", width="stretch", disabled=(not _cs_title) or (not _cs_title)):
                st.session_state.reset_mark["change_solution_info"] = True
                _concept_solutions["Title"] = _cs_title
                _concept_solutions["Overview"] = _cs_overview
                st.session_state.reset_mark["init_function_module"] = True
                st.toast("Save complete!", icon='🎉')
                time.sleep(0.3)
                st.rerun()
            if st.button("Re-Generate", key="title_overview_re_generate_button", width="stretch", disabled=not _concept_solutions["Function_Modules"]):
                st.session_state.reset_mark["change_solution_info"] = True
                st.toast("Re-Generate the Concept Solution Overview...", icon='🔄')
                _regenerated_overview = _regenerate_concept_solution_overview()
                _concept_solutions["Title"] = _regenerated_overview["Title"]
                _concept_solutions["Overview"] = _regenerated_overview["Overview"]
                st.session_state.reset_mark["init_function_module"] = True
                st.toast("Re-Generate complete!", icon='🎉')
                time.sleep(0.3)
                st.rerun()
            with st.container():
                _raw_overview = {
                    "Title": _concept_solutions["Title"],
                    "Overview": _concept_solutions["Overview"]
                }
                _current_overview = {
                    "Title": _cs_title,
                    "Overview": _cs_overview
                }
                if _current_overview == _raw_overview:
                    st.success("Saved!")
                else:
                    st.warning("Not Saved!")


def _re_init_when_remove_function_module():
    _cs_functions = st.session_state.solution_info["adjusted_conceptual_design_proposal"]["Function_Modules"]
    for _module_index in range(len(_cs_functions)):
        _module = _cs_functions[_module_index]
        st.session_state[f"module_{_module_index}_name"] = _module["Module_Name"]
        st.session_state[f"module_{_module_index}_function"] = _module["Function"]
        st.session_state[f"module_{_module_index}_working_principle"] = _module["Working_Principle"]
        st.session_state[f"module_{_module_index}_cpc"] = _module["Related_CPCs"]


def _regenerate_function_description(_module_index):
    _function_module = st.session_state.solution_info["adjusted_conceptual_design_proposal"]["Function_Modules"][_module_index]
    _all_function_cpcs = st.session_state.solution_info["adjusted_conceptual_design_proposal_cpc_info"]

    _related_cpcs_str = ""
    for _cpc in _function_module["Related_CPCs"]:
        _cpc_data = _all_function_cpcs[_cpc]
        _related_cpcs_str += f"- {_cpc}: {_cpc_data['Technical_Scope']}\n"

    _input_data = {
        "objective": st.session_state.solution_info["requirement"],
        "related_cpcs": _related_cpcs_str,
        "function_desc_format_instructions": function_desc_format_instructions
    }

    return function_desc_generator.invoke(_input_data)


def _functions_edit_module():
    _cs_functions = st.session_state.solution_info["adjusted_conceptual_design_proposal"]["Function_Modules"]
    _all_function_cpcs = list(st.session_state.solution_info["adjusted_conceptual_design_proposal_cpc_info"].keys())

    # 初始化function_info
    if st.session_state.reset_mark["init_function_module"]:
        _re_init_when_remove_function_module()
        st.session_state.reset_mark["init_function_module"] = False

    # 一旦有按钮点击，强制对齐session_state信息
    if st.session_state.reset_mark["change_function_module"]:
        _re_init_when_remove_function_module()
        st.session_state.reset_mark["change_function_module"] = False

    # 渲染各功能模块的编辑界面
    for _module_index in range(len(_cs_functions)):
        _module = _cs_functions[_module_index]
        with st.expander(f"Function Module {_module_index+1}", expanded=True):
            _module_col1, _module_col2 = st.columns([4, 1])
            with _module_col1:
                _module_name = st.text_input("Module Name", key=f"module_{_module_index}_name")
                _module_function = st.text_area("Function", key=f"module_{_module_index}_function")
                _module_working_principle = st.text_area("Working Principle", key=f"module_{_module_index}_working_principle")

            _module_cpc = st.segmented_control("Applied Technologies", options=_all_function_cpcs, key=f"module_{_module_index}_cpc", selection_mode="multi")

            with _module_col2:
                _raw_module = {
                    "Module_Name": _module["Module_Name"],
                    "Function": _module["Function"],
                    "Working_Principle": _module["Working_Principle"],
                    "Related_CPCs": _module["Related_CPCs"]
                }
                _current_module = {
                    "Module_Name": _module_name,
                    "Function": _module_function,
                    "Working_Principle": _module_working_principle,
                    "Related_CPCs": _module_cpc
                }
                _save_disabled = (not _module_name) or (not _module_function) or (not _module_working_principle) or (not _module_cpc) or (_raw_module["Related_CPCs"] != _current_module["Related_CPCs"])
                if st.button("Save", key=f"module_{_module_index}_save_button", width="stretch", disabled=_save_disabled):
                    st.session_state.reset_mark["change_function_module"] = True
                    _module["Module_Name"] = _module_name
                    _module["Function"] = _module_function
                    _module["Working_Principle"] = _module_working_principle
                    st.rerun()
                _re_generate_disabled = not _module_cpc or (_raw_module["Related_CPCs"] == _current_module["Related_CPCs"])
                if st.button("Re-Generate", key=f"module_{_module_index}_re_generate_button", width="stretch", disabled=_re_generate_disabled):
                    st.session_state.reset_mark["change_function_module"] = True
                    st.toast("Re-Generate the Function Module...", icon='🔄')

                    _cs_functions[_module_index]["Related_CPCs"] = deepcopy(_module_cpc)
                    _regenerated_function_desc = _regenerate_function_description(_module_index)
                    _cs_functions[_module_index] = deepcopy(_regenerated_function_desc)

                    st.session_state.reset_mark["init_function_module"] = True
                    st.toast("Re-Generate complete!", icon='🎉')
                    time.sleep(0.3)
                    st.rerun()
                if st.button("Remove", key=f"module_{_module_index}_remove_button", width="stretch"):
                    st.session_state.reset_mark["change_function_module"] = True
                    _cs_functions.pop(_module_index)

                    del st.session_state[f"module_{len(_cs_functions)}_name"]
                    del st.session_state[f"module_{len(_cs_functions)}_function"]
                    del st.session_state[f"module_{len(_cs_functions)}_working_principle"]
                    del st.session_state[f"module_{len(_cs_functions)}_cpc"]

                    st.rerun()
                with st.container():
                    if _current_module == _raw_module:
                        st.success("Saved!")
                    else:
                        st.warning("Not Saved!")

    # 整体编辑功能模块
    _col_clean_all, _col_add_module, _col_save_all = st.columns(3)
    with _col_clean_all:
        if st.button("Clean All Modules", key="clean_all_function_modules_button", width="stretch", disabled=not _cs_functions):
            st.session_state.reset_mark["init_function_module"] = True
            st.session_state.solution_info["adjusted_conceptual_design_proposal"]["Function_Modules"] = []
            st.rerun()
    with _col_add_module:
        if st.button("Add Function Module", key="add_function_module_button", width="stretch"):
            st.session_state.reset_mark["init_function_module"] = True
            _cs_functions.append({
                "Module_Name": "",
                "Function": "",
                "Working_Principle": "",
                "Related_CPCs": []
            })
            st.rerun()
    with _col_save_all:
        if st.button("Save Solutions", key="save_all_function_modules_button", width="stretch"):
            st.session_state.solution_info["conceptual_design_proposal"] = deepcopy(st.session_state.solution_info["adjusted_conceptual_design_proposal"])
            reset_from_conceptual_design_proposal()
            st.session_state.reset_mark["show_conceptual_solution_adjustment_page"] = False
            st.session_state.reset_mark["remove_function_module"] = False
            st.rerun()


def _adjust_conceptual_design_proposal():
    with st.expander("Conceptual Design Proposal Adjustment", expanded=True):
        _show_cpc_info()
        _concept_solution_overview_module()
        _functions_edit_module()


def _process_conceptual_design_proposal():
    _data = _download_conceptual_design_proposal()
    _col1, _col2 = st.columns(2)
    with _col1:
        st.download_button(
            label="Download",
            data=_data,
            file_name=f"Concept_Solution_{datetime.now().strftime('%Y%m%d%H%M%S')}.md",
            key="download_conceptual_design_proposal",
            width="stretch"
        )
    with _col2:
        if st.button("Adjust", width="stretch", key="adjust_conceptual_design_proposal", disabled=st.session_state.reset_mark["show_conceptual_solution_adjustment_page"]):
            st.session_state.reset_mark["show_conceptual_solution_adjustment_page"] = True
            reset_from_conceptual_design_proposal()
            _process_adjustment_info()
            st.rerun()
    st.divider()

    if st.session_state.reset_mark["show_conceptual_solution_adjustment_page"]:
        _adjust_conceptual_design_proposal()


def conceptual_solution_design_tab():
    _recommend_cpc_mark = st.session_state.solution_info["knowledge_recommendation_cpc"]
    _recommend_patent_mark = st.session_state.solution_info["knowledge_recommendation_patent"]
    _select_cpc_mark = st.session_state.solution_info["selected_recommend_cpc"]
    _select_patent_mark = st.session_state.solution_info["selected_recommend_patent"]
    if _recommend_cpc_mark and _recommend_patent_mark and (not _select_cpc_mark or not _select_patent_mark):
        st.write("Please select your area of interest in the recommended CPCs and patents above to proceed with the design.")
    elif _select_cpc_mark and _select_patent_mark:
        _show_recommend_knowledge()
        st.divider()
        if not st.session_state.solution_info["conceptual_design_proposal"]:
            st.write("If you want to receive a conceptual design proposal based on the selected knowledge, please click the button below:")
            if st.button("Generate Conceptual Design Proposal", type="primary", key="generate_conceptual_design_proposal", width="stretch", disabled=st.session_state.disable_best_designer_help):
                st.session_state.disable_best_designer_help = True
                st.session_state.history.append(("user", "Help me design a conceptual solution"))
                st.rerun()
        else:
            st.subheader("Conceptual Design Proposal")
            _show_conceptual_design_proposal()
            _process_conceptual_design_proposal()
    else:
        pass
