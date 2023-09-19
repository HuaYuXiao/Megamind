from define import *


class ai_model(nn.Module):
    def __init__(self, input_size, lstm_big_size, lstm_samll_size, fc_size, batch_size):
        super(ai_model, self).__init__()
        self.input_size = input_size
        self.lstm_big_size = lstm_big_size
        self.lstm_small_size = lstm_samll_size
        self.fc_size = fc_size
        self.batch_size = batch_size

        self.Encoder_LSTM_big = nn.LSTM(self.input_size, self.lstm_big_size, num_layers=1, batch_first=True)
        self.Encoder_LSTM_small = nn.LSTM(self.lstm_big_size, self.lstm_small_size, num_layers=1, batch_first=True)
        self.Encoder_fc = nn.Linear(self.lstm_small_size, self.fc_size)

        self.Decoder_fc = nn.Linear(self.fc_size, self.lstm_small_size)
        self.Decoder_LSTM_small = nn.LSTM(self.lstm_small_size, self.lstm_big_size, num_layers=1, batch_first=True)
        self.Decoder_LSTM_big = nn.LSTM(self.lstm_big_size, self.input_size, num_layers=1, batch_first=True)

        self.relu = nn.ReLU()

    def forward(self, input_x):
        input_x = input_x.view(len(input_x), 1, -1)

        encoder_lstm_big, (_, _) = self.Encoder_LSTM_big(input_x,
                                                   ((torch.zeros(1, self.batch_size, self.lstm_big_size)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.lstm_big_size)).cuda()))
        encoder_lstm_small, (_, _) = self.Encoder_LSTM_small(encoder_lstm_big,
                                                   ((torch.zeros(1, self.batch_size, self.lstm_small_size)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.lstm_small_size)).cuda()))
        encoder_fc = self.Encoder_fc(encoder_lstm_small)
        encoder_out = self.relu(encoder_fc)

        decoder_fc = self.Decoder_fc(encoder_out)
        decoder_lstm_small, (_, _) = self.Decoder_LSTM_small(decoder_fc,
                                                   ((torch.zeros(1, self.batch_size, self.lstm_big_size)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.lstm_big_size)).cuda()))
        decoder_lstm_big, (_, _) = self.Decoder_LSTM_big(decoder_lstm_small,
                                                   ((torch.zeros(1, self.batch_size, self.input_size)).cuda(),
                                                    (torch.zeros(1, self.batch_size, self.input_size)).cuda()))
        decoder_out = self.relu(decoder_lstm_big)

        return decoder_out.squeeze()
