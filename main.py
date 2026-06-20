from pathlib import Path

from fastapi import FastAPI, Request
from pydantic import BaseModel
import numpy as np
import joblib
import torch
from torch import nn
import uvicorn
import time
import uuid
import file_creation
import discord

base = Path(__file__).resolve().parent
modelDirectory = base / "model"
loggingDirectory = base / "logs"

class TemporalCNN(nn.Module):
    def __init__(self, in_ch=3, emb_dim=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv1d(in_ch, 32, 5, padding=2),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.MaxPool1d(2),
            nn.Conv1d(32, 64, 5, padding=2),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.MaxPool1d(2),
            nn.Conv1d(64, 128, 5, padding=2),
            nn.BatchNorm1d(128),
            nn.ReLU(),
        )
        self.pool = nn.AdaptiveAvgPool1d(1)
        self.emb = nn.Sequential(
            nn.Linear(128, emb_dim),
            nn.ReLU(),
            nn.Dropout(0.0),
        )
        self.head = nn.Linear(emb_dim, 1)

    def forward(self, x):
        z = self.net(x)
        z = self.pool(z).squeeze(-1)  # (B,128)
        e = self.emb(z)               # (B,emb_dim)
        logits = self.head(e).squeeze(-1)
        return logits, e

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
cnn = TemporalCNN(in_ch=3, emb_dim=64).to(DEVICE)
cnn.load_state_dict(torch.load(modelDirectory / "temporal_cnn.pt", map_location=DEVICE))
cnn.eval()

xgb = joblib.load(modelDirectory / "xgb_on_cnn_embedding.pkl")
meta = joblib.load(modelDirectory / "metadata.pkl")

ENG_COLS = meta["eng_cols"]
T = int(meta["T"])

class ScoreReq(BaseModel):
    features: dict

app = FastAPI()

def _get_f(features: dict, key: str, default=0.0) -> float:
    v = features.get(key, default)
    try:
        return float(v)
    except Exception:
        return float(default)

def build_seq(features: dict) -> np.ndarray:
    mx = np.zeros((T,), dtype=np.float32)
    my = np.zeros((T,), dtype=np.float32)
    cl = np.zeros((T,), dtype=np.float32)

    for i in range(1, T + 1):
        mx[i-1] = _get_f(features, f"mouseX_{i}", 0.0)
        my[i-1] = _get_f(features, f"mouseY_{i}", 0.0)
        cl[i-1] = _get_f(features, f"clicked_{i}", 0.0)

    seq = np.stack([mx, my, cl], axis=0)[None, :, :]
    return seq

def build_eng(features: dict) -> np.ndarray:
    vec = np.array([_get_f(features, k, 0.0) for k in ENG_COLS], dtype=np.float32)[None, :]
    return vec

@torch.no_grad()
def score(features: dict) -> float:
    seq = build_seq(features)
    xseq = torch.from_numpy(seq).to(DEVICE)

    _, emb = cnn(xseq)
    emb_np = emb.detach().cpu().numpy()
    eng = build_eng(features)

    xgb_in = np.hstack([emb_np, eng])
    p = float(xgb.predict_proba(xgb_in)[0, 1])
    return p

@app.post("/score")
def score_route(req: ScoreReq):
    p = score(req.features)
    label = 1 if p >= 0.9 else 0

    print(f"Score: prob_cheat={p:.4f}, label={label}")

    icd_log = {
        "id": str(uuid.uuid4()),
        "ts": time.time(),
        "model": {
            "cnn": "temporal_cnn.pt",
            "xgb": "xgb_on_cnn_embedding.pkl",
            "threshold": 0.9
        },
        "result": {
            "prob_cheat": p,
            "label": label
        },
        "features": req.features
    }

    if label == 1:
        log_path = loggingDirectory / f"{icd_log['id']}.snticd"
        file_creation.save_snticd(str(log_path), icd_log)
        discordResp = discord.sendWebhook(icd_log, str(log_path))
        print(f"Discord webhook response: {discordResp}")
    elif p >= 0.4:
        log_path = loggingDirectory / "review" / f"{icd_log['id']}.snticd"
        file_creation.save_snticd(str(log_path), icd_log)
        print(f"Saved for review: {log_path}")

    return {
        "prob_cheat": p,
        "label": label
    }

@app.post("/score/multiple")
async def multiple_score_route(request: Request):
    body = await request.json()
    playerDataArray = body.get("playerData", [])
    print(f"Received multiple score request for {len(playerDataArray)} players")

    for dataObject in playerDataArray:
        playerTag = dataObject["player"]
        features = dataObject["data"]
        p = score(features)

        label = 1 if p >= 0.9 else 0

        print(f"Score: prob_cheat={p:.4f}, label={label}")

        icd_log = {
            "id": str(uuid.uuid4()),
            "ts": time.time(),
            "model": {
                "cnn": "temporal_cnn.pt",
                "xgb": "xgb_on_cnn_embedding.pkl",
                "threshold": 0.9
            },
            "result": {
                "prob_cheat": p,
                "label": label
            },
            "features": features
        }

        if label == 1:
            log_path = loggingDirectory / f"{icd_log['id']}.snticd"
            file_creation.save_snticd(str(log_path), icd_log)
            discordResp = discord.sendMultiWebhook(icd_log, str(log_path), playerTag)
            print(f"Discord webhook response: {discordResp}")
        elif p >= 0.4:
            log_path = loggingDirectory / "review" / f"{icd_log['id']}.snticd"
            file_creation.save_snticd(str(log_path), icd_log)
            print(f"Saved for review: {log_path}")

    return "complete"

@app.get("/status")
def status():
    return "online"

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)
