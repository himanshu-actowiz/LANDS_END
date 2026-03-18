import os
import json
import gzip


def read_gzip_files(path):
    with gzip.open(path,"rt",encoding="utf-8") as f:
        data=f.read()
        return data


def load_xpaths(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)