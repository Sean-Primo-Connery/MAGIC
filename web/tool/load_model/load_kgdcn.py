import sys
import torch
import torch.nn as nn
import random
import numpy as np
from sklearn.metrics import roc_auc_score
from ..tool_construct.data_info import KGDCN_MODEL_FILE
from ..tool_construct.model_tool import device_from_str


class Aggregator(nn.Module):
    """
    KDGCN 的邻居聚合器
    """
    def __init__(self, batch_size, dim, dropout=0.1):
        super().__init__()
        self.batch_size = batch_size
        self.dim = dim

        self.neighbor_aggr_linear = nn.Linear(dim, dim, bias=True)
        self.neighbor_aggr_act = nn.Tanh()

        self.weights = nn.Linear(dim, dim, bias=True)

        self.dropout = nn.Dropout(dropout)

    def forward(self, self_vectors, neighbor_vectors, neighbor_relations, user_embeddings, act):
        # 对齐batch_size
        bs = user_embeddings.size(0)
        if bs != self.batch_size:
            self.batch_size = bs

        # 邻居信息 [bs, L, dim]
        neighbors_agg = self._mix_neighbor_vectors(neighbor_vectors, neighbor_relations, user_embeddings)
        # 确保 self_vectors 也是 [bs, L, dim]
        if self_vectors.dim() == 2:  # [bs, dim] -> [bs, 1, dim]
            self_vectors = self_vectors.view(self.batch_size, 1, self.dim)
        else:                        # [bs, L, dim]，顺手规范一下
            self_vectors = self_vectors.view(self.batch_size, -1, self.dim)

        # 残差聚合
        output = self_vectors + neighbors_agg  # [bs, L, dim]

        # 展平成 [bs*L, feat_dim] 过线性层
        feat_dim = output.size(-1)
        output = output.contiguous().view(-1, feat_dim)
        output = self.dropout(output)
        output = self.weights(output)
        output = act(output)

        # 再还原回 [bs, L, dim]
        return output.view(self.batch_size, -1, self.dim)

    def _mix_neighbor_vectors(self, neighbor_vectors, neighbor_relations, user_embeddings):
        # user: [batch_size, dim] --> [batch_size, 1, 1, dim]
        user_embeddings = user_embeddings.view(self.batch_size, 1, 1, self.dim)

        # attn: [batch_size, L, n_neighbor, dim]
        user_relation_scores = (user_embeddings * neighbor_relations).sum(dim=-1)       # [bs, L, n_neighbor]
        user_relation_scores = torch.softmax(user_relation_scores, dim=-1).unsqueeze(-1)    # [bs, L, n_neighbor, 1]
        user_relation_scores = self.dropout(user_relation_scores)  # [bs, L, n_neighbor, 1]

        # neighbor_vectors: [batch_size, L, n_neighbor, dim]
        neighbors_aggregated = (user_relation_scores * self.neighbor_aggr_act(self.neighbor_aggr_linear(neighbor_vectors))).sum(dim=2)    # [bs, L, dim]

        return neighbors_aggregated  # [batch_size, L, dim]


