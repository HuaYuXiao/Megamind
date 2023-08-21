import torch
import torch.nn as nn


# input_size = 400
# lstm_size = 200    
# fc_size = 100  
# batch_size = 2048


class ai_model(nn.Module):
    def __init__(self, input_size, lstm_size, fc_size, batch_size):
        super(ai_model, self).__init__()
        self.input_size = input_size
        self.lstm_size = lstm_size
        self.fc_size = fc_size
        self.batch_size = batch_size

        self.Encoder_LSTM = nn.LSTM(self.input_size, self.lstm_size, num_layers=1, batch_first=True)
        self.Encoder_fc = nn.Linear(self.lstm_size, self.fc_size)

        self.Decoder_fc = nn.Linear(self.fc_size, self.lstm_size)
        self.Decoder_LSTM = nn.LSTM(self.lstm_size, self.input_size, num_layers=1, batch_first=True)

        self.relu = nn.ReLU()

    def forward(self, input_x):
        input_x = input_x.view(len(input_x), 1, -1)

        encoder_lstm, (_, _) = self.Encoder_LSTM(input_x,
                                                   ((torch.zeros(1, self.batch_size, self.lstm_size)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.lstm_size)).cuda()))
        encoder_fc = self.Encoder_fc(encoder_lstm)
        encoder_out = self.relu(encoder_fc)

        decoder_fc = self.Decoder_fc(encoder_out)
        decoder_lstm, (_, _) = self.Decoder_LSTM(decoder_fc,
                                                   ((torch.zeros(1, self.batch_size, self.input_size)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.input_size)).cuda()))
        decoder_out = self.relu(decoder_lstm)

        return decoder_out.squeeze()
