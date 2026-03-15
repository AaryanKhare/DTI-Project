import pandas as pd
import numpy as np
import os
import joblib

from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from xgboost import XGBClassifier


class ValuationModel:

    def __init__(self, model_path="saved_models/model.pkl"):

        self.model_path = model_path

        self.scaler = StandardScaler()
        self.selector = SelectKBest(score_func=f_classif, k=15)

        self.model = XGBClassifier(
            n_estimators=300,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8
        )

        self.features = None

    def add_indicators(self, df):

        df = df.copy()

        for p in [5,10,20,50,100,200]:
            df[f"SMA_{p}"] = df["Close"].rolling(p).mean()

        for p in [5,10,20,50]:
            df[f"EMA_{p}"] = df["Close"].ewm(span=p).mean()

        df["ROC_5"] = df["Close"].pct_change(5)
        df["ROC_10"] = df["Close"].pct_change(10)

        df["Momentum_5"] = df["Close"] - df["Close"].shift(5)
        df["Momentum_10"] = df["Close"] - df["Close"].shift(10)

        delta = df["Close"].diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        rs = gain.rolling(14).mean() / loss.rolling(14).mean()
        df["RSI"] = 100 - (100/(1+rs))

        ema12 = df["Close"].ewm(span=12).mean()
        ema26 = df["Close"].ewm(span=26).mean()

        df["MACD"] = ema12 - ema26

        df["Volatility"] = df["Close"].rolling(20).std()

        ma20 = df["Close"].rolling(20).mean()
        std20 = df["Close"].rolling(20).std()

        df["BB_upper"] = ma20 + 2*std20
        df["BB_lower"] = ma20 - 2*std20

        df["HL_range"] = df["High"] - df["Low"]
        df["Close_Open"] = df["Close"] - df["Open"]

        return df

    def prepare_dataset(self, df):

        df = self.add_indicators(df)

        df["future_return"] = df["Close"].pct_change(5).shift(-5)
        df["target"] = (df["future_return"] > 0).astype(int)

        df = df.dropna()

        X = df.drop(columns=["target","future_return"])
        y = df["target"]

        # remove constant columns
        X = X.loc[:, X.nunique() > 1]

        return X,y

    def train(self, df):

        X,y = self.prepare_dataset(df)

        self.features = X.columns

        X = self.scaler.fit_transform(X)
        X = self.selector.fit_transform(X,y)

        self.model.fit(X,y)

        self.save_model()

    def predict(self, df):

        if not self.load_model():
            return "Model not trained yet"

        df = self.add_indicators(df)

        df = df.dropna()

        X = df[self.features].iloc[-1:]

        X = self.scaler.transform(X)
        X = self.selector.transform(X)

        pred = self.model.predict(X)[0]

        return "Bullish / Undervalued" if pred==1 else "Bearish / Overvalued"

    def save_model(self):

        os.makedirs("saved_models", exist_ok=True)

        joblib.dump(
            {
                "model":self.model,
                "scaler":self.scaler,
                "selector":self.selector,
                "features":self.features
            },
            self.model_path
        )

    def load_model(self):

        if not os.path.exists(self.model_path):
            return False

        data = joblib.load(self.model_path)

        self.model = data["model"]
        self.scaler = data["scaler"]
        self.selector = data["selector"]
        self.features = data["features"]

        return True