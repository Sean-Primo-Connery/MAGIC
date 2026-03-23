import torch
from datasets import Dataset
import pandas as pd
import numpy as np
from math import log
from ..tool_construct.data_info import GROUP2ID_DATA_FILE, TOD_DATA_FILE, CPC_EMBEDDING_FILE, HISTORY_EDGE_FILE
from ...tool.tool_construct.cpc_info import load_cpc_info, stand_cpc_group, simplify_cpc_group


def load_group2id():
    """
    加载Group到ID的映射。Group形式如"B60W30"
    """
    _group2id = {}
    with open(GROUP2ID_DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            _group, _id = line.split("\t")
            _group2id[_group] = int(_id)
    return _group2id


def load_tod_data():
    """
    加载TOD数据
    """
    _tod_data = Dataset.load_from_disk(TOD_DATA_FILE)
    _tod_data = _tod_data.to_pandas().to_dict()
    _return_data = {}
    for _i in range(len(_tod_data['time_label'])):
        _year = _tod_data['time_label'][_i]
        _return_data[_year] = {}
        for _matrix in ['_act', '_cos_plus', '_katz', '_rwr', '_lp']:
            _return_data[_year][_matrix] = torch.tensor(np.array(_tod_data[_matrix][_i].tolist()))
        for _data in ['_x_stat', '_node_community', '_edge_index', '_cpc_neighbor']:
            _return_data[_year][_data] = _tod_data[_data][_i]
        _return_data[_year]['_node_community'] = {int(k): v for k, v in _return_data[_year]['_node_community'].items()}
        _return_data[_year]['_cpc_neighbor'] = {int(k): v for k, v in _return_data[_year]['_cpc_neighbor'].items()}

    return _return_data


def load_node_embedding():
    """
    加载节点嵌入
    """
    _node_embedding = pd.read_excel(CPC_EMBEDDING_FILE)
    _node_embedding_dict = {}
    for _i in range(len(_node_embedding)):
        _node_embedding_dict[_node_embedding['cpc'][_i]] = eval(str(_node_embedding['emb'][_i]))

    return _node_embedding_dict


def load_history_edge():
    """
    加载历史技术交互
    """
    _history_file_path = HISTORY_EDGE_FILE
    _history_edge = np.load(_history_file_path)
    _history_edge_set = set()
    for _edge in _history_edge:
        _history_edge_set.add((_edge[0], _edge[1]))
    return _history_edge_set


def cosine_similarity(vec_a: list, vec_b: list):
    """
    计算两个向量的余弦相似度
    """
    vec_a = np.array(vec_a)
    vec_b = np.array(vec_b)
    dot_product = np.dot(vec_a, vec_b)

    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)

    # noinspection PyTypeChecker
    denominator = norm_a * norm_b
    if denominator == 0:
        return 0.0  # 如果任一向量为零向量，则相似度定义为 0
    else:
        similarity = dot_product / denominator
        return np.clip(similarity, -1.0, 1.0)


def get_node_pair_feature(_cpc_embedding, _cpc_stat_dict, _label_edge_index, _id2cpc, _cpc2id, _node2community):
    """
    计算节点对特征
    """
    _cpc_pair_feature = []
    for _edge in _label_edge_index:
        # 技术相似度
        _src, _dst = _edge
        _src = _id2cpc[_src]
        _dst = _id2cpc[_dst]
        _src_emb = _cpc_embedding[_src]
        _dst_emb = _cpc_embedding[_dst]
        _tech_sim = cosine_similarity(_src_emb, _dst_emb)

        _src_section = _src[1]
        _dst_section = _dst[1]
        _same_section = 1 if _src_section == _dst_section else 0

        _src_class = _src[:4]
        _dst_class = _dst[:4]
        _same_class = 1 if _src_class == _dst_class else 0

        _src_inventor = set(_cpc_stat_dict[_src]['inventor'])
        _dst_inventor = set(_cpc_stat_dict[_dst]['inventor'])
        _com_inventor = _src_inventor.intersection(_dst_inventor)
        _com_inventor = len(_com_inventor)
        _com_inventor = log(_com_inventor+1, 2)

        _src_patentee = set(_cpc_stat_dict[_src]['patentee'])
        _dst_patentee = set(_cpc_stat_dict[_dst]['patentee'])
        _com_patentee = _src_patentee.intersection(_dst_patentee)
        _com_patentee = len(_com_patentee)
        _com_patentee = log(_com_patentee+1, 2)

        _src_company = set(_cpc_stat_dict[_src]['company'])
        _dst_company = set(_cpc_stat_dict[_dst]['company'])
        _com_company = _src_company.intersection(_dst_company)
        _com_company = len(_com_company)
        _com_company = log(_com_company+1, 2)

        _src_community = _node2community[_cpc2id[_src]]
        _dst_community = _node2community[_cpc2id[_dst]]
        _same_community = 1 if _src_community == _dst_community else 0

        _cpc_pair_feature.append([
            _tech_sim, _same_section, _same_class,
            _com_inventor, _com_patentee, _com_company,
            _same_community
        ])
    return _cpc_pair_feature


