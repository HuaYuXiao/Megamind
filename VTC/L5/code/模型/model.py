from define import *


class CAE(nn.Module):
    def __init__(self):
        super(CAE, self).__init__()
        
        # 编码器部分
        self.encoder = nn.Sequential(
            nn.Conv1d(in_channels=channel_big,
                      out_channels=channel_small,
                      kernel_size=kernel_size,
                      stride=stride,
                      padding=padding),
            nn.ReLU(),
            nn.Conv1d(in_channels=channel_small,
                      out_channels=channel_tiny,
                      kernel_size=kernel_size,
                      stride=stride,
                      padding=padding),
            nn.ReLU()
        )
        
        # 解码器部分
        self.decoder = nn.Sequential(
            nn.ConvTranspose1d(in_channels=channel_tiny,
                               out_channels=channel_small,
                               kernel_size=kernel_size,
                               stride=stride,
                               padding=padding),
            nn.ReLU(),
            nn.ConvTranspose1d(in_channels=channel_small,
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
