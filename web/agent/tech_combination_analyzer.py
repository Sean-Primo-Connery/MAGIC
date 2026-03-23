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


# 技术组合分析器回答框架
tech_combination_analyzer_response_schemas = [
    ResponseSchema(
        name="Combined_Function",
        description="A one-sentence summary of what functionality this combination of technologies can achieve.",
        type="Tuple"
    ),
    ResponseSchema(
        name="Tech_Contribution",
        description="A dictionary where each key is a CPC code from the combination, and each value is a one-sentence explanation of how that CPC contributes to the Combined_Function.",
        type="dict"
    ),
    ResponseSchema(
        name="Detailed_Description",
        description="A paragraph that explains how CPC codes work together to deliver the desired functionality.",
        type="str"
    )
]
tech_combination_analyzer_output_parser = StructuredOutputParser.from_response_schemas(tech_combination_analyzer_response_schemas)
tech_combination_analyzer_format_instructions = tech_combination_analyzer_output_parser.get_format_instructions(only_json=True)

# 技术组合分析器提示词
tech_combination_analyzer_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are a technology integration expert with deep expertise in patent analysis, specializing in evaluating how different technologies can be combined to create innovative solutions."
)
tech_opportunity_discovery_requirement = """
# Task:
1. Fully understand the definition of each CPC code and its constituent technologies (child CPCs).
2. Distill the combined capabilities of these CPC codes into a concise **Combined_Function** description.
3. Analyze how each CPC code contributes to achieving that function, and summarize these contributions in the **Tech_Contribution** section.
4. In the **Detailed_Description** section, provide a thorough explanation of how the individual technologies integrate to create **Combined_Function**.

# Technology Combination:
{technology_combination}

# Output:
You must return a valid JSON string that conforms to the following JSON framework.
{tech_combination_analyzer_format_instructions}
"""
tech_combination_analyzer_human_message_prompt = HumanMessagePromptTemplate.from_template(tech_opportunity_discovery_requirement)
tech_combination_analyzer_prompt = ChatPromptTemplate.from_messages([tech_combination_analyzer_system_prompt, tech_combination_analyzer_human_message_prompt])

# 准备模型
tech_combination_analyzer_llm = pre_llm(_model_type=config.TECH_COMBINATION_ANALYZER_MODEL)

# 组合技术组合分析器
json_corrector_for_tech_field_interaction = json_corrector | tech_combination_analyzer_output_parser
robust_tech_combination_analyzer_parser = (
    RunnableLambda(lambda txt: tech_combination_analyzer_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_tech_field_interaction]
    )
)
tech_combination_analyzer = tech_combination_analyzer_prompt | tech_combination_analyzer_llm | robust_tech_combination_analyzer_parser


if __name__ == "__main__":
    test_tech_combination_info = {
        "technology_combination": '- H04W16: network planning, e.g. coverage or traffic planning tools; network deployment, e.g. resource partitioning or cells structures\n  Technical Scope: The H04W16 CPC code encompasses technologies related to network planning and deployment, focusing on tools and methodologies for optimizing resource allocation, coverage, traffic management, and cell structures within communication networks.\n  Child CPCs:\n   - H04W16/02: network planning, e.g. coverage or traffic planning tools; network deployment, e.g. resource partitioning or cells structures -> resource partitioning among network components, e.g. reuse partitioning\n   - H04W16/14: network planning, e.g. coverage or traffic planning tools; network deployment, e.g. resource partitioning or cells structures -> spectrum sharing arrangements {between different networks} \n   - H04W16/18: network planning, e.g. coverage or traffic planning tools; network deployment, e.g. resource partitioning or cells structures -> network planning tools\n   - H04W16/22: network planning, e.g. coverage or traffic planning tools; network deployment, e.g. resource partitioning or cells structures -> traffic simulation tools or models\n   - H04W16/24: network planning, e.g. coverage or traffic planning tools; network deployment, e.g. resource partitioning or cells structures -> cell structures\n\n- H04W24: supervisory, monitoring or testing arrangements\n  Technical Scope: The H04W24 CPC code encompasses supervisory, monitoring, or testing arrangements for optimizing, maintaining, and evaluating operational conditions in network communications.\n  Child CPCs:\n   - H04W24/02: supervisory, monitoring or testing arrangements -> arrangements for optimising operational condition\n   - H04W24/04: supervisory, monitoring or testing arrangements -> arrangements for maintaining operational condition\n   - H04W24/06: supervisory, monitoring or testing arrangements -> testing, {supervising or monitoring} using simulated traffic\n   - H04W24/08: supervisory, monitoring or testing arrangements -> testing, {supervising or monitoring} using real traffic\n   - H04W24/10: supervisory, monitoring or testing arrangements -> scheduling measurement reports {; arrangements for measurement reports} \n\n- H04W72: local resource management\n  Technical Scope: The H04W72 CPC code encompasses technologies related to the management of local resources in wireless communication, including selection, allocation, and scheduling of wireless resources, as well as control signaling and criteria for resource management.\n  Child CPCs:\n   - H04W72/02: local resource management -> selection of wireless resources by user or terminal\n   - H04W72/04: local resource management -> wireless resource allocation\n   - H04W72/12: local resource management -> wireless traffic scheduling\n   - H04W72/20: local resource management -> control channels or signalling for resource management\n   - H04W72/30: local resource management -> resource management for broadcast services\n   - H04W72/40: local resource management -> resource management for direct mode communication, e.g. d2d or sidelink\n   - H04W72/50: local resource management -> allocation or scheduling criteria for wireless resources\n\n- H04W28: network traffic management; network resource management\n  Technical Scope: The H04W28 CPC code encompasses technologies related to managing network traffic and resources to ensure efficient data flow and optimal utilization of network capabilities.\n  Child CPCs:\n   - H04W28/02: network traffic management; network resource management -> traffic management, e.g. flow control or congestion control\n   - H04W28/16: network traffic management; network resource management -> central resource management; negotiation of resources or communication parameters, e.g. negotiating bandwidth or qos [quality of service]\n',
        "tech_combination_analyzer_format_instructions": tech_combination_analyzer_format_instructions
    }

    result = tech_combination_analyzer.invoke(test_tech_combination_info)
    print(result)
