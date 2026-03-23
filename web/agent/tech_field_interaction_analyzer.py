from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from ..agent.json_corrector import json_corrector
from langchain.schema.runnable import RunnableLambda


# 技术领域交互分析器回答框架
tech_field_interaction_response_schemas = [
    ResponseSchema(
        name="Integration_Potential",
        description="A paragraph about the analysis of the integration potential of the two technology domains represented by CPC codes.",
        type="str",
    )
]
tech_field_interaction_output_parser = StructuredOutputParser.from_response_schemas(tech_field_interaction_response_schemas)
tech_field_interaction_format_instructions = tech_field_interaction_output_parser.get_format_instructions(only_json=True)

# 技术领域交互分析器提示词
tech_field_interaction_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are a technology-convergence consultant with extensive patent-analysis experience, specializing in assessing the integration potential of different technology domains to achieve commercial and R&D objectives."
)
tech_field_interaction_requirement = """
# Task:
1. Develop a comprehensive understanding of the definitions and technology scopes of the **{cpc1}** and **{cpc1}** codes.
2. Gain a thorough grasp of each code’s child CPC codes and their respective definitions.
3. Prepare an Integration Potential analysis for **{cpc1}** and **{cpc1}** codes in the following format:
    The [specific technology, equipment or method] represented by {cpc1} can be integrated with the [specific technology, equipment or method] represented by {cpc2} to create [specific technology, equipment or method], thereby improving [specific effects] in {objective} (or solving [specific issues or challenges] in {objective}).

# Relevant information:
**CPC1**: {cpc1}
- Definition: {cpc1_definition}
- Technical_Scope: {cpc1_technical_scope}
- Child CPCs:
{cpc1_children}

**CPC2**: {cpc2}
- Definition: {cpc2_definition}
- Technical_Scope: {cpc2_technical_scope}
- Child CPCs:
{cpc2_children}

# Output:
You must return a valid JSON string that conforms to the following JSON framework.
{tech_field_interaction_format_instructions}
"""
tech_field_interaction_human_prompt = HumanMessagePromptTemplate.from_template(tech_field_interaction_requirement)
tech_field_interaction_prompt = ChatPromptTemplate.from_messages([tech_field_interaction_system_prompt, tech_field_interaction_human_prompt])

# 准备模型
tech_field_interaction_llm = pre_llm(_model_type=config.TECH_FIELD_INTERACTION_ANALYZER_MODEL)

# 组合技术领域交互分析器
json_corrector_for_tech_field_interaction = json_corrector | tech_field_interaction_output_parser
robust_tech_field_parser = (
    RunnableLambda(lambda txt: tech_field_interaction_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_tech_field_interaction]
    )
)
tech_field_interaction_analyzer = tech_field_interaction_prompt | tech_field_interaction_llm | robust_tech_field_parser

if __name__ == "__main__":
    test_tech_field_info = {
        'objective': 'Automated driving route planning',
        'cpc1': 'B66D',
        'cpc1_definition': 'capstans; winches; tackles, e.g. pulley blocks; hoists',
        'cpc1_technical_scope': 'The CPC code B66D encompasses devices such as capstans, winches, tackles (including pulley blocks), and hoists, which are employed for lifting and hauling operations. The child CPC codes provide a more detailed breakdown of specific mechanisms and appliances related to winding ropes, cables, or chains, as well as portable lifting devices, braking mechanisms specific to lifting gear, and further classifications of capstans, winches, or hoists. In the context of automated vehicle information processing, B66D plays a crucial role by facilitating the movement and control of heavy loads, thereby contributing to the operational efficiency and safety of autonomous systems.',
        'cpc1_children': '   - B66D1/00: rope, cable, or chain winding mechanisms; capstans\n   - B66D3/00: portable or mobile lifting or hauling appliances\n   - B66D5/00: braking or detent devices characterised by application to lifting or hoisting gear, e.g. for controlling the lowering of loads\n   - B66D2700/00: capstans, winches or hoists\n',
        'cpc2': 'B66C',
        'cpc2_definition': 'cranes; load-engaging elements or devices for cranes, capstans, winches, or tackles',
        'cpc2_technical_scope': 'The CPC classification symbol B66C pertains to cranes and associated load-engaging elements or devices, which are integral to the operation of lifting and lowering mechanisms. This classification encompasses various components, including those specifically designed for transmitting lifting forces to different types of materials and structures, as well as safety features and supporting frameworks essential for crane functionality. B66C and its subordinate codes play a critical role in automating the handling of materials in automated driving vehicle systems, enhancing efficiency in the transportation and manipulation of goods.',
        'cpc2_children': '   - B66C1/00: load-engaging elements or devices attached to lifting or lowering gear of cranes or adapted for connection therewith for transmitting lifting forces to articles or groups of articles\n   - B66C3/00: load-engaging elements or devices attached to lifting or lowering gear of cranes or adapted for connection therewith and intended primarily for transmitting lifting forces to loose materials; grabs\n   - B66C5/00: base supporting structures with legs\n   - B66C6/00: girders, or track-supporting structures, specially adapted for cranes\n   - B66C7/00: runways, tracks or trackways for trolleys or cranes\n   - B66C9/00: travelling gear incorporated in or fitted to trolleys or cranes\n   - B66C11/00: trolleys or crabs, e.g. operating above runways\n   - B66C13/00: other constructional features or details\n   - B66C15/00: safety gear\n   - B66C17/00: overhead travelling cranes comprising one or more substantially horizontal girders the ends of which are directly supported by wheels or rollers running on tracks carried by spaced supports\n   - B66C19/00: cranes comprising trolleys or crabs running on fixed or movable bridges or gantries\n   - B66C21/00: cable cranes, i.e. comprising hoisting devices running on aerial cable-ways\n   - B66C23/00: cranes comprising essentially a beam, boom, or triangular structure acting as a cantilever and mounted for translatory of swinging movements in vertical or horizontal planes or a combination of such movements, e.g. jib-cranes, derricks, tower cranes\n   - B66C25/00: cranes not provided for in groups b66c17/00 - b66c23/00\n   - B66C2700/00: cranes\n',
        'tech_field_interaction_format_instructions': tech_field_interaction_format_instructions
    }

    result = tech_field_interaction_analyzer.invoke(test_tech_field_info)
    print(result)
