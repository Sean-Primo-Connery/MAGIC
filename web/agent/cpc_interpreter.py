from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from ..tool.tool_construct.cpc_info import parse_cpc_children, get_cpc_definition, get_cpc_children, load_cpc_info
from ..agent.json_corrector import json_corrector
from langchain.schema.runnable import RunnableLambda

# CPC解释器回答框架
cpc_interp_response_schemas = [
    ResponseSchema(
        name="Technical_Scope",
        description="A brief description of the CPC’s technology scope",
        type="str",
    )
]
cpc_interp_output_parser = StructuredOutputParser.from_response_schemas(cpc_interp_response_schemas)
cpc_interp_format_instructions = cpc_interp_output_parser.get_format_instructions(only_json=True)

# CPC解释器提示词
cpc_interp_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert who is very knowledgeable about the Cooperative Patent Classification (CPC) system"
)
cpc_interp_requirement = """
# Task:
1. Examine the CPC code supplied below and understand its official definition in depth.
2. Analyze every child CPC codes together with its definition.
3. Summarize the technology scope of the parent CPC code in one sentence—that is, state the main content of this technology.

# Relevant information:
- **Symbol:** {cpc}
- **Definition:** {cpc_definition}
- **Child CPCs:**
{cpc_children}
Note: The symbol “→” indicates a further refinement of a technology feature. For example, if Classification Code 1 is defined as “Technology Feature A → Technology Feature B”, it means that, under the condition of Technology Feature A, it is limited to Technology Feature B.

# Output:
You must return a valid JSON string that conforms to the following JSON framework.
{cpc_interp_format_instructions}
"""
cpc_interp_human_prompt = HumanMessagePromptTemplate.from_template(cpc_interp_requirement)
cpc_interp_prompt = ChatPromptTemplate.from_messages([cpc_interp_system_prompt, cpc_interp_human_prompt])

# 准备模型
cpc_interpreter_llm = pre_llm(_model_type=config.CPC_INTERPRETER_MODEL)

# 组合CPC解释器
json_corrector_for_cpc_interpreter = json_corrector | cpc_interp_output_parser
robust_cpc_parser = (
    RunnableLambda(lambda txt: cpc_interp_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_cpc_interpreter]
    )
)
cpc_interpreter = cpc_interp_prompt | cpc_interpreter_llm | robust_cpc_parser


def get_all_cpc_from_pairs(_cpc_pairs: list[tuple]):
    """
    从CPC对中获取所有的CPC分类号
    """
    _cpc_list = set()
    for _cpc1, _cpc2 in _cpc_pairs:
        _cpc_list.add(_cpc1)
        _cpc_list.add(_cpc2)
    return list(_cpc_list)


def cpc_batch_interp(_cpc_list: list | set, _requirement: str, _cpc_type: str = "cpc_subclass"):
    """
    批量解释CPC分类号
    输入：
        1. CPC列表, 如['B60W', 'B61L']
        2. 用户的需求（自然语言），例如"自动驾驶车辆信息处理"
        3. CPC类型，"cpc_subclass"或者"cpc_group"
    处理：
        1. 准备CPC解释器的输入数据
        2. 构建输入数据并使用CPC解释器对所有的CPC进行批量解释
        3. 返回结果
    """
    assert _cpc_type.lower() in ["cpc_subclass", "cpc_group"], "_cpc_type must be one of ['cpc_subclass', 'cpc_group']"
    # Step 1: 准备CPC解释器的输入数据
    _cpc_info_dict = load_cpc_info()

    _cpc_definitions = []
    _cpc_children = []

    for _cpc in _cpc_list:
        _definition = get_cpc_definition(_cpc, _cpc_info_dict)
        _cpc_definitions.append(_definition)

        _children, _child_definitions = get_cpc_children(_cpc, _cpc_info_dict, _cpc_type=_cpc_type)
        _cpc_children.append((_children, _child_definitions))

    # Step 2: 构建输入数据并使用CPC解释器对所有的CPC进行批量解释
    _interp_data = []
    for _cpc, _definition, _children in zip(_cpc_list, _cpc_definitions, _cpc_children):
        _interp_data.append({
            "objective": _requirement,
            "cpc": _cpc,
            "cpc_definition": _definition,
            "cpc_children": parse_cpc_children(_children),
            "cpc_interp_format_instructions": cpc_interp_format_instructions,
        })

    _cpc_interpretations = cpc_interpreter.batch(_interp_data)

    # Step 3: 返回结果
    return _cpc_interpretations, _interp_data


if __name__ == "__main__":
    test_cpc_info = {
        "objective": "Automated driving route planning",
        "cpc": "B61L",
        "cpc_definition": "guiding railway traffic; ensuring the safety of railway traffic",
        "cpc_children": parse_cpc_children((
            ['B61L1/00', 'B61L3/00', 'B61L5/00', 'B61L7/00', 'B61L9/00', 'B61L11/00', 'B61L13/00', 'B61L15/00', 'B61L17/00', 'B61L19/00', 'B61L21/00', 'B61L23/00', 'B61L25/00', 'B61L27/00', 'B61L29/00', 'B61L99/00', 'B61L2201/00', 'B61L2205/00', 'B61L2207/00', 'B61L2210/00'],
            [
                'devices along the route controlled by interaction with the vehicle or train',
                'devices along the route for controlling devices on the vehicle or train, e.g. to release brake or to operate a warning signal',
                'local operating mechanisms for points or track-mounted scotch-blocks; visible or audible signals; local operating mechanisms for visible or audible signals',
                'remote control of local operating means for points, signals, or track-mounted scotch-blocks',
                'illumination specially adapted for points, form signals, or gates',
                'operation of points from the vehicle or by the passage of the vehicle',
                'operation of signals from the vehicle or by the passage of the vehicle',
                'indicators provided on the vehicle or train for signalling purposes',
                'switching systems for classification yards',
                'arrangements for interlocking between points and signals by means of a single interlocking device {, e.g. central control} ',
                'station blocking between signal boxes in one yard',
                'control, warning or like safety means along the route or between vehicles or trains',
                'recording or indicating positions or identities of vehicles or trains or setting of track apparatus',
                'central railway traffic control systems; trackside control; communication systems specially adapted therefor',
                'safety means for rail/road crossing traffic',
                'subject matter not provided for in other groups of this subclass',
                'control methods',
                'communication or navigation systems for railway traffic',
                'features of light signals',
                'vehicle systems'
            ]
        )),
        "cpc_interp_format_instructions": cpc_interp_format_instructions,
    }

    res = cpc_interpreter.invoke(test_cpc_info)
    print(res)
    print(type(res))
    print("="*50)

    cpc_subclass_pairs = [("B60W", "G06V"), ("B60W", "G05D")]
    cpc_list = get_all_cpc_from_pairs(cpc_subclass_pairs)
    print(cpc_list)
    print("="*50)

    res, _ = cpc_batch_interp(cpc_list, "Automated driving route planning", _cpc_type="cpc_subclass")
    for r in res:
        print(r)
        print(type(r))
        print("-"*50)
    print(f"Total: {len(res)}")
