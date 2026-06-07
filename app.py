import os
import re

from flask import Flask, render_template, request
from google import genai
from google.genai.errors import APIError
from dotenv import load_dotenv

from prompts import build_authentic_prompt, build_blog_prompt, build_cafe_prompt

load_dotenv()

MODEL = "gemini-2.5-flash"

SAMPLE_REVIEWS = [
    "이 제품 정말 좋아요. 사용하기 쉽고 내구성도 좋습니다. 다만 가격이 조금 비싼 편입니다.",
    "배송은 빨랐는데 막상 받아보니 생각보다 크기가 작았어요. 그래도 디자인은 마음에 들어서 계속 쓰고 있습니다.",
    "친구 추천으로 샀는데 한 달째 잘 쓰고 있어요. 처음엔 사용법이 좀 헷갈렸는데 적응되니까 편하네요.",
]

app = Flask(__name__)

_client = None


def get_client():
    global _client
    if _client is not None:
        return _client
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    _client = genai.Client(api_key=api_key)
    return _client


def call_llm(client, prompt: str) -> str:
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text.strip()


def parse_title_body(text: str):
    title_match = re.search(r"\[제목\]\s*(.+?)\s*(?=\[본문\]|$)", text, re.S)
    body_match = re.search(r"\[본문\]\s*(.+)", text, re.S)
    title = title_match.group(1).strip() if title_match else ""
    body = body_match.group(1).strip() if body_match else text.strip()
    return title, body


def generate(client, review_text: str, product_info: dict, platform: str):
    authentic_text = call_llm(client, build_authentic_prompt(review_text, product_info))
    if platform == "블로그":
        final_text = call_llm(client, build_blog_prompt(authentic_text, product_info))
    else:
        final_text = call_llm(client, build_cafe_prompt(authentic_text, product_info))
    return parse_title_body(final_text)


@app.route("/", methods=["GET", "POST"])
def index():
    review_text = ""
    product_info = {"name": "", "specs": "", "price": "", "target": ""}
    platform = "블로그"
    result = None
    error = None

    if request.method == "POST":
        review_text = request.form.get("review_text", "").strip()
        product_info = {
            "name": request.form.get("product_name", "").strip(),
            "specs": request.form.get("product_specs", "").strip(),
            "price": request.form.get("product_price", "").strip(),
            "target": request.form.get("product_target", "").strip(),
        }
        platform = request.form.get("platform", "블로그")

        if not review_text:
            error = "후기를 입력해주세요"
        else:
            client = get_client()
            if client is None:
                error = "GEMINI_API_KEY가 설정되어 있지 않습니다. 환경 변수를 확인해주세요."
            else:
                try:
                    title, body = generate(client, review_text, product_info, platform)
                    result = {"title": title, "body": body, "platform": platform}
                except (APIError, Exception):
                    error = "다시 시도해주세요"

    return render_template(
        "index.html",
        sample_reviews=SAMPLE_REVIEWS,
        review_text=review_text,
        product_info=product_info,
        platform=platform,
        result=result,
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=True)
