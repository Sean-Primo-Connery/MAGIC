from ...config import config
from langchain_openai import OpenAIEmbeddings
import os
from langchain_community.vectorstores.faiss import FAISS
from .cpc_info import get_cpc_children, load_cpc_info
from .data_info import CPC_SUBCLASS_DATA_FILE, CPC_GROUP_DATA_FILE, PATENT_TEXT_DATA_FILE


os.environ["OPENAI_API_KEY"] = config.OPENAI_API_KEY
os.environ["OPENAI_API_BASE"] = config.OPENAI_BASE_URL

embedding_model = OpenAIEmbeddings(model='text-embedding-3-large', dimensions=3072)

info_file_path_dict = {
    "cpc_subclass": CPC_SUBCLASS_DATA_FILE,
    "cpc_group": CPC_GROUP_DATA_FILE,
    "patent": PATENT_TEXT_DATA_FILE,
}


def get_top_retrieval(_query: str, _k=10, _info_type="cpc_subclass"):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶路线规划"
    处理：
        1. 加载向量数据库
        2. 进行相似度搜索
        3. 获取检索结果的内容、来源和分数
        4. 处理Children信息
    """
    assert _info_type.lower() in ["cpc_subclass", "cpc_group", "patent"], "info_type must be one of ['cpc_subclass', 'cpc_group', 'patent']"

    # Step 1: 加载向量数据库
    _vs = FAISS.load_local(info_file_path_dict[_info_type], embedding_model, allow_dangerous_deserialization=True)
    # Step 2: 进行相似度搜索
    _res = _vs.similarity_search_with_score(_query, k=_k)

    # Step 3: 获取检索结果的内容、来源和分数
    _page_contents = [item[0].page_content for item in _res]
    _sources = [item[0].metadata['source'] for item in _res]
    _scores = [item[1] for item in _res]

    # Step 4: 处理Children信息
    _cpc_info_dict = load_cpc_info()
    if _info_type.lower() in ["cpc_subclass", "cpc_group"]:
        _child_list, _child_classifications = [], []
        for _source in _sources:
            _child, _child_class = get_cpc_children(_source, _cpc_info_dict, _cpc_type=_info_type)
            _child_list.append(_child)
            _child_classifications.append(_child_class)
    else:
        _child_list = [[] for _ in range(len(_sources))]
        _child_classifications = [[] for _ in range(len(_sources))]

    return _page_contents, _sources, _scores, zip(_child_list, _child_classifications)


if __name__ == "__main__":
    query = "自动驾驶路线规划"
    page_contents, sources, scores, children = get_top_retrieval(query, _k=10, _info_type="cpc_group")
    for content, source, score, child in zip(page_contents, sources, scores, children):
        print(f"Source: {source}, Score: {score:.4f}")
        print(f"Content: {content}")
        print(f"Child symbols: {child}")
        print("=" * 100)