def get_edge_feature(_cpc_neighbor, _label_edge_index, _act_matrix, _cos_plus_matrix, _katz_matrix, _rwr_matrix, _lp_matrix):
    """
    计算边特征
    """
    _label_edge_feature = []
    for _edge in _label_edge_index:
        _src, _dst = _edge
        _src_neighbor = set(_cpc_neighbor[_src])
        _dst_neighbor = set(_cpc_neighbor[_dst])

        _act = _act_matrix[_src, _dst]
        _cos_plus = _cos_plus_matrix[_src, _dst]
        _katz = _katz_matrix[_src, _dst]
        _rwr = _rwr_matrix[_src, _dst]
        _lp = _lp_matrix[_src, _dst]

        if len(_src_neighbor) > 0 and len(_dst_neighbor) > 0:
            _cn = len(_src_neighbor.intersection(_dst_neighbor))
            _jc = _cn / len(_src_neighbor.union(_dst_neighbor))
            _ss = 2*_cn/(len(_src_neighbor)+len(_dst_neighbor))
            _st = _cn/((len(_src_neighbor)*len(_dst_neighbor))**0.5)
            _hp = _cn/min(len(_src_neighbor), len(_dst_neighbor))
            _hd = _cn/max(len(_src_neighbor), len(_dst_neighbor))
            _lhn = _cn/(len(_src_neighbor)*len(_dst_neighbor))
            _pa = len(_src_neighbor)*len(_dst_neighbor)
            _aa = 0
            _ra = 0
            for _n in _src_neighbor.intersection(_dst_neighbor):
                if len(_cpc_neighbor[_n]) > 1:
                    _aa += 1 / log(len(_cpc_neighbor[_n]))
                    _ra += 1 / len(_cpc_neighbor[_n])
                elif len(_cpc_neighbor[_n]) > 0:
                    _ra += 1 / len(_cpc_neighbor[_n])
            _label_edge_feature.append([log(_cn+1, 2), _jc, _ss, _st, _hp, _hd, _lhn, log(_pa+1, 2), log(_aa+1, 2), log(_ra+1, 2), _act, _cos_plus, _katz, _rwr, _lp])
        else:
            _label_edge_feature.append([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, _act, _cos_plus, _katz, _rwr, _lp])

    return _label_edge_feature


