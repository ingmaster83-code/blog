#!/usr/bin/env python3
"""
generate_post.py - DeepSeek API로 Jekyll 블로그 포스트 자동 생성

Usage:
  # 단건 생성
  python generate_post.py --keyword "PDF 파일 합치기 무료" --kit pdf

  # 키워드 파일에서 N개 랜덤 생성
  python generate_post.py --batch 10

  # 특정 kit 키워드만 N개 생성
  python generate_post.py --batch 5 --kit pdf

  # 생성 후 GitHub 자동 push
  python generate_post.py --batch 10 --push
"""

import re
import json
import random
import argparse
import datetime
import subprocess
import unicodedata
from pathlib import Path
import requests

# ──── 설정 ────────────────────────────────────────────────────────────────────
SCRIPT_DIR    = Path(__file__).parent
POSTS_DIR     = SCRIPT_DIR / "_posts"
KEYWORDS_FILE = SCRIPT_DIR / "keywords.json"
API_KEY_PATH  = Path(r"C:\개인\개인 프로젝트\blogwriter_new\blogger_seo_bot\config\deepseek_api_key.txt")
BLOG_URL      = "https://blog.wooahouse.com"

KIT_INFO = {
    "pdf":    ("WooaPDF",    "https://pdfkit.wooahouse.com"),
    "이미지": ("WooaImage",  "https://imagekit.wooahouse.com"),
    "qr":     ("WooaQR",     "https://qrkit.wooahouse.com"),
    "텍스트": ("WooaText",   "https://textkit.wooahouse.com"),
    "색상":   ("WooaColor",  "https://colorkit.wooahouse.com"),
    "계산":   ("WooaCalc",   "https://calckit.wooahouse.com"),
    "ocr":    ("WooaOCR",    "https://wooaocr.wooahouse.com"),
    "오디오": ("WooaAudio",  "https://wooaaudio.wooahouse.com"),
    "동영상": ("WooaVideo",  "https://wooavideo.wooahouse.com"),
    "폰트":   ("FontKit",    "https://fontkit.wooahouse.com"),
    "개발":   ("WooaDev",    "https://wooadev.wooahouse.com"),
    "뷰어":   ("WooaViewer", "https://wooaviewer.wooahouse.com"),
    "시트":   ("WooaSheet",  "https://wooasheet.wooahouse.com"),
    "seo": ("WooaSEO", "https://wooaseo.wooahouse.com"),
    "맥": ("WooaMac", "https://mactools.wooahouse.com"),
    "pc": ("WooaPC", "https://pctools.wooahouse.com"),
    "vs": ("WooaVS", "https://vskit.wooahouse.com"),
    "양식": ("WooaForm", "https://wooaform.wooahouse.com"),
    "모의고사": ("WooaGosa", "https://wooagosa.wooahouse.com"),
    "약국": ("이약뭐야", "https://wooayak.wooahouse.com"),
    "병원": ("병원약국찾기", "https://hosppass.wooahouse.com"),
    "자격증": ("자격증일정", "https://wooagosapass.wooahouse.com"),
    "보조금": ("보조금정보", "https://wooabojopass.wooahouse.com"),
    "청약": ("청약정보", "https://wooaaptpass.wooahouse.com"),
    "오일장": ("전국5일장", "https://wooasijang.wooahouse.com"),
    "주차장": ("공영주차장", "https://wooaparking.wooahouse.com"),
    "도서관": ("전국도서관", "https://wooalib.wooahouse.com"),
    "캠핑장": ("전국캠핑장", "https://wooacamp.wooahouse.com"),
    "나들이": ("아이랑갈만한곳", "https://wooakids.wooahouse.com"),
    "폐기물": ("대형폐기물수수료", "https://wooatrash.wooahouse.com"),
    # ── 패밀리 사이트 확장분 ──
    "아파트": ("우아아파트", "https://wooaapt.wooahouse.com"),
    "자전거": ("우아자전거", "https://wooabike.wooahouse.com"),
    "버스": ("우아버스", "https://wooabus.wooahouse.com"),
    "단속카메라": ("우아카메라", "https://wooacamera.wooahouse.com"),
    "자동차": ("wooacar", "https://wooacar.wooahouse.com"),
    "증명서": ("WooaCert", "https://wooacert.wooahouse.com"),
    "전기차충전": ("우아차저", "https://wooacharge.wooahouse.com"),
    "스쿨존": ("우아스쿨존", "https://wooachild.wooahouse.com"),
    "평생교육": ("우아에듀", "https://wooaedu.wooahouse.com"),
    "농기계": ("우아팜", "https://wooafarm.wooahouse.com"),
    "축제": ("우아축제", "https://wooafest.wooahouse.com"),
    "낚시": ("우아낚시", "https://wooafish.wooahouse.com"),
    "칼로리": ("우아칼로리", "https://wooafood.wooahouse.com"),
    "프랜차이즈": ("우아프랜차이즈", "https://wooafranchise.wooahouse.com"),
    "가로수길": ("우아가로수길", "https://wooagaro.wooahouse.com"),
    "도시공원": ("우아그린", "https://wooagreen.wooahouse.com"),
    "헬스장": ("우아헬스장", "https://wooagym.wooahouse.com"),
    "학원": ("우아학원", "https://wooahagwon.wooahouse.com"),
    "향토유산": ("우아유산", "https://wooaheritage.wooahouse.com"),
    "급식카드": ("우아급식카드", "https://wooakidmeal.wooahouse.com"),
    "유치원": ("우아유치원", "https://wooakinder.wooahouse.com"),
    "생활정보": ("우아생활", "https://wooalife.wooahouse.com"),
    "학과": ("우아학과", "https://wooamajor.wooahouse.com"),
    "MBTI": ("우아MBTI", "https://wooambti.wooahouse.com"),
    "급식식단": ("우아급식", "https://wooameal.wooahouse.com"),
    "온누리상품권": ("우아온누리", "https://wooaonnuri.wooahouse.com"),
    "파크골프": ("우아파크골프", "https://wooaparkgolf.wooahouse.com"),
    "지역화폐": ("우아페이", "https://wooapay.wooahouse.com"),
    "반려동물여행": ("우아펫", "https://wooapet.wooahouse.com"),
    "착한가격업소": ("우아착한가격", "https://wooaprice.wooahouse.com"),
    "휴양림": ("우아휴양림", "https://wooarest.wooahouse.com"),
    "장학금": ("우아장학금", "https://wooascholarship.wooahouse.com"),
    "경로당": ("우아경로당", "https://wooasenior.wooahouse.com"),
    "해수욕장": ("우아스플래시", "https://wooasplash.wooahouse.com"),
    "체육시설": ("우아스포츠", "https://wooasports.wooahouse.com"),
    "휴게소": ("우아스탑", "https://wooastop.wooahouse.com"),
    "이색거리": ("우아거리", "https://wooastreet.wooahouse.com"),
    "사찰": ("우아사찰", "https://wooatemple.wooahouse.com"),
    "물때": ("우아물때", "https://wooatide.wooahouse.com"),
    "동네생활": ("우아동네", "https://wooatown.wooahouse.com"),
    "자연명소": ("우아트레일", "https://wooatrail.wooahouse.com"),
    "보호수": ("우아보호수", "https://wooatree.wooahouse.com"),
    "타자연습": ("우아타자", "https://wooatype.wooahouse.com"),
    "사주운세": ("우아운세", "https://wooaunse.wooahouse.com"),
    "동물병원": ("우아동물병원", "https://wooavet.wooahouse.com"),
    "전망대": ("우아뷰", "https://wooaview.wooahouse.com"),
    "복지관": ("우아복지관", "https://wooawelfare.wooahouse.com"),
    "와이파이": ("우아와이파이", "https://wooawifi.wooahouse.com"),
    "심리테스트": ("우아테스트", "https://wooatest.wooahouse.com"),
    # ── 신규 사이트 ──
    "만나이": ("우아나이", "https://wooaage.wooahouse.com"),
    "해수욕장이용객": ("우아해수욕장", "https://wooabeach.wooahouse.com"),
    "자원봉사": ("우아봉사", "https://wooabongsa.wooahouse.com"),
    "호흡타이머": ("우아호흡", "https://wooabreath.wooahouse.com"),
    "부동산보험브리핑": ("우아브리핑", "https://wooabrief.wooahouse.com"),
    "공인중개사": ("우아중개사", "https://wooabroker.wooahouse.com"),
    "신규분양": ("우아분양", "https://wooabunyang.wooahouse.com"),
    "병역지정업체": ("우아병역", "https://wooabyung.wooahouse.com"),
    "달력": ("우아달력", "https://wooacal.wooahouse.com"),
    "건설업체": ("우아건설", "https://wooaconstruct.wooahouse.com"),
    "기업정보": ("우아기업", "https://wooacorp.wooahouse.com"),
    "여행코스": ("우아여행코스", "https://wooacourse.wooahouse.com"),
    "교통사고다발지역": ("우아교통사고", "https://wooacrash.wooahouse.com"),
    "질병코드": ("우아질병", "https://wooadisease.wooahouse.com"),
    "미세먼지": ("우아미세먼지", "https://wooadust.wooahouse.com"),
    "식품제조업체": ("우아식품제조", "https://wooafoodmfg.wooahouse.com"),
    "장례식장": ("우아장례", "https://wooafuneral.wooahouse.com"),
    "공매": ("우아공매", "https://wooagongmae.wooahouse.com"),
    "공시가격": ("우아공시가", "https://wooagongsi.wooahouse.com"),
    "집단급식소": ("우아집단급식", "https://wooagroupmeal.wooahouse.com"),
    "건강기능식품": ("우아건기식", "https://wooagungi.wooahouse.com"),
    "경비율": ("우아경비율", "https://wooagyeongbi.wooahouse.com"),
    "경조사비": ("우아경조사", "https://wooagyeongjo.wooahouse.com"),
    "미용실": ("우아미용실", "https://wooahair.wooahouse.com"),
    "학군": ("우아학군", "https://wooahakgun.wooahouse.com"),
    "병원평가등급": ("우아병원등급", "https://wooahgrade.wooahouse.com"),
    "병원목록": ("우아병원", "https://wooahospital.wooahouse.com"),
    "일출일몰": ("우아일출", "https://wooailchul.wooahouse.com"),
    "LH임대": ("우아임대", "https://wooaimdae.wooahouse.com"),
    "인구통계": ("우아인구", "https://wooaingu.wooahouse.com"),
    "비급여진료비": ("우아진료비", "https://wooajinryo.wooahouse.com"),
    "고속도로주유소": ("우아주유소", "https://wooajuyuso.wooahouse.com"),
    "땅값": ("우아땅값", "https://wooaland.wooahouse.com"),
    "레저시설": ("우아레저", "https://wooaleisure.wooahouse.com"),
    "대출계산": ("우아대출", "https://wooaloan.wooahouse.com"),
    "복권판매점": ("우아복권", "https://wooalotto.wooahouse.com"),
    "도매시장": ("우아도매시장", "https://wooamarket.wooahouse.com"),
    "대표메뉴식당": ("우아메뉴", "https://wooamenu.wooahouse.com"),
    "지하철혼잡도": ("우아지하철", "https://wooametro.wooahouse.com"),
    "농어촌민박": ("우아민박", "https://wooaminbak.wooahouse.com"),
    "관공서민원": ("우아민원", "https://wooaminwon.wooahouse.com"),
    "월출월몰": ("우아달", "https://wooamoon.wooahouse.com"),
    "PC방": ("우아PC방", "https://wooapcbang.wooahouse.com"),
    "펫샵": ("우아펫케어", "https://wooapetcare.wooahouse.com"),
    "동물약국": ("우아동물약국", "https://wooapetmed.wooahouse.com"),
    "놀거리": ("우아놀거리", "https://wooaplay.wooahouse.com"),
    "우체국": ("우아우체국", "https://wooapost.wooahouse.com"),
    "자동차리콜": ("우아리콜", "https://wooarecall.wooahouse.com"),
    "안전센터": ("우아안전", "https://wooasafe.wooahouse.com"),
    "상비약편의점": ("우아상비약", "https://wooasangbi.wooahouse.com"),
    "상권분석": ("우아상권", "https://wooasanggwon.wooahouse.com"),
    "산후조리원": ("우아산후조리원", "https://wooasanhu.wooahouse.com"),
    "생활가게": ("우아가게", "https://wooashop.wooahouse.com"),
    "공연전시": ("우아전시공연", "https://wooashow.wooahouse.com"),
    "맛집식당": ("우아식당", "https://wooasikdang.wooahouse.com"),
    "겨울간식": ("우아간식", "https://wooasnack.wooahouse.com"),
    "전통주": ("우아전통주", "https://wooasool.wooahouse.com"),
    "밤하늘": ("우아별", "https://wooastar.wooahouse.com"),
    "숙박시설": ("우아숙박", "https://wooastay.wooahouse.com"),
    "숙소체크인": ("우아숙소", "https://wooasukso.wooahouse.com"),
    "수능통계": ("우아수능", "https://wooasuneung.wooahouse.com"),
    "세금계산": ("우아세금", "https://wooatax.wooahouse.com"),
    "해외여행정보": ("우아여행", "https://wooatrip.wooahouse.com"),
    "단위변환": ("우아단위", "https://wooaunit.wooahouse.com"),
    "대학경쟁률": ("우아대학", "https://wooauniv.wooahouse.com"),
    "빌라실거래가": ("우아빌라", "https://wooavilla.wooahouse.com"),
    "과거날씨": ("우아날씨기록", "https://wooaweather.wooahouse.com"),
    "자동차연비": ("우아연비", "https://wooayeonbi.wooahouse.com"),
    "연봉": ("우아연봉", "https://wooayeonbong.wooahouse.com"),
    "청년정책": ("우아청년정책", "https://wooayouth.wooahouse.com"),
    "공중화장실": ("우아화장실", "https://wootoilet.wooahouse.com"),
    "링크모음": ("WooaHouse", "https://wooahouse.com"),
}

