import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("BRIA_API_TOKEN")

if not API_KEY:
    raise RuntimeError("BRIA API token is not configured.")

ENHANCE_INSTRUCTION = """
Prepare this image as a professional e-commerce product photograph.
Automatically identify the main product and isolate it from the surrounding environment.
Remove the background, work surface, clutter, and other environmental objects.
Preserve the main product's original shape, materials, colors, details, and proportions.
Improve lighting, exposure, contrast, and sharpness.
Place the isolated product on a clean neutral background.
Do not redesign, replace, or alter the product itself.
"""

def enhance_image(input_file, output_file):

    with open(input_file, "rb") as f:
        image_base64 = base64.b64encode(f.read()).decode("utf-8")

    url = "https://engine.prod.bria-api.com/v2/image/edit"

    headers = {
        "Content-Type": "application/json",
        "api_token": API_KEY
    }

    data = {
        "instruction": ENHANCE_INSTRUCTION,
        "images": [image_base64],
        "sync": True,
        "output_type": "png"
    }

    response = requests.post(
        url,
        headers=headers,
        json=data,
        timeout=120
    )

    if response.status_code != 200:
        raise Exception(response.text)

    try:
        result = response.json()
        image_url = result["result"]["image_url"]
    except (ValueError, KeyError, TypeError):
        raise Exception("Invalid response received from BRIA.")

    image_response = requests.get(
        image_url,
        timeout=120
    )

    if image_response.status_code != 200:
        raise Exception("Failed to download enhanced image from BRIA.")

    image_data = image_response.content

    with open(output_file, "wb") as f:
        f.write(image_data)

    return output_file

if __name__ == "__main__":
    enhance_image("example.jpg.", "nool_test.png")
    print("NOOL AI Enhance completed!")