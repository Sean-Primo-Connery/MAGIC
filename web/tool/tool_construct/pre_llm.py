from langchain_openai import ChatOpenAI
from ...config import config


def pre_llm(_model_type: str = "gpt-4o-mini"):
    """
    预训练大语言模型
    """
    return ChatOpenAI(
        model=_model_type,
        temperature=config.OPENAI_TEMPERATURE,
        top_p=config.OPENAI_TOP_P,
        presence_penalty=config.OPENAI_PRESENCE_PENALTY,
        frequency_penalty=config.OPENAI_FREQUENCY_PENALTY,
        api_key=config.OPENAI_API_KEY,
        base_url=config.OPENAI_BASE_URL
    )


if __name__ == "__main__":
    llm = pre_llm(_model_type="gpt-4o-mini")
    print(llm.invoke("Say hi!").content)