# 프롬프트 스타일 10가지 변주 (매번 랜덤 선택 → 글 구성이 달라짐)
PROMPT_STYLES = [
    "초보자도 쉽게 따라할 수 있는 친절한 단계별 가이드 스타일",
    "실무자를 위한 핵심만 담은 간결한 실용 정보 스타일",
    "문제 상황 → 원인 → 해결책 순으로 전개하는 문제 해결 스타일",
    "실제 사용해본 것처럼 자연스럽게 쓴 경험 공유 스타일",
    "자주 겪는 실수와 해결법을 중심으로 한 노하우 공유 스타일",
    "장단점을 솔직하게 짚어주는 균형 잡힌 리뷰 스타일",
    "시간 절약과 업무 효율에 초점을 맞춘 생산성 팁 스타일",
    "직장인·학생의 일상 속 실제 활용 시나리오 중심 스타일",
    "왜 이 방법이 최선인지 논리적으로 설명하는 설득형 스타일",
    "비교 분석을 통해 이 도구의 강점을 드러내는 비교 스타일",
]

# ──── 유틸 ────────────────────────────────────────────────────────────────────

def get_api_key() -> str:
    return API_KEY_PATH.read_text(encoding="utf-8").strip()

def slugify(text: str) -> str:
    """한글 포함 문자열을 Jekyll URL-safe slug로 변환"""
    # 한글은 그대로 유지, 특수문자 제거, 공백→하이픈
    text = re.sub(r'[^\w\s가-힣]', '', text)
    text = re.sub(r'\s+', '-', text.strip())
    return text[:60].strip('-')

