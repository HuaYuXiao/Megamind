import torch
import torch.nn as nn


# class Autoencoder(nn.Module):
#     def __init__(self, input_dim, medium_size, encoding_dim):
#         super(Autoencoder, self).__init__()
#         self.encoder = nn.Sequential(
#             nn.Linear(input_dim, medium_size),
#             nn.ReLU(),
#             nn.Linear(medium_size, encoding_dim),
#         )
#         self.decoder = nn.Sequential(
#             nn.Linear(encoding_dim, medium_size),
#             nn.ReLU(),
#             nn.Linear(medium_size, input_dim),
#             nn.Sigmoid(),
#         )
#
#     def forward(self, x):
#         encoded = self.encoder(x)
#         decoded = self.decoder(encoded)
#
#         return decoded

class Autoencoder(nn.Module):
    def __init__(self, input_dim, encoding_dim):
        super(Autoencoder, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, encoding_dim),
        )
        self.decoder = nn.Sequential(
            nn.Linear(encoding_dim, input_dim),
            nn.Sigmoid(),
        )

    def forward(self, x):
        encoded = self.encoder(x)
        decoded = self.decoder(encoded)

        return decoded
