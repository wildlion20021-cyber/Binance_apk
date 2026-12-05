import requests
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput

def calc_ema(prices, period):
    k = 2 / (period + 1)
    ema = prices[0]
    for p in prices[1:]:
        ema = p * k + ema * (1 - k)
    return ema

def calc_rsi(prices, period=14):
    gains, losses = [], []
    for i in range(1, len(prices)):
        diff = prices[i] - prices[i - 1]
        gains.append(max(diff, 0))
        losses.append(abs(min(diff, 0)))
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

class BinanceAPK(App):
    def build(self):
        self.layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        self.symbol_input = TextInput(text='BTCUSDT', multiline=False, font_size=28, size_hint=(1, 0.15))
        self.btn = Button(text='Qrafiki Analiz Et (15m)', font_size=24, size_hint=(1, 0.15))
        self.btn.bind(on_press=self.analyze)
        self.result = Label(text='Coin yazin ve duymeye basin\n(Mes: BTCUSDT, ETHUSDT, STRKUSDT)', font_size=22, halign='center')
        self.layout.add_widget(self.symbol_input)
        self.layout.add_widget(self.btn)
        self.layout.add_widget(self.result)
        return self.layout

    def analyze(self, instance):
        sym = self.symbol_input.text.strip().upper()
        try:
            url = f'https://api.binance.com/api/v3/klines?symbol={sym}&interval=15m&limit=50'
            data = requests.get(url, timeout=10).json()
            closes = [float(c[4]) for c in data]
            price = closes[-1]
            rsi = calc_rsi(closes, 14)
            ema9 = calc_ema(closes[-20:], 9)
            ema21 = calc_ema(closes[-30:], 21)

            if rsi < 35 and ema9 > ema21:
                signal = 'GUCLU ARTIM EHTIMALI (ALIS)'
            elif rsi > 65 and ema9 < ema21:
                signal = 'GUCLU AZALMA EHTIMALI (SATIS)'
            elif ema9 > ema21:
                signal = 'ARTIM TRENDI (Yuxari)'
            else:
                signal = 'AZALMA TRENDI (Asagi)'

            self.result.text = (
                f'{sym}\n'
                f'Qiymet: {price} USDT\n'
                f'RSI (14): {rsi:.2f}\n'
                f'EMA9: {ema9:.4f} | EMA21: {ema21:.4f}\n\n'
                f'Ehtimal: {signal}'
            )
        except Exception as e:
            self.result.text = f'Xeta bas verdi:\n{str(e)}'

if __name__ == '__main__':
    BinanceAPK().run()
