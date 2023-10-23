from define import *

class CNN_AE(nn.Module):
    def __init__(self):
        super(CNN_AE, self).__init__()
        self.encoder = nn.Sequential(
            nn.Conv1d(in_channels=channel_big,
                      out_channels=channel_small,
                      kernel_size=kernel_size,
                      stride=stride,
                      padding=padding),
            nn.ReLU(),
            nn.Conv1d(in_channels=channel_small,
                      out_channels=channel_small,
                      kernel_size=kernel_size,
                      stride=stride,
                      padding=padding),
            nn.ReLU()
        )
        self.decoder = nn.Sequential(
            nn.ConvTranspose1d(in_channels=channel_small,
                               out_channels=channel_big,
                               kernel_size=kernel_size,
                               stride=stride,
                               padding=padding),
            nn.Sigmoid(),
            nn.ConvTranspose1d(in_channels=channel_big,
                               out_channels=channel_big,
                               kernel_size=kernel_size,
                               stride=stride,
                               padding=padding),
            nn.Sigmoid()
        )

    def forward(self, x):
        x = self.encoder(x)
        x = self.decoder(x)
        return x