def today_str() -> str:
    return datetime.date.today().isoformat()

# ──── 글 생성 ────────────────────────────────────────────────────────────────

def generate_post(keyword: str, kit: str) -> dict:
    """DeepSeek API로 포스트 생성. title/desc/tags/body 딕셔너리 반환."""
    api_key = get_api_key()
    kit_name, kit_url = KIT_INFO.get(kit, ("WooaHouse", "https://wooahouse.com"))
    style = random.choice(PROMPT_STYLES)

    # 글 구조도 랜덤으로 약간씩 변주
    structures = [
        "① 도입(공감) ② 도구 소개 + URL ③ 주요 기능 ④ 활용 팁 ⑤ 마무리 + URL",
        "① 도입(문제 제시) ② 해결책으로 도구 소개 + URL ③ 사용법 단계별 ④ 주의사항 ⑤ 마무리 + URL",
        "① 도입(시나리오) ② 도구 첫 소개 + URL ③ 기능 상세 ④ 실제 사용 후기 ⑤ 마무리 + URL",
    ]
    structure = random.choice(structures)

    prompt = f"""당신은 SEO에 최적화된 한국어 블로그 글을 작성하는 전문 작가입니다.

[이번 글 정보]
▶ 타겟 키워드: {keyword}
▶ 소개할 도구: {kit_name} ({kit_url})
▶ 작성 스타일: {style}
▶ 글 구조: {structure}

[작성 조건]
■ 제목
  - 타겟 키워드를 제목 앞쪽에 포함
  - 30~60자, 검색 클릭을 유도하는 자연스러운 제목
  - 이모지·특수기호 사용 금지

■ 본문 (마크다운 형식, 1200~1800자)
  - 본문 최상단에 # (샾 1개) 제목을 절대 쓰지 마세요. 제목은 이미 [TITLE]에 별도로 있으므로 본문은 ## 소제목부터 시작합니다.
  - ## 소제목으로 섹션 구분 (## 이상만 사용, # 단독 사용 금지)
  - URL은 위 구조의 ②번과 ⑤번 위치에 각 1회씩, 총 2회 포함
  - URL은 반드시 마크다운 링크로 작성: [도구명 바로가기](URL) 형식, URL 단독 줄 금지
  - URL 형식: 텍스트 앞뒤에 공백 없이 그대로 입력 (링크 태그 불필요)
  - 과장 극찬 금지, 단점 1개 자연스럽게 언급 가능
  - 실제 사용하는 사람 관점에서 자연스럽게 작성

■ 메타 설명 (120~160자)
  - 타겟 키워드 포함, 클릭을 유도하는 문장

■ 태그 (5~8개, 쉼표 구분)
  - 타겟 키워드와 연관된 검색어

■ 출력 형식 (반드시 아래 형식만 사용)
[TITLE]제목[/TITLE]
[DESC]메타 설명[/DESC]
[TAGS]태그1,태그2,태그3[/TAGS]
[BODY]
마크다운 본문 내용
[/BODY]"""

    resp = requests.post(
        "https://api.deepseek.com/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 3000,
            "temperature": 0.9,
        },
        timeout=90,
    )
    resp.raise_for_status()
    raw = resp.json()["choices"][0]["message"]["content"]

    title_m = re.search(r"\[TITLE\](.*?)\[/TITLE\]", raw, re.DOTALL)
    desc_m  = re.search(r"\[DESC\](.*?)\[/DESC\]",   raw, re.DOTALL)
    tags_m  = re.search(r"\[TAGS\](.*?)\[/TAGS\]",   raw, re.DOTALL)
    body_m  = re.search(r"\[BODY\](.*?)\[/BODY\]",   raw, re.DOTALL)

    if not all([title_m, desc_m, tags_m, body_m]):
        raise ValueError(f"응답 파싱 실패. 앞 300자:\n{raw[:300]}")

    return {
        "title": title_m.group(1).strip(),
        "desc":  desc_m.group(1).strip(),
        "tags":  tags_m.group(1).strip(),
        "body":  body_m.group(1).strip(),
    }

