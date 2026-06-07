"""'내돈내산' 가공 및 블로그/카페 글 작성을 위한 프롬프트 템플릿."""


def _format_product_info(product_info: dict) -> str:
    if not product_info or not any(product_info.values()):
        return "(제품 정보 없음 — 후기 내용만으로 자연스럽게 작성)"

    lines = []
    if product_info.get("name"):
        lines.append(f"- 제품명: {product_info['name']}")
    if product_info.get("specs"):
        lines.append(f"- 주요 기능/스펙: {product_info['specs']}")
    if product_info.get("price"):
        lines.append(f"- 가격대: {product_info['price']}")
    if product_info.get("target"):
        lines.append(f"- 타겟 고객층: {product_info['target']}")
    return "\n".join(lines) if lines else "(제품 정보 없음 — 후기 내용만으로 자연스럽게 작성)"


def build_authentic_prompt(review_text: str, product_info: dict) -> str:
    return f"""다음은 어떤 제품에 대한 고객 후기입니다. 이 후기를 '내돈내산'(직접 돈 주고 산) 느낌이 나는 글로 가공해주세요.

[원본 후기]
{review_text}

[제품 정보]
{_format_product_info(product_info)}

[가공 기준]
1. 광고나 협찬을 받은 듯한 느낌을 제거하고, 직접 구매해서 사용해본 사람의 말투로 바꿔주세요.
2. 장점만 나열하지 말고, 솔직한 단점이나 아쉬운 점도 함께 담아주세요.
3. 개인적인 경험과 감정(왜 사게 됐는지, 사용하면서 느낀 점 등)을 자연스럽게 추가해주세요.

가공된 후기 본문만 출력해주세요 (제목이나 다른 설명은 붙이지 마세요)."""


def build_blog_prompt(authentic_text: str, product_info: dict) -> str:
    return f"""다음은 '내돈내산' 느낌으로 가공된 후기 텍스트입니다. 이를 네이버 블로그에 올릴 글로 완성해주세요.

[가공된 후기]
{authentic_text}

[제품 정보]
{_format_product_info(product_info)}

[작성 기준]
- 블로그 톤에 맞게 정중하면서도 친근한 말투를 사용하세요.
- 본문은 다음 흐름을 따르세요: 도입(제품을 사게 된 이유) → 사용 경험(실제로 써본 느낌) → 장점(구체적인 사례) → 단점(솔직한 아쉬운 점) → 결론(누구에게 추천할지)

[출력 형식]
반드시 아래 형식 그대로 출력하세요.
[제목]
(여기에 제목)

[본문]
(여기에 본문)"""


def build_cafe_prompt(authentic_text: str, product_info: dict) -> str:
    return f"""다음은 '내돈내산' 느낌으로 가공된 후기 텍스트입니다. 이를 네이버 카페에 올릴 글로 완성해주세요.

[가공된 후기]
{authentic_text}

[제품 정보]
{_format_product_info(product_info)}

[작성 기준]
- 블로그보다 더 짧고 간결하며 캐주얼한 말투를 사용하세요.
- 이모지와 줄바꿈을 적절히 사용해 가독성을 높이세요.
- 글 마지막에 댓글을 유도하는 문구(예: 비슷한 고민 있으신 분 댓글로 물어보세요 등)를 포함하세요.

[출력 형식]
반드시 아래 형식 그대로 출력하세요.
[제목]
(여기에 제목)

[본문]
(여기에 본문)"""
