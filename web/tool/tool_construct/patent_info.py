from .data_info import PATENT_CPC_MAPPING_DATA_FILE, PATENT_ABSTRACT_MAPPING_DATA_FILE, PATENT_CLAIM_MAPPING_DATA_FILE, CPC_IN_PATENT_MAPPING_DATA_FILE
from datasets import Dataset


def load_patent_cpc_mapping():
    """
    加载专利与CPC分类号的映射关系
    """
    _patent_cpc_mapping = {}
    with open(PATENT_CPC_MAPPING_DATA_FILE, 'r', encoding="utf-8") as f:
        for line in f:
            patent_id, cpc_codes = line.strip().split('\t')
            cpc_list = eval(cpc_codes)
            _patent_cpc_mapping[patent_id] = cpc_list
    return _patent_cpc_mapping


def load_patent_abstract_mapping():
    """
    加载专利与摘要的映射关系
    """
    _patent_abstract_mapping_data = Dataset.load_from_disk(PATENT_ABSTRACT_MAPPING_DATA_FILE)
    _patent_abstract_mapping_data = _patent_abstract_mapping_data.to_pandas().to_dict(orient='records')

    _patent_abstract_mapping = {}
    for _item in _patent_abstract_mapping_data:
        _patent_abstract_mapping[_item['patent']] = _item['abstract']
    return _patent_abstract_mapping


def load_patent_claim_mapping():
    """
    加载专利与权利要求的映射关系
    """
    _patent_claim_mapping_data = Dataset.load_from_disk(PATENT_CLAIM_MAPPING_DATA_FILE)
    _patent_claim_mapping_data = _patent_claim_mapping_data.to_pandas().to_dict(orient='records')

    _patent_claim_mapping = {}
    for _item in _patent_claim_mapping_data:
        _patent_claim_mapping[_item['patent']] = _item['claim']
    return _patent_claim_mapping


def load_cpc_in_patent():
    """
    加载CPC在专利中的出现情况
    """
    cpc_in_patent = {}
    with open(CPC_IN_PATENT_MAPPING_DATA_FILE, encoding='utf-8') as f:
        for line in f:
            cpc_id, patent_id = line.strip().split('\t')
            cpc_id = int(cpc_id)
            patent_id = eval(patent_id)
            patent_id = set([int(_id) for _id in patent_id])
            cpc_in_patent[cpc_id] = patent_id
    return cpc_in_patent


if __name__ == "__main__":
    patent_cpc_mapping = load_patent_cpc_mapping()
    patent_abstract_mapping = load_patent_abstract_mapping()
    patent_claim_mapping = load_patent_claim_mapping()

    print(f"patent_cpc_mapping长度为： {len(patent_cpc_mapping)}")
    print(f"patent_abstract_mapping长度为： {len(patent_abstract_mapping)}")
    print(f"patent_claim_mapping长度为： {len(patent_claim_mapping)}")