# ──── 저장 ────────────────────────────────────────────────────────────────────

def save_post(data: dict, keyword: str, kit: str) -> Path:
    today = today_str()
    slug  = slugify(data["title"]) or slugify(keyword)
    filename = f"{today}-{slug}.md"
    filepath = POSTS_DIR / filename

    # 중복 파일명 처리
    counter = 1
    while filepath.exists():
        filepath = POSTS_DIR / f"{today}-{slug}-{counter}.md"
        counter += 1

    tags_list = [t.strip() for t in data["tags"].split(",") if t.strip()]
    tags_yaml = "\n".join(f'  - "{t}"' for t in tags_list)

    title_safe = data["title"].replace('"', "'")
    desc_safe  = data["desc"].replace('"', "'")

    front_matter = f"""---
layout: post
title: "{title_safe}"
date: {today}
description: "{desc_safe}"
categories:
  - "{kit}"
tags:
{tags_yaml}
kit: "{kit}"
---

"""
    filepath.write_text(front_matter + data["body"], encoding="utf-8")
    print(f"  [저장] {filepath.name}")
    return filepath

# ──── Git Push ────────────────────────────────────────────────────────────────

def git_push(count: int):
    msg = f"Add {count} blog post(s) {today_str()}"
    repo = str(SCRIPT_DIR)
    subprocess.run(["git", "-C", repo, "add", "_posts/"], check=True)
    subprocess.run(["git", "-C", repo, "commit", "-m", msg], check=True)
    subprocess.run(["git", "-C", repo, "push"], check=True)
    print(f"\n[push 완료] {msg}")

