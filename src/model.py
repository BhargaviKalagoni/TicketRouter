
import torch
from torch import nn


class FastText(nn.Module):

    def __init__(self, num_embeddings, dim, num_classes):

        super().__init__()

        self.embedding = nn.EmbeddingBag(
            num_embeddings,
            dim,
            mode="mean"
        )

        self.fc = nn.Linear(dim, num_classes)

        r = 1.0 / dim

        self.embedding.weight.data.uniform_(-r, r)

        self.fc.weight.data.zero_()

        self.fc.bias.data.zero_()

    def forward(self, ids, offsets):

        return self.fc(self.embedding(ids, offsets))


def collate(batch_ids):

    offsets = [0]

    for ids in batch_ids[:-1]:

        offsets.append(offsets[-1] + len(ids))

    flat = [i for ids in batch_ids for i in ids]

    return (
        torch.tensor(flat, dtype=torch.long),
        torch.tensor(offsets, dtype=torch.long)
    )