class KGCN(nn.Module):
    """
    KGDCN 模型
    """
    def __init__(self, args, n_entity, n_relation, kg):
        super(KGCN, self).__init__()

        self.n_entity = n_entity
        self.n_relation = n_relation
        self.n_neighbor = args.n_neighbor

        self.dim = args.dim
        self.batch_size = args.batch_size
        self.n_iter = args.iter

        if args.use_gpu:
            self.device = 'cuda'
        else:
            self.device = 'cpu'

        self.entity_emb = nn.Embedding(n_entity, args.dim)
        self.rel_vec_emb = nn.Embedding(n_relation, args.dim)

        self.kg = kg
        self._gen_adj()

        self.criterion = nn.BCELoss()
        self.aggregator = Aggregator(self.batch_size, self.dim)

        self.trans_interest = nn.Linear(args.dim, args.dim, bias=True)
        self.trans_interest_act = nn.Tanh()

        self.predictor = nn.Sequential(
            nn.BatchNorm1d(args.dim*2),
            nn.Linear(args.dim * 2, args.dim),
            nn.Dropout(args.dropout),
            nn.LeakyReLU(0.1),
            nn.Linear(args.dim, args.dim // 2),
            nn.Dropout(args.dropout),
            nn.LeakyReLU(0.1),
            nn.Linear(args.dim // 2, 1),
            nn.Sigmoid()
        )

        self.dropout = nn.Dropout(args.dropout)

    def _gen_adj(self):
        self.adj_ent = torch.empty(int(self.n_entity), int(self.n_neighbor), dtype=torch.long)
        self.adj_rel = torch.empty(int(self.n_entity), int(self.n_neighbor), dtype=torch.long)

        for e in self.kg:
            if len(self.kg[e]) >= self.n_neighbor:
                neighbors = random.sample(self.kg[e], int(self.n_neighbor))
            else:
                neighbors = random.choices(self.kg[e], k=int(self.n_neighbor))

            self.adj_ent[e] = torch.LongTensor([ent for ent, _ in neighbors])
            self.adj_rel[e] = torch.LongTensor([rel for _, rel in neighbors])

        self.adj_ent = self.adj_ent.to(self.device)
        self.adj_rel = self.adj_rel.to(self.device)

    def _get_neighbors(self, v):
        entities = [v]
        relations = []

        for h in range(self.n_iter):
            neighbor_entities = self.adj_ent[entities[h]].view((self.batch_size, -1))
            neighbor_relations = self.adj_rel[entities[h]].view((self.batch_size, -1))
            entities.append(neighbor_entities)
            relations.append(neighbor_relations)

        return entities, relations

    def _aggregate(self, user_embeddings, entities, relations):
        entity_vectors = [self.entity_emb(entity) for entity in entities]
        relation_vectors = [self.rel_vec_emb(relation) for relation in relations]

        for i in range(self.n_iter):
            if i == self.n_iter - 1:
                act = torch.tanh
            else:
                act = torch.sigmoid

            entity_vectors_next_iter = []
            for hop in range(self.n_iter - i):
                vector = self.aggregator(
                    self_vectors=entity_vectors[hop],
                    neighbor_vectors=entity_vectors[hop + 1].view((self.batch_size, -1, self.n_neighbor, self.dim)),
                    neighbor_relations=relation_vectors[hop].view((self.batch_size, -1, self.n_neighbor, self.dim)),
                    user_embeddings=user_embeddings,
                    act=act)
                entity_vectors_next_iter.append(vector)
            entity_vectors = entity_vectors_next_iter

        return entity_vectors[0].view((self.batch_size, self.dim))

    def forward(
            self,
            items: torch.LongTensor,
            labels: torch.LongTensor,
            user_cpc: torch.LongTensor,
    ):
        # [batch size, dim]
        item_embeddings = self.entity_emb(items)

        batch_size = item_embeddings.size(0)
        if batch_size != self.batch_size:
            self.batch_size = batch_size

        # 获取用户兴趣向量
        # [batch size, 2, dim]
        user_embeddings = self.entity_emb(user_cpc)
        # [batch size, dim]
        u = user_embeddings.mean(dim=1)
        u_interest = self.trans_interest_act(self.trans_interest(u))

        # Item增强
        entities, relations = self._get_neighbors(items)
        item_embeddings = self._aggregate(u_interest, entities, relations)  # [batch size, dim]

        # User增强
        user_cpc_1, user_cpc_2 = user_cpc[:, 0], user_cpc[:, 1]
        entities_1, relations_1 = self._get_neighbors(user_cpc_1)
        entities_2, relations_2 = self._get_neighbors(user_cpc_2)
        user_embeddings_1 = self._aggregate(u_interest, entities_1, relations_1)  # [batch size, dim]
        user_embeddings_2 = self._aggregate(u_interest, entities_2, relations_2)  # [batch size, dim]

        user_embeddings_new = torch.stack([user_embeddings_1, user_embeddings_2], dim=1)  # [batch size, 2, dim]
        user_embeddings_new = user_embeddings_new.mean(dim=1)  # [batch size, dim]

        # 预测
        scores = self._pred(user_embeddings_new, item_embeddings).squeeze(-1)  # [batch size]

        return_dict = self._compute_loss(
            scores, labels
        )
        return_dict["scores"] = scores

        return return_dict

    def _compute_loss(self, scores, labels):
        base_loss = self.criterion(scores, labels.float())
        return dict(base_loss=base_loss)

    def _pred(self, user_embeddings, items_embeddings):
        pred_embeddings = torch.cat([user_embeddings, items_embeddings], dim=1)
        scores = self.predictor(pred_embeddings)
        return scores

    def evaluate(self, items, labels, user_cpc):
        return_dict = self.forward(items, labels, user_cpc)
        scores = return_dict["scores"].detach().cpu().numpy()
        labels = labels.cpu().numpy()

        auc = roc_auc_score(y_true=labels, y_score=scores)

        predictions = [1 if i >= 0.5 else 0 for i in scores]
        acc = np.mean(np.equal(predictions, labels))

        return auc, acc


def load_kgdcn_model(_model_path: str, _device: str = "cpu"):
    """
    加载 KGDCN 模型
    """
    _device = device_from_str(_device)

    # 关键：为旧 pickle 提供同名入口
    sys.modules.setdefault("__main__", sys.modules[__name__])
    sys.modules["__main__"].KGCN = KGCN
    sys.modules["__main__"].Aggregator = Aggregator

    _model = torch.load(_model_path, map_location=_device, weights_only=False)
    _model.to(_device).eval()
    return _model


if __name__ == "__main__":
    model = load_kgdcn_model(KGDCN_MODEL_FILE, "cpu")
    print(model)
    