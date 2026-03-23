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
tech_opportunity_discovery_response_schemas = [
    ResponseSchema(
        name="Interaction_Benefits",
        description="A one-sentence overview of the potential benefits brought by integrating CPC1 and CPC2.",
        type="str"
    ),
    ResponseSchema(
        name="Interaction_Opportunities",
        description="A list of innovative directions for integrating CPC1- and CPC2-related technologies.",
        type="List[str]"
    )
]
tech_opportunity_discovery_output_parser = StructuredOutputParser.from_response_schemas(tech_opportunity_discovery_response_schemas)
tech_opportunity_discovery_format_instructions = tech_opportunity_discovery_output_parser.get_format_instructions(only_json=True)

# 技术领域交互分析器提示词
tech_opportunity_discovery_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are a technology-opportunity consultant with extensive patent-analysis expertise, specializing in assessing the synergies and potential innovation pathways that emerge when two technologies converge."
)
tech_opportunity_discovery_requirement = """
# Task:
1. Develop a comprehensive understanding of the definitions and technology scopes of the **{cpc1}** and **{cpc1}** codes.
2. Gain a thorough grasp of each code’s child CPC codes and their respective definitions.
3. Analyze the potential benefits that the convergence of **{cpc1}** and **{cpc1}** could yield in achieving {objective}, and summarize them in one sentence to form **Interaction_Benefits**.
4. Explore pairings between the child CPC codes of CPC1 and CPC2 to reveal potential innovation avenues, with a particular focus on {objective}. Summarize each opportunity in a single sentence that captures the innovative thrust of fusing the two child CPC codes, and present 2–8 such opportunities under **Interaction_Opportunities**.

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
{tech_opportunity_discovery_format_instructions}
"""
tech_opportunity_discovery_human_prompt = HumanMessagePromptTemplate.from_template(tech_opportunity_discovery_requirement)
tech_opportunity_discovery_prompt = ChatPromptTemplate.from_messages([tech_opportunity_discovery_system_prompt, tech_opportunity_discovery_human_prompt])

# 准备模型
tech_field_interaction_llm = pre_llm(_model_type=config.TECH_FIELD_INTERACTION_ANALYZER_MODEL)

# 组合技术领域交互分析器
json_corrector_for_tech_field_interaction = json_corrector | tech_opportunity_discovery_output_parser
robust_tech_opportunity_discovery_parser = (
    RunnableLambda(lambda txt: tech_opportunity_discovery_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_tech_field_interaction]
    )
)
tech_opportunity_discoverer = tech_opportunity_discovery_prompt | tech_field_interaction_llm | robust_tech_opportunity_discovery_parser

if __name__ == "__main__":
    test_tech_opportunity_info = {
        'objective': '自动驾驶车辆信息处理', 'cpc1': 'G05B17',
        'cpc1_definition': 'systems involving the use of models or simulators of said systems',
        'cpc1_technical_scope': 'G05B17 encompasses systems that utilize models or simulators to enhance control and decision-making processes in various applications, particularly in automation and robotics.',
        'cpc1_children': '', 'cpc2': 'B60W2300', 'cpc2_definition': 'indexing codes relating to the type of vehicle',
        'cpc2_technical_scope': 'The CPC code B60W2300 encompasses indexing codes that categorize various types of vehicles, including trucks, agricultural vehicles, construction vehicles, and more, based on their specific configurations and uses.',
        'cpc2_children': '   - B60W2300/121: indexing codes relating to the type of vehicle -> trucks; load vehicles -> fork lift trucks, clarks\n   - B60W2300/123: indexing codes relating to the type of vehicle -> trucks; load vehicles -> light trucks\n   - B60W2300/125: indexing codes relating to the type of vehicle -> trucks; load vehicles -> heavy duty trucks\n   - B60W2300/135: indexing codes relating to the type of vehicle -> independent multi-axle long vehicles -> vehicles having wheels mounted on a vertical steerable column\n   - B60W2300/145: indexing codes relating to the type of vehicle -> tractor-trailers, i.e. combinations of a towing vehicle and one or more towed vehicles, e.g. caravans; road trains -> semi-trailers\n   - B60W2300/147: indexing codes relating to the type of vehicle -> tractor-trailers, i.e. combinations of a towing vehicle and one or more towed vehicles, e.g. caravans; road trains -> road trains\n   - B60W2300/152: indexing codes relating to the type of vehicle -> agricultural vehicles -> tractors\n   - B60W2300/154: indexing codes relating to the type of vehicle -> agricultural vehicles -> boom carrying vehicles, e.g. for crop spraying\n   - B60W2300/156: indexing codes relating to the type of vehicle -> agricultural vehicles -> ridable lawn mowers\n   - B60W2300/158: indexing codes relating to the type of vehicle -> agricultural vehicles -> harvesters\n   - B60W2300/175: indexing codes relating to the type of vehicle -> construction vehicles, e.g. graders, excavators -> skid-steer loaders\n   - B60W2300/185: indexing codes relating to the type of vehicle -> four-wheel drive vehicles -> off-road vehicles\n   - B60W2300/285: indexing codes relating to the type of vehicle -> racing vehicles, e.g. formula one cars -> go-karts\n   - B60W2300/345: indexing codes relating to the type of vehicle -> compact city vehicles, e.g., microcars or kei cars -> three wheelers not including single track vehicles\n   - B60W2300/362: indexing codes relating to the type of vehicle -> cycles; motorcycles; scooters -> buggies; quads\n   - B60W2300/365: indexing codes relating to the type of vehicle -> cycles; motorcycles; scooters -> scooters\n   - B60W2300/367: indexing codes relating to the type of vehicle -> cycles; motorcycles; scooters -> tricycles\n   - B60W2300/405: indexing codes relating to the type of vehicle -> carts, e.g. trolleys -> golf carts\n',
        'tech_opportunity_discovery_format_instructions': tech_opportunity_discovery_format_instructions
    }

    result = tech_opportunity_discoverer.invoke(test_tech_opportunity_info)
    print(result)
