import sys
sys.path.insert(0, 'D:\Github\A-Novel-Self-supervised-Approach-for-Anomaly-Detection-of-Lifts-Based-on-LTSM-Autoencoder\WCH\L9\Door_CAE\代码')
from define import *


class CAE(nn.Module):
    def __init__(self):
        super(CAE, self).__init__()
        
        # 编码器部分
        self.encoder = nn.Sequential(
            nn.Conv1d(in_channels=channelBig,
                      out_channels=channelMid,
                      kernel_size=kernelSize,
                      stride=stride,
                      padding=padding),
            nn.ReLU(),
            nn.Conv1d(in_channels=channelMid,
                      out_channels=channelTiny,
                      kernel_size=kernelSize,
                      stride=stride,
                      padding=padding),
            nn.ReLU()
        )
        
        # 解码器部分
        self.decoder = nn.Sequential(
            nn.ConvTranspose1d(in_channels=channelTiny,
                               out_channels=channelMid,
                               kernel_size=kernelSize,
                               stride=stride,
                               padding=padding),
            nn.ReLU(),
            nn.ConvTranspose1d(in_channels=channelMid,
                               out_channels=channelBig,
                               kernel_size=kernelSize,
                               stride=stride,
                               padding=padding),
            nn.Sigmoid()
        )

    def forward(self, x):
        x = self.encoder(x)
        x = self.decoder(x)
        return x
