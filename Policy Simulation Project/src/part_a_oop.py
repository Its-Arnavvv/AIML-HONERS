from pathlib import Path
import pandas as pd


class SensorStream:
    def __init__(self, name, file_path):
        self.name = name
        self.file_path = Path(file_path)
        self.data = None

    def load(self):
        df = pd.read_csv(self.file_path)
        df["source"] = self.name
        self.data = df
        return df


class VibrationAsset:
    def __init__(self, asset_id, streams):
        self.asset_id = asset_id
        self.streams = streams

    def combine_streams(self):
        frames = []
        for stream in self.streams:
            df = stream.data if stream.data is not None else stream.load()
            frames.append(df)
        merged = pd.concat(frames, ignore_index=True)
        merged = merged.sort_values(["asset_id", "cycle"]).reset_index(drop=True)
        return merged