# ──── Main ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="DeepSeek 블로그 포스트 자동 생성기")
    parser.add_argument("--keyword", type=str,  help="단건 생성할 키워드")
    parser.add_argument("--kit",     type=str,  default="pdf",
                        choices=list(KIT_INFO.keys()), help="Kit 종류 (기본: pdf)")
    parser.add_argument("--batch",   type=int,  help="키워드 파일에서 N개 생성")
    parser.add_argument("--push",    action="store_true", help="생성 후 git push")
    args = parser.parse_args()

    generated = 0

    if args.keyword:
        print(f"\n[생성중] '{args.keyword}' ...")
        data = generate_post(args.keyword, args.kit)
        save_post(data, args.keyword, args.kit)
        generated = 1

    elif args.batch:
        with open(KEYWORDS_FILE, encoding="utf-8") as f:
            all_keywords: list = json.load(f)

        # kit 필터
        if args.kit:
            pool = [k for k in all_keywords if k.get("kit") == args.kit]
        else:
            pool = all_keywords

        # 이미 생성된 키워드는 제외 (keywords.json의 "done" 필드)
        pending = [k for k in pool if not k.get("done")]
        if not pending:
            print("모든 키워드가 이미 생성되었습니다.")
            return

        selected = random.sample(pending, min(args.batch, len(pending)))
        print(f"\n{len(selected)}개 포스트 생성 시작...\n")

        for item in selected:
            kw  = item["keyword"]
            kit = item.get("kit", args.kit)
            print(f"  → {kw} ({kit})")
            try:
                data = generate_post(kw, kit)
                save_post(data, kw, kit)
                # 생성 완료 표시
                item["done"] = True
                generated += 1
            except Exception as e:
                print(f"  [실패] {e}")

        # done 상태 저장
        with open(KEYWORDS_FILE, "w", encoding="utf-8") as f:
            json.dump(all_keywords, f, ensure_ascii=False, indent=2)

        print(f"\n{generated}개 완료")

    else:
        parser.print_help()
        return

    if args.push and generated > 0:
        git_push(generated)


if __name__ == "__main__":
    main()
