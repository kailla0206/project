import os
import re

import streamlit as st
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


@st.cache_resource
def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    return genai.Client(api_key=api_key)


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


st.set_page_config(page_title="내돈내산 후기 글 변환기", page_icon="✍️")
st.title("✍️ 내돈내산 후기 글 변환기")
st.caption("고객 후기를 '내돈내산' 느낌으로 가공해 블로그·카페용 글로 완성합니다.")

sample_choice = st.selectbox(
    "샘플 후기 불러오기 (선택)",
    ["직접 입력"] + SAMPLE_REVIEWS,
)
default_review = "" if sample_choice == "직접 입력" else sample_choice

review_text = st.text_area(
    "고객 후기",
    value=default_review,
    height=120,
    placeholder="예: 이 제품 정말 좋아요. 사용하기 쉽고 내구성도 좋습니다. 다만 가격이 조금 비싼 편입니다.",
)

with st.expander("제품 정보 (선택사항)"):
    product_name = st.text_input("제품명")
    product_specs = st.text_input("주요 기능/스펙")
    product_price = st.text_input("가격대")
    product_target = st.text_input("타겟 고객층")

platform = st.radio("출력 플랫폼", ["블로그", "카페"], horizontal=True)

generate_clicked = st.button("글 생성하기", type="primary")
retry_clicked = False
if st.session_state.get("last_error"):
    retry_clicked = st.button("다시 시도해주세요")

if generate_clicked or retry_clicked:
    if not review_text.strip():
        st.warning("후기를 입력해주세요")
    else:
        client = get_client()
        if client is None:
            st.error("GEMINI_API_KEY가 설정되어 있지 않습니다. .env 파일을 확인해주세요.")
        else:
            product_info = {
                "name": product_name,
                "specs": product_specs,
                "price": product_price,
                "target": product_target,
            }
            st.session_state["last_inputs"] = (review_text, product_info, platform)
            try:
                with st.spinner("AI가 글을 작성하는 중입니다..."):
                    title, body = generate(client, review_text, product_info, platform)
                st.session_state["result"] = (title, body, platform)
                st.session_state["last_error"] = False
            except (APIError, Exception):
                st.session_state["last_error"] = True
                st.session_state.pop("result", None)
                st.error("다시 시도해주세요")

if st.session_state.get("result"):
    title, body, used_platform = st.session_state["result"]
    st.subheader(f"생성 결과 ({used_platform})")
    st.text_input("제목", value=title)
    st.text_area("본문", value=body, height=300)
    st.code(f"[제목]\n{title}\n\n[본문]\n{body}", language=None)
