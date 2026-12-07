import json
import os
from io import BytesIO
from urllib import request

import numpy as np
import onnxruntime as ort
from PIL import Image

MODEL_PATH = os.getenv("MODEL_PATH", "hair_classifier_v1.onnx")
TARGET_SIZE = (200, 200)

# ImageNet normalization, same as homework 8
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
input_name = session.get_inputs()[0].name
output_name = session.get_outputs()[0].name


def download_image(url):
    with request.urlopen(url) as resp:
        buffer = resp.read()
    stream = BytesIO(buffer)
    img = Image.open(stream)
    return img


def prepare_image(img, target_size):
    if img.mode != "RGB":
        img = img.convert("RGB")
    img = img.resize(target_size, Image.BILINEAR)
    return img


def preprocess(img):
    x = np.array(img, dtype=np.float32) / 255.0  # HWC, [0, 1]
    x = (x - MEAN) / STD
    x = x.transpose(2, 0, 1)  # CHW
    return np.expand_dims(x, axis=0)  # NCHW


def predict(url):
    img = prepare_image(download_image(url), TARGET_SIZE)
    x = preprocess(img)
    result = session.run([output_name], {input_name: x})
    return float(result[0].reshape(-1)[0])


def _response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }


def lambda_handler(event, context):
    url = event.get("image_url") or event.get("url")
    if not url:
        return _response(400, {"error": "Provide the image URL as 'image_url'"})
    return _response(200, {"straight_probability": predict(url)})