def return_tod_data(_interested_subclass_pairs: list, _interested_group_list: list = None):
    """
    输入：
        1. 关注的技术领域交互，如[('B60W', 'G05G'), ('B60W', 'G05B')]
        2. 关注的技术领域下的Group代码，如['B60W30', 'B60W2552', 'G05B17']
    处理：
        1. 确定技术领域下的Group代码
        2. 构建技术领域交互下的技术交互
        3. 去除历史技术交互
        4. 计算技术交互数据特征
        5. 处理返回数据
    """
    # Step 0: 修正_interested_group_list形式为"B60W30"形式
    _interested_group_list = [simplify_cpc_group(_cpc) for _cpc in _interested_group_list] if _interested_group_list else []

    # Step 1: 确定技术领域下的Group代码
    _group2id = load_group2id()
    _id2group = {v: k for k, v in _group2id.items()}
    _all_group_list = list(_group2id.keys())

    _cpc_info_dict = load_cpc_info()

    _subclass_include_group = {}  # Key: subclass, Value: List of groups
    for _group in _all_group_list:
        if stand_cpc_group(_group) in _cpc_info_dict:  # 确保_group在CPC信息字典中
            _subclass = _group[:4]
            if _subclass not in _subclass_include_group:
                _subclass_include_group[_subclass] = []
            _subclass_include_group[_subclass].append(_group)

    # Step 2: 构建技术领域交互下的技术交互
    _tech_interactions = []
    for _filed_interaction in _interested_subclass_pairs:
        _subclass_i, _subclass_j = _filed_interaction
        if _interested_group_list:
            for _group_i in _interested_group_list:
                if _group_i in _subclass_include_group[_subclass_i]:
                    for _group_j in _subclass_include_group[_subclass_j]:
                        if _group_i != _group_j:
                            _tech_interactions.append((_group2id[_group_i], _group2id[_group_j]))
                elif _group_i in _subclass_include_group[_subclass_j]:
                    for _group_j in _subclass_include_group[_subclass_i]:
                        if _group_i != _group_j:
                            _tech_interactions.append((_group2id[_group_i], _group2id[_group_j]))
        else:
            for _group_i in _subclass_include_group[_subclass_i]:
                for _group_j in _subclass_include_group[_subclass_j]:
                    if _group_i != _group_j:
                        _tech_interactions.append((_group2id[_group_i], _group2id[_group_j]))

    # Step 3: 去除历史技术交互
    _history_interactions = load_history_edge()
    _new_interactions = set(_tech_interactions) - _history_interactions
    _tech_interactions = []
    for _tech_interaction in _new_interactions:
        _tech_interactions.append(list(_tech_interaction))

    # Step 4: 计算技术交互数据特征
    _x_embedding = load_node_embedding()  # (N, D)

    _tod_middle_data = load_tod_data()
    _all_year = list(_tod_middle_data.keys())

    _label_edge_feature_list = []
    _edge_index_list = []
    _label_edge_feature_all, _edge_index_all = [], None

    for _year in _all_year:
        _act_matrix = _tod_middle_data[_year]['_act']
        _cos_plus_matrix = _tod_middle_data[_year]['_cos_plus']
        _katz_matrix = _tod_middle_data[_year]['_katz']
        _rwr_matrix = _tod_middle_data[_year]['_rwr']
        _lp_matrix = _tod_middle_data[_year]['_lp']
        _cpc_stat_dict = _tod_middle_data[_year]['_x_stat']
        _node2community = _tod_middle_data[_year]['_node_community']
        _edge_index = torch.tensor(np.array(_tod_middle_data[_year]['_edge_index'].tolist())).t()
        _cpc_neighbor = _tod_middle_data[_year]['_cpc_neighbor']

        _node_pair_feature = get_node_pair_feature(_x_embedding, _cpc_stat_dict, _tech_interactions, _id2group,
                                                   _group2id, _node2community)
        _edge_feature = get_edge_feature(_cpc_neighbor, _tech_interactions, _act_matrix, _cos_plus_matrix, _katz_matrix,
                                         _rwr_matrix, _lp_matrix)

        if _year != "all":
            _all_feature = []
            for _edge_f, _np_f in zip(_edge_feature, _node_pair_feature):
                _all_feature.append(_edge_f + _np_f)
            _label_edge_feature_list.append(_all_feature)
            _edge_index_list.append(_edge_index)
        else:
            for _edge_f, _np_f in zip(_edge_feature, _node_pair_feature):
                _label_edge_feature_all.append(_edge_f + _np_f)
            _edge_index_all = _edge_index

    # Step 5: 处理返回数据
    _tech_interactions_str = [(_id2group[_pair[0]], _id2group[_pair[1]]) for _pair in _tech_interactions]

    _model_data = {
        "x_emb": torch.tensor(list(_x_embedding.values()), dtype=torch.float32),  # (N, D)
        "label_edge_index": torch.tensor(_tech_interactions, dtype=torch.long).t(),  # (2, E)
        "edge_index_every_year": _edge_index_list,  # List[(2, E_year)]
        "edge_index_all_year": torch.tensor(np.array(_edge_index_all.tolist()), dtype=torch.long),  # (2, E_all)
        "label_edge_feature_every_year": torch.tensor(_label_edge_feature_list, dtype=torch.float32),  # (T, E, F)
        "label_edge_feature_all_year": torch.tensor(_label_edge_feature_all, dtype=torch.float32)  # (E, F)
    }

    return _tech_interactions_str, _model_data


if __name__ == '__main__':
    interested_subclass_pairs = [("B60W", "G05B"), ("B60W", "G05G")]
    interested_group_list = ["B60W30", "B60W2552", "G05B17"]
    interact_data, tod_data = return_tod_data(interested_subclass_pairs, interested_group_list)
    print(interact_data[:5])
    print(len(interact_data))

    all_key = list(tod_data.keys())
    print(tod_data[all_key[0]].shape)
    print(tod_data[all_key[1]].shape)
    print(len(tod_data[all_key[2]]), tod_data[all_key[2]][0].shape)
    print(tod_data[all_key[3]].shape)
    print(tod_data[all_key[4]].shape)
    print(tod_data[all_key[5]].shape)
