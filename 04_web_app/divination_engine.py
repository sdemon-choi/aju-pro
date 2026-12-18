"""타로점 · 주역 64괘 · 기문둔갑(시가전반 9궁) · 대육임(월장가시 사과삼전) · 심리테스트 3종 통합 엔진.

- 외부 C++ 의존성 없이 100% 순수 Python + 우리 01_engine(24절기·60갑자·중기) 기반으로 동작합니다.
- 모든 풀이는 tone-softening-rules.md 기준(부드러운 존댓말, 경향 표현, 부정 뒤 대처법)을 따릅니다.
"""

from __future__ import annotations

import datetime
import random
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
ENGINE_DIR = ROOT_DIR / "01_engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from python_src.calendar_calc import solor_to_so24, sydtoso24yd
from python_src.data import GAN, GAN_KR, JI, JI_KR


# ===========================================================================
# 1. 타로점 (표준 라이더-웨이트 메이저 아르카나 22장 · 정/역방향)
# ===========================================================================
TAROT_MAJOR_22: list[dict[str, Any]] = [
    {"id": 0, "num": "0", "name": "바보", "en": "The Fool", "symbol": "🃏", "keywords": ["새 출발", "자유", "호기심"],
     "up": "예측하지 못한 새로운 기회가 가볍게 열리는 흐름이에요. 지나친 계산보다 호기심을 믿고 첫걸음을 내디뎌 보세요.",
     "rev": "조급하게 뛰어들면 작은 변수를 놓치기 쉬운 시기예요. 출발하기 전에 핵심 조건 2가지만 먼저 점검해 보세요.",
     "advice": "완벽한 준비를 기다리기보다 작게 시도해 보며 감각을 익혀 보세요."},
    {"id": 1, "num": "I", "name": "마법사", "en": "The Magician", "symbol": "🪄", "keywords": ["실행력", "창의성", "주도권"],
     "up": "필요한 자원과 능력이 이미 당신 손안에 모여 있는 흐름이에요. 망설이던 계획을 실행으로 옮길수록 성과가 빨라집니다.",
     "rev": "아이디어는 많지만 집중이 흩어지기 쉬운 상태예요. 지금 당장 가장 중요한 한 가지에만 에너지를 모아 보세요.",
     "advice": "머릿속 구상을 오늘 바로 눈에 보이는 1단계 행동으로 옮겨 보세요."},
    {"id": 2, "num": "II", "name": "여사제", "en": "The High Priestess", "symbol": "🌙", "keywords": ["직관", "통찰", "차분함"],
     "up": "겉으로 드러난 말보다 내면의 직관이 더 정확한 답을 알려주는 시기예요. 서두르지 않고 관찰할수록 핵심이 보입니다.",
     "rev": "생각이 너무 많아져 스스로 확신을 흔들기 쉬운 흐름이에요. 주변 소음을 잠시 줄이고 차분히 마음을 정리해 보세요.",
     "advice": "중요한 결정은 하루 정도 여유를 두고 마음이 가장 편안한 쪽을 선택하세요."},
    {"id": 3, "num": "III", "name": "여황제", "en": "The Empress", "symbol": "👑", "keywords": ["풍요", "돌봄", "결실"],
     "up": "따뜻한 배려와 꾸준한 정성이 넉넉한 결실로 돌아오는 흐름이에요. 인간관계와 생활 모두 편안한 안정감을 얻기 좋습니다.",
     "rev": "다른 사람을 챙기느라 정작 나의 에너지가 소진되기 쉬운 시기예요. 오늘은 나 자신을 위한 휴식 시간을 먼저 확보하세요.",
     "advice": "주변과 따뜻하게 나누되, 나의 컨디션과 여유를 최우선으로 챙기세요."},
    {"id": 4, "num": "IV", "name": "황제", "en": "The Emperor", "symbol": "🏛️", "keywords": ["원칙", "책임", "안정"],
     "up": "분명한 기준과 체계적인 계획이 큰 신뢰와 성과로 이어지는 흐름이에요. 중심을 단단히 잡을수록 주변이 자연스럽게 따릅니다.",
     "rev": "완벽하게 통제하려다 오히려 마음이 경직되기 쉬운 시기예요. 작은 부분은 유연하게 맡기고 큰 원칙만 지켜 보세요.",
     "advice": "감정보다 명확한 기준과 일정표를 세워 차근차근 추진해 보세요."},
    {"id": 5, "num": "V", "name": "교황", "en": "The Hierophant", "symbol": "📜", "keywords": ["배움", "조언", "신뢰"],
     "up": "경험 많은 멘토나 검증된 방식에서 큰 해답을 얻기 좋은 흐름이에요. 기본에 충실할수록 흔들림 없는 결과를 만듭니다.",
     "rev": "익숙한 관성에만 머물면 새로운 기회를 놓치기 쉬운 시기예요. 기존의 틀을 존중하되 작은 개선점을 열어 두세요.",
     "advice": "혼자 고민하기보다 신뢰할 수 있는 선배나 전문가의 조언을 구해 보세요."},
    {"id": 6, "num": "VI", "name": "연인", "en": "The Lovers", "symbol": "💞", "keywords": ["조화", "선택", "진심"],
     "up": "서로의 마음이 자연스럽게 맞닿고 기분 좋은 협력이 이루어지는 흐름이에요. 진심이 담긴 선택이 좋은 인연으로 이어집니다.",
     "rev": "마음의 기준이 흔들려 결정이 미뤄지기 쉬운 시기예요. 눈치보다 내가 진짜 원하는 가치 1가지를 분명히 적어 보세요.",
     "advice": "솔직한 대화가 오해를 풀고 관계를 한 단계 깊어지게 만드는 열쇠예요."},
    {"id": 7, "num": "VII", "name": "전차", "en": "The Chariot", "symbol": "🐎", "keywords": ["돌파", "승리", "추진력"],
     "up": "강한 의지와 집중력으로 장애물을 돌파하며 목표에 빠르게 다가가는 흐름이에요. 자신감을 갖고 속도를 높여도 좋습니다.",
     "rev": "욕심이 앞서 방향이 흔들리거나 체력이 쉽게 소모될 수 있어요. 속도를 잠시 조절해 방향부터 다시 맞춰 보세요.",
     "advice": "목표를 하나에 고정하고, 방해 요소를 치운 뒤 과감하게 밀고 나가세요."},
    {"id": 8, "num": "VIII", "name": "힘", "en": "Strength", "symbol": "🦁", "keywords": ["내면의 힘", "인내", "부드러운 통제"],
     "up": "강하게 밀어붙이기보다 부드러운 여유와 끈기로 상황을 내 편으로 만드는 흐름이에요. 차분한 태도가 가장 큰 무기입니다.",
     "rev": "스스로를 과소평가하거나 작은 일에 예민해지기 쉬운 시기예요. 지금까지 잘 버텨온 나를 먼저 인정하고 숨을 고르세요.",
     "advice": "목소리를 높이기보다 부드럽고 일관된 태도로 상대를 설득해 보세요."},
    {"id": 9, "num": "IX", "name": "은둔자", "en": "The Hermit", "symbol": "🕯️", "keywords": ["성찰", "집중", "깊이"],
     "up": "잠시 속도를 늦추고 나만의 시간을 가질수록 진짜 해답이 또렷해지는 흐름이에요. 조용한 집중이 큰 내공으로 쌓입니다.",
     "rev": "혼자만의 생각에 지나치게 갇혀 답답함을 느끼기 쉬운 시기예요. 가까운 사람과 가볍게 산책하며 환기해 보세요.",
     "advice": "외부 일정보다 나만의 정리 시간을 30분만 확보해 생각을 정돈해 보세요."},
    {"id": 10, "num": "X", "name": "운명의 수레바퀴", "en": "Wheel of Fortune", "symbol": "🎡", "keywords": ["전환점", "타이밍", "기회"],
     "up": "흐름이 자연스럽게 좋은 방향으로 돌아서는 기분 좋은 전환기예요. 예상치 못한 연락이나 제안에 열린 마음을 가져 보세요.",
     "rev": "계획보다 일정이 조금 지연되며 답답함을 느낄 수 있는 시기예요. 억지로 바꾸려 하기보다 흐름이 풀릴 때까지 기반을 다지세요.",
     "advice": "변화를 두려워하지 말고 다가오는 새로운 흐름에 유연하게 올라타세요."},
    {"id": 11, "num": "XI", "name": "정의", "en": "Justice", "symbol": "⚖️", "keywords": ["균형", "공정", "명확함"],
     "up": "뿌린 만큼 정직하게 돌아오고, 객관적인 판단이 빛을 발하는 흐름이에요. 계약이나 약속을 투명하게 정리하기 좋은 시기입니다.",
     "rev": "감정에 치우치거나 한쪽 입장에만 기울어 판단이 흐려질 수 있어요. 사실과 감정을 종이에 나누어 적어 보면 균형이 돌아옵니다.",
     "advice": "중요한 약속과 조건은 구두로 넘기지 말고 명확하게 문서로 정리하세요."},
    {"id": 12, "num": "XII", "name": "매달린 사람", "en": "The Hanged Man", "symbol": "🙃", "keywords": ["관점 전환", "기다림", "재정비"],
     "up": "지금의 멈춤은 손해가 아니라 더 나은 시야를 얻기 위한 값진 준비 시간이에요. 반대로 생각해 보면 의외의 해법이 보입니다.",
     "rev": "변화 없는 상황에 지쳐 답답함이 커질 수 있는 시기예요. 당장 바꿀 수 있는 작은 습관 1가지부터 먼저 움직여 보세요.",
     "advice": "억지로 결론을 내리기보다 한 걸음 물러서서 새로운 각도로 바라보세요."},
    {"id": 13, "num": "XIII", "name": "죽음 (변화)", "en": "Death", "symbol": "🦋", "keywords": ["정리", "새 국면", "재탄생"],
     "up": "낡은 습관이나 끝난 인연을 깔끔히 정리할수록 훨씬 가벼운 새 출발이 열리는 흐름이에요. 비워낼수록 좋은 것이 채워집니다.",
     "rev": "이미 지난 일에 미련이 남아 다음 단계로 넘어가기 주저되는 시기예요. 작은 물건이나 일정 정리부터 시작해 마음을 가볍게 하세요.",
     "advice": "더 이상 맞지 않는 오래된 패턴 하나를 과감히 내려놓아 보세요."},
    {"id": 14, "num": "XIV", "name": "절제", "en": "Temperance", "symbol": "🕊️", "keywords": ["조화", "회복", "중용"],
     "up": "서로 다른 의견이나 바쁜 일상이 부드럽게 균형을 찾아가는 평온한 흐름이에요. 무리 없는 꾸준함이 가장 큰 복을 부릅니다.",
     "rev": "일과 휴식의 리듬이 깨져 피로가 쌓이기 쉬운 시기예요. 극단적인 선택을 피하고 식사·수면 리듬부터 차분히 되돌리세요.",
     "advice": "한 번에 다 해내려 하지 말고, 일정한 호흡으로 균형을 유지하세요."},
    {"id": 15, "num": "XV", "name": "악마 (유혹)", "en": "The Devil", "symbol": "⛓️", "keywords": ["집착 경계", "욕망", "자유 회복"],
     "up": "강렬한 끌림이나 빠른 이익에 마음이 흔들리기 쉬운 흐름이에요. 달콤한 제안일수록 조건을 한 번 더 살펴보면 안전합니다.",
     "rev": "나를 묶고 있던 습관이나 부담스러운 관계에서 벗어날 실마리가 보이는 시기예요. 작은 경계선을 세울수록 마음이 편안해집니다.",
     "advice": "충동적인 소비나 즉흥 약속은 하루만 미뤄두고 다시 판단해 보세요."},
    {"id": 16, "num": "XVI", "name": "탑", "en": "The Tower", "symbol": "⚡", "keywords": ["돌파", "각성", "재건"],
     "up": "오래 미뤄둔 문제가 한 번에 드러나며 오히려 속이 시원하게 정리되는 전환기예요. 불편한 진실을 마주할수록 새 판이 빨리 깔립니다.",
     "rev": "작은 균열을 미리 발견해 큰 변화를 부드럽게 줄일 수 있는 시기예요. 불안한 지점을 미리 점검해 두면 충분히 안정적으로 넘깁니다.",
     "advice": "예상치 못한 변화가 와도 당황하지 말고 핵심부터 차분히 다시 세우세요."},
    {"id": 17, "num": "XVII", "name": "별", "en": "The Star", "symbol": "⭐", "keywords": ["희망", "치유", "영감"],
     "up": "마음의 구름이 걷히고 맑은 영감과 기분 좋은 희망이 찾아오는 흐름이에요. 진정성 있게 나아가면 주변의 응원도 자연히 따릅니다.",
     "rev": "기대가 잠시 지쳐 자신감이 낮아질 수 있는 시기예요. 먼 목표보다 오늘 내가 잘해낸 작은 성과 1가지를 먼저 칭찬해 주세요.",
     "advice": "나만의 이상과 방향을 믿고 꾸준히 한 걸음씩 이어가세요."},
    {"id": 18, "num": "XVIII", "name": "달", "en": "The Moon", "symbol": "🌕", "keywords": ["감수성", "신중함", "확인"],
     "up": "정보가 아직 다 드러나지 않아 막연한 걱정이 커지기 쉬운 흐름이에요. 추측으로 결론 내리지 말고 사실부터 확인하면 마음이 놓입니다.",
     "rev": "흐릿하던 오해가 서서히 풀리고 진실이 밝아지는 시기예요. 솔직한 질문 한 마디가 불필요한 불안을 깔끔히 없애 줍니다.",
     "advice": "밤늦게 고민을 키우기보다 밝은 낮에 사실관계를 차분히 확인하세요."},
    {"id": 19, "num": "XIX", "name": "태양", "en": "The Sun", "symbol": "☀️", "keywords": ["성공", "활력", "기쁨"],
     "up": "밝은 에너지와 명확한 성과가 환하게 드러나는 매우 긍정적인 흐름이에요. 자신감을 갖고 표현할수록 좋은 기회가 열립니다.",
     "rev": "성과가 조금 늦게 드러나거나 사소한 피로로 기쁨을 놓치기 쉬운 시기예요. 완벽주의를 내려놓고 지금의 성취를 즐겨 보세요.",
     "advice": "밝고 당당한 태도로 주변과 기쁨을 나누면 운기가 더 크게 살아납니다."},
    {"id": 20, "num": "XX", "name": "심판", "en": "Judgement", "symbol": "🎺", "keywords": ["부름", "도약", "결실"],
     "up": "그동안 쌓아온 노력이 평가받으며 한 단계 도약하는 중요한 결정의 시기예요. 과거의 경험을 자산 삼아 당당히 다음 장으로 넘어가세요.",
     "rev": "지나간 아쉬움에 스스로를 너무 엄격하게 평가하기 쉬운 흐름이에요. 실수는 배움으로 정리하고 현재의 가능성에 집중하세요.",
     "advice": "미뤄두었던 중요한 결단을 내리고 새로운 시작을 선언해 보세요."},
    {"id": 21, "num": "XXI", "name": "세계", "en": "The World", "symbol": "🌍", "keywords": ["완성", "조화", "확장"],
     "up": "하나의 큰 여정이 아름답게 마무리되고 더 넓은 무대로 나아가는 완성의 흐름이에요. 성취감을 충분히 누린 뒤 다음 목표를 그려 보세요.",
     "rev": "마무리 단계에서 마지막 10%가 살짝 남아 있는 상태예요. 서둘러 끝내기보다 디테일을 꼼꼼히 챙기면 완벽하게 완성됩니다.",
     "advice": "지금까지 이룬 성과를 정리하고 더 넓은 시야로 다음 단계를 준비하세요."},
]


def draw_tarot(
    spread: str = "one",
    question: str = "",
    selected_indices: list[int] | None = None,
    deck_seed: int | None = None,
) -> dict[str, Any]:
    """타로 카드 뽑기 (one: 오늘의 1장, three: 과거·현재·미래, love: 연애·관계 3장).

    deck_seed를 기준으로 22장 덱과 각 자리의 정/역방향을 먼저 섞어 고정한 뒤,
    사용자가 선택한 슬롯(selected_indices) 위치의 카드를 그대로 뒤집어 배정합니다.
    """
    spread_defs = {
        "one": ("오늘의 원카드", ["오늘의 핵심 메시지"]),
        "three": ("과거 · 현재 · 미래 3카드", ["과거 (배경)", "현재 (핵심 흐름)", "미래 (다가올 방향)"]),
        "love": ("연애 · 관계 3카드", ["나의 마음", "상대의 마음", "관계의 흐름"]),
    }
    spread_title, positions = spread_defs.get(spread, spread_defs["one"])
    clean_q = question.strip()

    seed = int(deck_seed) if deck_seed is not None else random.SystemRandom().randint(1, 2_147_483_647)
    rng = random.Random(seed)
    shuffled_deck = list(TAROT_MAJOR_22)
    rng.shuffle(shuffled_deck)
    slot_reversed = [rng.random() < 0.32 for _ in range(len(shuffled_deck))]

    chosen_slots: list[int] = []
    if selected_indices:
        for raw_idx in selected_indices:
            slot_idx = int(raw_idx) % len(shuffled_deck)
            if slot_idx not in chosen_slots:
                chosen_slots.append(slot_idx)
            if len(chosen_slots) == len(positions):
                break
    for fallback_idx in range(len(shuffled_deck)):
        if len(chosen_slots) >= len(positions):
            break
        if fallback_idx not in chosen_slots:
            chosen_slots.append(fallback_idx)

    cards_out = []
    for pos, slot_idx in zip(positions, chosen_slots):
        card = shuffled_deck[slot_idx]
        is_reversed = slot_reversed[slot_idx]
        chosen_slot = slot_idx + 1
        meaning_base = card["rev"] if is_reversed else card["up"]
        q_link = f"'{clean_q}'에 대한 흐름으로 보면, {meaning_base}" if clean_q else meaning_base
        cards_out.append({
            "position": pos,
            "chosen_slot": chosen_slot,
            "id": card["id"],
            "num": card["num"],
            "name": card["name"],
            "en": card["en"],
            "symbol": card["symbol"],
            "orientation": "역방향" if is_reversed else "정방향",
            "is_reversed": is_reversed,
            "keywords": card["keywords"],
            "meaning": q_link,
            "advice": card["advice"],
        })

    card_labels = ", ".join(f"{c['name']}({c['orientation']})" for c in cards_out)
    q_prefix = f"질문하신 '{clean_q}'에 대해 " if clean_q else ""
    summary = (
        f"{q_prefix}직접 선택하신 카드는 {card_labels}입니다. "
        f"지금 흐름의 핵심 키워드는 '{cards_out[-1]['keywords'][0]}'이며, {cards_out[-1]['advice']}"
    )
    return {
        "spread": spread,
        "spread_title": spread_title,
        "question": clean_q or "지금 나에게 가장 필요한 조언",
        "deck_seed": seed,
        "cards": cards_out,
        "summary": summary,
    }


# ===========================================================================
# 2. 주역점 64괘 (6비트 이진코드: 아래 초효→위 상효, 1=양효, 0=음효)
# ===========================================================================
TRIGRAMS = {
    "111": ("건(乾)", "하늘", "☰"),
    "011": ("태(兌)", "연못", "☱"),
    "101": ("리(離)", "불", "☲"),
    "001": ("진(震)", "우레", "☳"),
    "110": ("손(巽)", "바람", "☴"),
    "010": ("감(坎)", "물", "☵"),
    "100": ("간(艮)", "산", "☶"),
    "000": ("곤(坤)", "땅", "☷"),
}

# (하괘3비트 + 상괘3비트) -> (번호, 한글명, 한자, 길흉등급, 핵심 풀이, 행동 조언)
ICHING_64: dict[str, tuple[int, str, str, str, str, str]] = {
    "111111": (1, "중천건", "重天乾", "대길", "강한 추진력과 리더십이 크게 뻗어 나가는 시기예요. 바른 뜻을 세우고 꾸준히 밀고 나가면 큰 성취를 얻습니다.", "자만만 경계하고 핵심 목표에 집중해 당당히 추진하세요."),
    "000000": (2, "중지곤", "重地坤", "길", "부드러운 포용력과 성실한 뒷받침이 복을 부르는 흐름이에요. 앞서기보다 주변과 협력할수록 실속이 커집니다.", "서두르지 말고 차분히 기반을 다지며 좋은 동료와 보조를 맞추세요."),
    "001010": (3, "수뢰둔", "水雷屯", "주의", "새싹이 땅을 뚫고 나오는 것처럼 초반에는 다소 더디고 변수가 생기기 쉬워요. 서두르면 힘이 빠지니 조력자를 구하세요.", "한 번에 해결하려 하지 말고 단계별로 계획을 나누어 진행하세요."),
    "010100": (4, "산수몽", "山水蒙", "평", "아직 안개가 걷히기 전이라 방향을 배우고 익히는 준비기예요. 열린 마음으로 조언을 들으면 빠르게 길이 열립니다.", "섣부른 독단보다 경험자의 조언과 자료 확인을 먼저 챙기세요."),
    "111010": (5, "수천수", "水天需", "길", "때가 무르익기를 기다리며 힘을 비축하는 지혜로운 시기예요. 조급함만 내려놓으면 원하는 기회가 자연스럽게 찾아옵니다.", "컨디션과 실력을 다지며 좋은 타이밍이 올 때까지 여유를 지키세요."),
    "010111": (6, "천수송", "天水訟", "주의", "의견 대립이나 오해가 생기기 쉬운 흐름이에요. 끝까지 이기려 들면 소모가 크니 중간에서 지혜롭게 타협하는 편이 유리합니다.", "중요한 약속은 문서로 남기고 감정적인 언쟁은 한 템포 피하세요."),
    "010000": (7, "지수사", "地水師", "평", "분명한 원칙과 조직적인 실행이 필요한 시기예요. 혼자 애쓰기보다 역할을 명확히 나누면 어려운 과제도 해낼 수 있습니다.", "우선순위와 역할 분담을 분명히 정한 뒤 실행에 옮기세요."),
    "000010": (8, "수지비", "水地比", "길", "마음이 통하는 사람들과 친밀하게 협력하며 시너지가 커지는 흐름이에요. 먼저 다가갈수록 좋은 인연이 붙습니다.", "신뢰할 수 있는 동료나 지인에게 먼저 안부를 전하고 협업해 보세요."),
    "111110": (9, "풍천소축", "風天小畜", "평", "큰 도약 직전에 작은 것부터 차곡차곡 쌓아가는 시기예요. 눈앞의 작은 성취를 소중히 챙기면 곧 큰 흐름으로 이어집니다.", "무리한 확장보다 지금 가진 자원과 일상의 디테일을 정돈하세요."),
    "011111": (10, "천택리", "天澤履", "길", "조심스럽고 예의 바른 태도로 나아가면 까다로운 상황도 무사히 넘는 흐름이에요. 원칙을 지킬수록 신뢰가 쌓입니다.", "말과 행동에 예의를 갖추고 절차를 꼼꼼히 챙기며 진행하세요."),
    "111000": (11, "지천태", "地天泰", "대길", "위와 아래의 기운이 막힘없이 통하며 일이 순조롭게 풀리는 매우 좋은 시기예요. 계획하던 일을 적극 펼치기 좋습니다.", "좋은 흐름일수록 주변과 성과를 나누고 다음 단계까지 미리 준비하세요."),
    "000111": (12, "천지비", "天地否", "주의", "소통이 잠시 막히고 답답함을 느끼기 쉬운 흐름이에요. 억지로 밀어붙이기보다 내실을 다지며 때를 기다리는 편이 현명합니다.", "큰 결정이나 투자는 잠시 미루고 내부 점검과 휴식에 집중하세요."),
    "101111": (13, "천화동인", "天火同人", "대길", "뜻이 같은 사람들과 힘을 합쳐 큰 성과를 내기 좋은 흐름이에요. 열린 태도로 소통할수록 귀인이 자연스럽게 모입니다.", "혼자 고민하지 말고 뜻을 나눌 수 있는 모임이나 팀과 함께 움직이세요."),
    "111101": (14, "화천대유", "火天大有", "대길", "노력이 풍성한 결실과 명예로 크게 돌아오는 복된 시기예요. 넉넉한 마음으로 베풀수록 운기가 오래 유지됩니다.", "얻은 성과를 겸손하게 관리하고 주변에 감사를 표현해 보세요."),
    "100000": (15, "지산겸", "地山謙", "대길", "겸손하고 낮은 자세가 오히려 큰 존경과 행운을 부르는 흐름이에요. 실력을 과시하지 않아도 자연스럽게 인정받습니다.", "공을 주변에 돌리고 차분하게 실속을 챙기는 태도를 유지하세요."),
    "000001": (16, "뇌지예", "雷地豫", "길", "활기차고 기분 좋은 에너지가 살아나며 미리 준비한 일이 순탄하게 풀리는 시기예요. 긍정적인 분위기가 기회를 부릅니다.", "즐거운 흐름에 취해 방심하지 말고 다음 일정까지 미리 챙겨 두세요."),
    "001011": (17, "택뢰수", "澤雷隨", "길", "고집을 내려놓고 시대의 흐름과 주변의 좋은 의견을 유연하게 따를수록 일이 잘 풀리는 시기예요.", "고정관념을 잠시 내려놓고 변화하는 환경에 부드럽게 맞춰 보세요."),
    "110100": (18, "산풍고", "山風蠱", "주의", "오래 묵은 문제나 미뤄둔 숙제를 정비해야 새 출발이 열리는 시기예요. 불편하더라도 지금 고쳐 두면 뒤가 훨씬 편해집니다.", "미뤄둔 서류·건강·관계를 오늘 하나씩 깔끔하게 정리해 보세요."),
    "011000": (19, "지택림", "地澤臨", "대길", "좋은 운기가 가까이 다가오며 영향력이 커지는 성장의 흐름이에요. 적극적으로 앞장설수록 성과가 뚜렷해집니다.", "기회가 왔을 때 망설이지 말고 따뜻하고 책임감 있게 이끌어 보세요."),
    "000110": (20, "풍지관", "風地觀", "평", "직접 움직이기보다 한 걸음 물러나 전체 판을 넓게 관찰할 때 지혜가 생기는 시기예요.", "성급히 결론 내리지 말고 주변 상황과 흐름을 충분히 살펴보세요."),
    "001101": (21, "화뢰서합", "火雷噬嗑", "평", "중간에 걸린 작은 장애물을 단호하게 정리하면 막혔던 일이 시원하게 뚫리는 흐름이에요.", "애매하게 넘기지 말고 원칙에 따라 깔끔하게 매듭을 지으세요."),
    "101100": (22, "산화비", "山火賁", "길", "겉모습과 표현을 단정하고 세련되게 가꿀수록 좋은 인상을 주는 시기예요. 다만 화려함 속에 실속을 함께 챙기세요.", "프레젠테이션·프로필·이미지를 정돈하되 핵심 내용에 충실하세요."),
    "000100": (23, "산지박", "山地剝", "주의", "에너지가 소모되기 쉬워 무리한 확장을 피하고 지키는 것이 최선인 시기예요. 낡은 것을 비우면 곧 새 흐름이 옵니다.", "큰 지출이나 무리한 약속을 줄이고 체력과 자산을 안전하게 지키세요."),
    "001000": (24, "지뢰복", "地雷復", "길", "어려운 터널을 지나 새로운 기운이 다시 살아나는 반등의 시기예요. 작은 시작이 점점 큰 활력으로 자라납니다.", "조급하게 달리지 말고 작은 성공 루틴부터 차근차근 되살려 보세요."),
    "001111": (25, "천뢰무망", "天雷無妄", "길", "꾸밈없는 진심과 순수한 태도가 행운을 부르는 흐름이에요. 요행보다 정직한 길을 택할수록 마음이 편안하고 결과가 좋습니다.", "계산적인 욕심을 내려놓고 정공법으로 담백하게 나아가세요."),
    "111100": (26, "산천대축", "山天大畜", "대길", "실력과 자산이 든든하게 쌓이며 큰 무대로 나아갈 준비가 갖춰지는 시기예요. 배움과 축적이 곧 큰 힘이 됩니다.", "쌓아온 역량을 믿고 더 큰 목표나 새로운 도전을 계획해 보세요."),
    "001100": (27, "산뢰이", "山雷頤", "평", "무엇을 먹고 어떤 말을 하느냐가 운을 좌우하는 시기예요. 몸의 영양과 말의 품격을 챙길수록 복이 들어옵니다.", "규칙적인 식습관과 따뜻한 말 한마디로 컨디션과 관계를 돌보세요."),
    "110011": (28, "택풍대과", "澤風大過", "주의", "어깨에 짊어진 부담이 평소보다 커지기 쉬운 흐름이에요. 혼자 다 감당하려 하지 말고 무게를 나누는 지혜가 필요합니다.", "과도한 일정은 과감히 덜어내고 주변에 도움을 요청해 보세요."),
    "010010": (29, "중수감", "重水坎", "주의", "예상치 못한 굴곡이 생길 수 있지만, 물이 장애물을 돌아 흐르듯 유연함과 성실함으로 충분히 통과할 수 있는 시기예요.", "당황하지 말고 기본 원칙을 지키며 안전하게 한 걸음씩 건너세요."),
    "101101": (30, "중화리", "重火離", "길", "지혜와 열정이 환하게 빛나며 존재감이 돋보이는 시기예요. 좋은 파트너나 조직과 함께할수록 빛이 오래갑니다.", "감정이 과열되지 않도록 여유를 지키며 밝은 에너지를 나누세요."),
    "100011": (31, "택산함", "澤山咸", "대길", "서로의 마음이 자연스럽게 통하고 기분 좋은 설렘과 공감이 일어나는 시기예요. 연애·협업 모두 순조롭습니다.", "진심을 담아 먼저 표현하고 상대의 이야기를 따뜻하게 들어 보세요."),
    "110001": (32, "뇌풍항", "雷風恆", "길", "변덕 없이 한결같이 이어온 노력이 단단한 신뢰와 성과로 자리 잡는 흐름이에요. 꾸준함이 최고의 전략입니다.", "새로운 것을 쫓기보다 지금 잘하고 있는 루틴을 변함없이 이어가세요."),
    "100111": (33, "천산돈", "天山遯", "평", "불리한 자리에서 한 발 물러나 힘을 아끼는 것이 오히려 승리가 되는 전략적 휴식기예요.", "소모적인 경쟁에서 한 걸음 빠져나와 나만의 다음 판을 준비하세요."),
    "111001": (34, "뇌천대장", "雷天大壯", "길", "강력한 에너지와 추진력이 넘치는 시기예요. 힘이 강할수록 부드러운 배려와 원칙을 함께 챙기면 완벽합니다.", "무리한 충돌을 피하고 바른 목표를 향해 힘차게 전진하세요."),
    "000101": (35, "화지진", "火地晉", "대길", "해가 떠오르듯 실력이 인정받고 승진·확장·좋은 소식이 찾아오는 상승기예요. 자신감을 갖고 앞으로 나서세요.", "기회가 열릴 때 주저하지 말고 성실한 결과물로 존재감을 보여주세요."),
    "101000": (36, "지화명이", "地火明夷", "주의", "잠시 빛을 감추고 내면을 지키는 것이 유리한 시기예요. 겉으로 부딪히기보다 조용히 실력을 갈고닦으면 곧 빛을 봅니다.", "감정적으로 맞서지 말고 차분히 컨디션과 내실을 보호하세요."),
    "101110": (37, "풍화가인", "風火家人", "길", "가정과 가까운 팀의 화목이 모든 일의 든든한 바탕이 되는 시기예요. 안이 편안하면 바깥일도 자연스럽게 풀립니다.", "가족이나 가까운 동료에게 따뜻한 말 한마디를 먼저 건네 보세요."),
    "011101": (38, "화택규", "火澤睽", "평", "서로 생각이 달라 작은 어긋남이 생길 수 있어요. 큰 일보다 작은 공감대부터 맞추면 의외로 좋은 조화를 이룹니다.", "다름을 틀림으로 보지 말고 상대의 관점을 한 번 더 이해해 보세요."),
    "100010": (39, "수산건", "水山蹇", "주의", "앞길이 잠시 가파르게 느껴질 수 있는 시기예요. 억지로 오르기보다 잠시 멈춰 자신을 돌아보고 조력자를 만나면 길이 열립니다.", "무리한 단독 돌파를 피하고 방향 점검과 조언 구하기를 우선하세요."),
    "010001": (40, "뇌수해", "雷水解", "대길", "꽉 막혔던 고민과 갈등이 봄눈 녹듯 시원하게 풀리는 해방의 시기예요. 가벼운 마음으로 빠르게 움직여 보세요.", "문제가 풀렸을 때 미루지 말고 바로 다음 계획으로 전환하세요."),
    "011100": (41, "산택손", "山澤損", "평", "당장은 조금 덜어내는 듯 보이지만, 불필요한 것을 줄일수록 장기적으로 더 큰 실속이 돌아오는 시기예요.", "욕심과 군더더기를 비우고 꼭 필요한 핵심에만 집중하세요."),
    "001110": (42, "풍뢰익", "風雷益", "대길", "도움이 사방에서 들어오고 노력이 배로 커지는 풍요로운 상승기예요. 새로운 도전이나 확장에 매우 유리합니다.", "좋은 흐름을 타고 미뤄둔 아이디어를 과감히 실행해 보세요."),
    "111011": (43, "택천쾌", "澤天夬", "길", "애매한 문제를 단호하고 투명하게 결단할 때 막힘이 사라지는 시기예요. 다만 말은 부드럽게 전하세요.", "끌고 가던 고민에 분명한 마침표를 찍고 깔끔하게 정리하세요."),
    "110111": (44, "천풍구", "天風姤", "평", "예상치 못한 만남이나 새로운 제안이 들어오는 시기예요. 반갑더라도 조건을 차분히 살핀 뒤 선택하는 편이 안전합니다.", "갑작스러운 유혹이나 제안은 하루 정도 검토한 뒤 결정하세요."),
    "000011": (45, "택지췌", "澤地萃", "대길", "사람과 재물, 정보가 한곳에 모이며 활기가 넘치는 시기예요. 모임이나 협업에서 뜻밖의 좋은 기회를 얻습니다.", "사람이 모이는 자리에 적극 참여하되 재정 관리 기준은 분명히 하세요."),
    "110000": (46, "지풍승", "地風升", "대길", "나무가 땅에서 자라듯 한 계단씩 착실하게 올라가는 순탄한 성장기예요. 윗사람이나 귀인의 도움도 따르기 좋습니다.", "조급해하지 말고 오늘 할 수 있는 작은 성장을 꾸준히 쌓아가세요."),
    "010011": (47, "택수곤", "澤水困", "주의", "에너지가 잠시 바닥나고 답답함을 느끼기 쉬운 시기예요. 말보다 묵묵한 내실과 휴식으로 버티면 곧 반전이 찾아옵니다.", "불필요한 설명을 줄이고 충분한 휴식으로 내면의 힘을 회복하세요."),
    "110010": (48, "수풍정", "水風井", "길", "우물처럼 변함없이 실력과 신뢰를 지켜온 가치가 빛을 발하는 시기예요. 기본기를 다듬을수록 찾는 사람이 늘어납니다.", "나의 핵심 전문성을 꾸준히 갈고닦아 주변에 유익하게 나누세요."),
    "101011": (49, "택화혁", "澤火革", "길", "낡은 방식을 과감히 바꾸고 새로운 흐름으로 혁신할 때 큰 도약이 열리는 시기예요. 변화가 곧 기회입니다.", "바꿀 때가 된 습관이나 구조를 점검해 새 방식으로 전환해 보세요."),
    "110101": (50, "화풍정", "火風鼎", "대길", "새로운 질서가 안정적으로 자리 잡고 풍성한 성과와 명예가 익어가는 시기예요. 좋은 인재·파트너와 함께하기 좋습니다.", "안정된 기반 위에서 장기적인 비전과 품격을 키워 나가세요."),
    "001001": (51, "중뢰진", "重雷震", "평", "깜짝 놀랄 만한 변화나 소식이 올 수 있지만, 침착하게 대응하면 오히려 새로운 각성과 기회가 되는 시기예요.", "갑작스러운 변수에도 중심을 잃지 말고 차분히 상황을 점검하세요."),
    "100100": (52, "중산간", "重山艮", "평", "멈출 때를 알고 고요히 중심을 지키는 지혜가 필요한 시기예요. 바깥의 소란보다 내면의 안정에 집중하세요.", "무리하게 움직이기보다 잠시 멈춰 우선순위를 정리해 보세요."),
    "100110": (53, "풍산점", "風山漸", "길", "기러기가 차례로 날아가듯 순서대로 차근차근 진행할수록 단단하게 완성되는 흐름이에요. 관계와 커리어 모두 안정적입니다.", "지름길을 찾기보다 정해진 순서를 밟아 탄탄하게 쌓아가세요."),
    "011001": (54, "뇌택귀매", "雷澤歸妹", "주의", "감정이 앞서 서두르면 예상치 못한 어긋남이 생기기 쉬운 시기예요. 순서와 기준을 지키면 안정적으로 풀립니다.", "즉흥적인 약속이나 결정을 피하고 장기적인 관점에서 살펴보세요."),
    "101001": (55, "뇌화풍", "雷火豐", "대길", "열정과 성과가 한낮의 태양처럼 풍성하게 피어나는 전성기 흐름이에요. 기회를 놓치지 말고 과감히 활용하세요.", "가장 잘 될 때일수록 지나친 걱정보다 다음 단계의 여유를 챙기세요."),
    "100101": (56, "화산려", "火山旅", "평", "새로운 환경이나 이동·변화가 생기기 쉬운 시기예요. 어디서든 유연하고 예의 바른 태도를 유지하면 안전하고 유익합니다.", "낯선 환경에 서두르지 말고 가볍고 유연한 마음으로 적응해 보세요."),
    "110110": (57, "중풍손", "重風巽", "길", "부드러운 바람처럼 자연스럽게 스며들어 설득과 소통이 잘 통하는 흐름이에요. 꾸준하고 유연한 접근이 성공을 부릅니다.", "강하게 밀어붙이기보다 부드러운 대화로 상대의 마음을 열어 보세요."),
    "011011": (58, "중택태", "重澤兌", "대길", "기분 좋은 대화와 웃음, 즐거운 교류가 복을 부르는 화기애애한 시기예요. 사람들과 나눌수록 운기가 살아납니다.", "밝은 표정과 따뜻한 칭찬으로 주변에 긍정적인 에너지를 전해 보세요."),
    "010110": (59, "풍수환", "風水渙", "길", "얼어붙어 있던 오해나 답답함이 바람에 흩어지듯 시원하게 풀리는 시기예요. 새로운 활력이 돌기 시작합니다.", "고여 있던 감정을 털어내고 열린 마음으로 새로운 관계를 맞이하세요."),
    "011010": (60, "수택절", "水澤節", "길", "적절한 절제와 규칙적인 생활이 오히려 큰 자유와 안정을 가져다주는 흐름이에요. 지출과 일정을 조절하기 좋습니다.", "무리하지 않는 선에서 나만의 건강한 기준과 예산을 세워 보세요."),
    "011110": (61, "풍택중부", "風澤中孚", "대길", "진심과 믿음이 상대의 마음을 움직여 깊은 신뢰가 형성되는 시기예요. 진정성 있는 태도가 가장 큰 힘입니다.", "꾸밈없는 진심으로 약속을 지키면 기대 이상의 신뢰를 얻게 됩니다."),
    "100001": (62, "뇌산소과", "雷山小過", "평", "큰 모험보다 작고 세심한 일을 꼼꼼히 챙길 때 빛나는 시기예요. 겸손하고 신중한 걸음이 안전합니다.", "거창한 목표보다 오늘 당장 챙길 수 있는 작은 약속부터 완벽히 지키세요."),
    "101010": (63, "수화기제", "水火既濟", "길", "목표가 이미 아름답게 이루어져 균형을 이룬 상태예요. 완성 이후에 방심하지 않고 관리하면 복이 오래갑니다.", "이룬 성과를 잘 유지하고 사소한 빈틈이 없는지 미리 점검하세요."),
    "010101": (64, "화수미제", "火水未濟", "평", "아직 완성 직전이라 앞으로 더 좋아질 가능성과 여지가 활짝 열려 있는 시기예요. 끝까지 신중하게 마무리하면 크게 빛납니다.", "서둘러 결론짓지 말고 마지막 한 걸음을 정성껏 마무리해 보세요."),
}


def cast_iching(
    method: str = "coin",
    question: str = "",
    lines_val: list[int] | None = None,
) -> dict[str, Any]:
    """주역 64괘 점치기 (coin: 사용자 직접 동전 6회 또는 자동, random: 원클릭, time: 현재 시각점)."""
    now = datetime.datetime.now()
    final_lines: list[int] = []  # 6(노음 변효), 7(소양), 8(소음), 9(노양 변효)
    if lines_val and len(lines_val) == 6 and all(v in (6, 7, 8, 9) for v in lines_val):
        final_lines = list(lines_val)
    elif method == "time":
        lower_idx = (now.year + now.month + now.day) % 8
        upper_idx = (now.year + now.month + now.day + now.hour) % 8
        moving_pos = (now.year + now.month + now.day + now.hour + now.minute) % 6  # 0..5
        tri_keys = list(TRIGRAMS.keys())
        bits = tri_keys[lower_idx] + tri_keys[upper_idx]
        for i, b in enumerate(bits):
            if i == moving_pos:
                final_lines.append(9 if b == "1" else 6)
            else:
                final_lines.append(7 if b == "1" else 8)
    else:
        for _ in range(6):
            s = sum(random.choice((2, 3)) for _ in range(3))
            final_lines.append(s)

    orig_bits = "".join("1" if v in (7, 9) else "0" for v in final_lines)
    changed_bits = "".join(
        ("0" if v == 9 else "1" if v == 6 else ("1" if v == 7 else "0"))
        for v in final_lines
    )
    moving_lines = [i + 1 for i, v in enumerate(final_lines) if v in (6, 9)]

    num, name, hanja, grade, meaning, advice = ICHING_64[orig_bits]
    c_num, c_name, c_hanja, c_grade, c_meaning, c_advice = ICHING_64[changed_bits]

    lower_t = TRIGRAMS[orig_bits[:3]]
    upper_t = TRIGRAMS[orig_bits[3:]]

    return {
        "method": method,
        "method_note": "지금 이 순간의 기운으로 뽑았습니다." if method == "time" else "직접 던진 엽전 6회의 결과로 완성된 괘입니다.",
        "question": question.strip() or "지금 궁금한 일의 흐름과 해법",
        "term_guide": "효(선 1개)는 아래(1효)부터 위(6효)로 쌓이는 6개의 선이며, 하괘(아래 3효)는 내면·기반, 상괘(위 3효)는 바깥 환경·결과를 뜻해요. 변효(노양·노음)는 상황이 바뀌어 지괘로 이어지는 전환점이에요.",
        "lines": [
            {
                "pos": i + 1,
                "value": v,
                "is_yang": v in (7, 9),
                "is_moving": v in (6, 9),
                "label": f"{i+1}효 ({'양효·변효' if v == 9 else '음효·변효' if v == 6 else '양효' if v == 7 else '음효'})",
            }
            for i, v in enumerate(final_lines)
        ],
        "original": {
            "number": num,
            "name": name,
            "hanja": hanja,
            "grade": grade,
            "upper_trigram": f"{upper_t[2]} {upper_t[0]} ({upper_t[1]})",
            "lower_trigram": f"{lower_t[2]} {lower_t[0]} ({lower_t[1]})",
            "meaning": meaning,
            "advice": advice,
        },
        "moving_lines": moving_lines,
        "moving_note": (
            f"{', '.join(f'{m}효' for m in moving_lines)}에서 기운이 움직여 현재의 '{name}' 흐름이 점차 '{c_name}' 방향으로 전환되는 모습이에요."
            if moving_lines else
            "변효가 없어 현재 본괘의 흐름이 큰 흔들림 없이 차분히 유지되는 모습이에요."
        ),
        "changed": {
            "number": c_num,
            "name": c_name,
            "hanja": c_hanja,
            "grade": c_grade,
            "meaning": c_meaning,
            "advice": c_advice,
        } if moving_lines else None,
    }


# ===========================================================================
# 3. 기문둔갑 (순수 Python 시가전반 9궁 포국 · 절보법 · 순공/마성/문박/용신/본인궁)
# ===========================================================================
_KST = datetime.timezone(datetime.timedelta(hours=9))
_QIMEN_SANQI_LIUYI = ["戊", "己", "庚", "辛", "壬", "癸", "丁", "丙", "乙"]
_QIMEN_STARS = ["천봉(天蓬)", "천예(天芮)", "천충(天沖)", "천보(天輔)", "천금(天禽)", "천심(天心)", "천주(天柱)", "천임(天任)", "천영(天英)"]
_QIMEN_DOORS = ["휴문(休門)", "사문(死門)", "상문(傷門)", "두문(杜門)", "중궁(中宮)", "개문(開門)", "경문(驚門)", "생문(生門)", "경문(景門)"]
_QIMEN_GODS = ["직부(直符)", "등사(騰蛇)", "태음(太陰)", "육합(六合)", "백호(白虎)", "현무(玄武)", "구지(九地)", "구천(九天)"]
_PALACE_META = {
    1: ("감1궁", "정북(北)", "수(水)"),
    2: ("곤2궁", "남서(西南)", "토(土)"),
    3: ("진3궁", "정동(東)", "목(木)"),
    4: ("손4궁", "남동(東南)", "목(木)"),
    5: ("중5궁", "중앙(中)", "토(土)"),
    6: ("건6궁", "북서(西北)", "금(金)"),
    7: ("태7궁", "정서(西)", "금(金)"),
    8: ("간8궁", "북동(東北)", "토(土)"),
    9: ("리9궁", "정남(南)", "화(火)"),
}
# 오행 숫자: 목0 화1 토2 금3 수4
_PALACE_OH_NUM = {1: 4, 2: 2, 3: 0, 4: 0, 5: 2, 6: 3, 7: 3, 8: 2, 9: 1}
_DOOR_OH_NUM = {
    "휴문(休門)": 4, "생문(生門)": 2, "상문(傷門)": 0, "두문(杜門)": 0,
    "경문(景門)": 1, "사문(死門)": 2, "경문(驚門)": 3, "개문(開門)": 3,
}
_STAR_SCORE = {
    "천심(天心)": 2, "천보(天輔)": 2, "천임(天任)": 2, "천금(天禽)": 1,
    "천충(天沖)": 1, "천영(天英)": 0, "천주(天柱)": -1, "천예(天芮)": -1, "천봉(天蓬)": -1,
}
_GOD_SCORE = {
    "직부(直符)": 2, "육합(六合)": 2, "태음(太陰)": 1, "구천(九天)": 1, "구지(九地)": 1,
    "등사(騰蛇)": -1, "백호(白虎)": -1, "현무(玄武)": -1,
}
_DOOR_SCORE = {
    "개문(開門)": 2, "생문(生門)": 2, "휴문(休門)": 2,
    "경문(景門)": 0, "두문(杜門)": 0,
    "상문(傷門)": -1, "경문(驚門)": -1, "사문(死門)": -2,
}
_RING_ORDER = [1, 8, 3, 4, 9, 2, 7, 6]  # 낙서 외곽 8궁 시계방향 순환
_JI_TO_PALACE = {0: 1, 1: 8, 2: 8, 3: 3, 4: 4, 5: 4, 6: 9, 7: 2, 8: 2, 9: 7, 10: 6, 11: 6}
# 24절기(입춘=0..대한=23)별 (양둔여부, 상원국, 중원국, 하원국)
_TERM_JU_TABLE: dict[int, tuple[bool, int, int, int]] = {
    0: (True, 8, 5, 2),   # 입춘
    1: (True, 9, 6, 3),   # 우수
    2: (True, 1, 7, 4),   # 경칩
    3: (True, 3, 9, 6),   # 춘분
    4: (True, 4, 1, 7),   # 청명
    5: (True, 5, 2, 8),   # 곡우
    6: (True, 4, 1, 7),   # 입하
    7: (True, 5, 2, 8),   # 소만
    8: (True, 6, 3, 9),   # 망종
    9: (False, 9, 3, 6),  # 하지
    10: (False, 8, 2, 5), # 소서
    11: (False, 7, 1, 4), # 대서
    12: (False, 2, 5, 8), # 입추
    13: (False, 1, 4, 7), # 처서
    14: (False, 9, 3, 6), # 백로
    15: (False, 7, 1, 4), # 추분
    16: (False, 6, 9, 3), # 한로
    17: (False, 5, 8, 2), # 상강
    18: (False, 6, 9, 3), # 입동
    19: (False, 5, 8, 2), # 소설
    20: (False, 4, 7, 1), # 대설
    21: (True, 1, 7, 4),  # 동지
    22: (True, 2, 8, 5),  # 소한
    23: (True, 3, 9, 6),  # 대한
}
_DOOR_PLAIN = {
    "개문(開門)": ("대길", "새로운 시작·계약·개업·면접에 유리하게 열리는 문이에요."),
    "휴문(休門)": ("길", "귀인의 도움과 휴식·협상·인간관계가 편안하게 풀리는 문이에요."),
    "생문(生門)": ("대길", "재물·사업 확장·생산적인 성과가 살아나는 문이에요."),
    "경문(景門)": ("평", "문서·홍보·시험·아이디어 표현에 적합하지만 급한 결정은 점검이 좋아요."),
    "두문(杜門)": ("평", "겉으로 드러내기보다 연구·준비·내실 다지기에 어울리는 차분한 문이에요."),
    "상문(傷門)": ("주의", "추진력은 강하지만 다툼이나 무리수가 생기기 쉬워 속도 조절이 좋아요."),
    "경문(驚門)": ("주의", "구설이나 예상치 못한 변수가 생길 수 있어 말과 서류를 한 번 더 확인하세요."),
    "사문(死門)": ("주의", "새로운 시작보다 오래된 일을 정리하고 휴식을 챙기는 편이 유리해요."),
}
_QIMEN_PATTERNS: dict[tuple[str, str], tuple[str, str, int]] = {
    ("丙", "戊"): ("비조질혈(飛鳥跌穴)", "기회가 자연스럽게 찾아오는 대표 길격이에요.", 2),
    ("戊", "丙"): ("청룡반수(靑龍返首)", "추진하던 일이 순조롭게 결실로 이어지는 대표 길격이에요.", 2),
    ("乙", "丙"): ("기순삼기(奇順)", "귀인의 협조와 부드러운 소통이 따르는 길한 조합이에요.", 1),
    ("丙", "乙"): ("일월병행(日月並行)", "명예와 문서·협력 흐름이 밝아지는 조합이에요.", 1),
    ("丁", "丙"): ("성수입태(星隨月轉)", "서류·아이디어·발표가 주목받기 좋은 조합이에요.", 1),
    ("庚", "庚"): ("태백동궁(太白同宮)", "의견 충돌이나 지체가 생기기 쉬워 합의점을 먼저 맞추세요.", -2),
    ("庚", "戊"): ("직부비궁(值符飛宮)", "계획이 흔들리거나 변동이 잦을 수 있어 조건을 재확인하세요.", -1),
    ("戊", "庚"): ("직부비궁(值符飛宮)", "자리·계획 변동이 생기기 쉬워 무리한 확장은 신중히 보세요.", -1),
    ("辛", "乙"): ("백호창광(白虎猖狂)", "감정이 앞서면 마찰이 커지기 쉬워 한 템포 쉬어 가는 편이 좋아요.", -2),
    ("壬", "癸"): ("유녀간음(幼女姦淫)", "약속이나 정보가 흐려지기 쉬워 핵심 조건을 문서로 남기세요.", -1),
}
_QIMEN_CATEGORY_META: dict[str, dict[str, str]] = {
    "general": {"label": "일반 흐름", "target_type": "door", "target_val": "개문(開門)", "desc": "개문(일이 열리는 문)과 길문 전반"},
    "contract": {"label": "계약·사업", "target_type": "door", "target_val": "개문(開門)", "desc": "개문(계약·직장·개업이 열리는 문)"},
    "wealth": {"label": "재물·투자", "target_type": "door", "target_val": "생문(生門)", "desc": "생문(재물과 성장이 살아나는 문)"},
    "move": {"label": "이동·여행", "target_type": "maxing", "target_val": "마성(馬星)", "desc": "마성(이동·출장·이사의 움직임 궁)"},
    "exam": {"label": "시험·문서", "target_type": "door", "target_val": "경문(景門)", "desc": "경문(시험·문서·발표가 빛나는 문)"},
    "relation": {"label": "연애·인간관계", "target_type": "god", "target_val": "육합(六合)", "desc": "육합(인연과 화합을 돕는 신)"},
    "health": {"label": "건강·컨디션", "target_type": "star", "target_val": "천심(天心)", "desc": "천심성(회복과 조율을 돕는 별)"},
}


def _oh_generates(a: int, b: int) -> bool:
    return (a + 1) % 5 == b  # 목0생화1, 화1생토2, 토2생금3, 금3생수4, 수4생목0


def _oh_relation_text(self_oh: int, target_oh: int, target_label: str) -> tuple[str, int]:
    """본인 궁(self_oh)과 용신 궁(target_oh)의 오행 생극 관계 판정."""
    if _oh_generates(target_oh, self_oh):
        return (f"{target_label} 궁이 본인 궁을 생(生)해 주는 구조라, 흐름이 나를 돕고 순조롭게 열리기 쉬워요.", 2)
    if self_oh == target_oh:
        return (f"본인 궁과 {target_label} 궁의 오행이 같아(비화), 무리 없이 호흡을 맞추며 진행하기 좋아요.", 1)
    if _oh_controls(self_oh, target_oh):
        return (f"본인 궁이 {target_label} 궁을 주도(극)하는 구조라, 내가 적극적으로 움직이면 원하는 방향으로 이끌 수 있어요.", 1)
    if _oh_generates(self_oh, target_oh):
        return (f"본인 궁이 {target_label} 궁에 에너지를 쏟는(생) 구조라, 준비 품이 들지만 정성을 들인 만큼 성과로 이어져요.", 0)
    return (f"{target_label} 궁이 본인 궁을 압박(극)하는 구조라, 서두르기보다 조건을 꼼꼼히 점검하며 속도를 조절하는 편이 안전해요.", -1)


def _xunkong_branches(ganji_idx: int) -> tuple[int, int]:
    """60갑자 인덱스(0..59)의 순공(공망) 지지 2개 반환."""
    xun_head = (ganji_idx // 10) * 10
    head_ji = xun_head % 12
    return ((head_ji - 2) % 12, (head_ji - 1) % 12)


def _yima_branch(ji_idx: int) -> int:
    """지지 인덱스(0..11)의 역마(마성) 지지 반환."""
    if ji_idx in (8, 0, 4):   # 신자진 -> 인
        return 2
    if ji_idx in (2, 6, 10):  # 인오술 -> 신
        return 8
    if ji_idx in (5, 9, 1):   # 사유축 -> 해
        return 11
    return 5                  # 해묘미 -> 사


def _chaibu_yuan_from_futou(day_idx: int) -> tuple[int, str, str]:
    """절보법(拆補法) 부두(符頭) 기준 상·중·하원 판별.

    갑/기 부두의 지지가 자오묘유(4왕지)면 상원, 인신사해(4생지)면 중원, 진술축미(4고지)면 하원.
    """
    futou_idx = (day_idx // 5) * 5
    futou_ganji = GAN[futou_idx % 10] + JI[futou_idx % 12]
    futou_ji = futou_idx % 12
    if futou_ji in (0, 3, 6, 9):
        return 0, "상원(上元)", futou_ganji
    if futou_ji in (2, 5, 8, 11):
        return 1, "중원(中元)", futou_ganji
    return 2, "하원(下元)", futou_ganji


def compute_qimen(
    year: int | None = None,
    month: int | None = None,
    day: int | None = None,
    hour: int | None = None,
    minute: int | None = None,
    question: str = "",
    category: str = "general",
    personal_day_gan: str | None = None,
) -> dict[str, Any]:
    """시가전반 기문둔갑 9궁 자동 포국 (절보법 · 순공/마성/문박/격국/용신/본인궁)."""
    now = datetime.datetime.now(_KST)
    y = year or now.year
    mo = month or now.month
    d = day or now.day
    h = hour if hour is not None else now.hour
    mi = minute if minute is not None else now.minute

    so24 = sydtoso24yd(y, mo, d, h, mi, use_yajasi=True, use_30min_offset=True)
    terms = solor_to_so24(y, mo, d, h, mi, use_30min_offset=True)

    # 현재 시각이 중기(mid_dt) 이후면 중기(홀수 절기), 이전이면 입절(짝수 절기) 선택
    cur_dt_tuple = (y, mo, d, h, mi)
    mid_dt_tuple = (terms.mid_dt.year, terms.mid_dt.month, terms.mid_dt.day, terms.mid_dt.hour, terms.mid_dt.minute)
    term_idx = (terms.mid_idx if cur_dt_tuple >= mid_dt_tuple else terms.ingi_idx) % 24
    is_yang, ju_u, ju_m, ju_l = _TERM_JU_TABLE.get(term_idx, (True, 1, 7, 4))
    yuan_idx, yuan_name, futou_ganji = _chaibu_yuan_from_futou(so24.day_idx)
    ju_num = (ju_u, ju_m, ju_l)[yuan_idx]

    # 1) 지반 삼기육의 9궁 배치
    earth_plate: dict[int, str] = {}
    for idx, stem in enumerate(_QIMEN_SANQI_LIUYI):
        if is_yang:
            p = ((ju_num - 1 + idx) % 9) + 1
        else:
            p = ((ju_num - 1 - idx) % 9) + 1
        earth_plate[p] = stem

    # 2) 시주 순수(旬首) 육의 → 직부성·직사문 결정
    day_gan = GAN[so24.day_idx % 10]
    day_ji = JI[so24.day_idx % 12]
    hour_gan = GAN[so24.hour_idx % 10]
    hour_ji = JI[so24.hour_idx % 12]
    xun_head_idx = (so24.hour_idx // 10) % 6  # 갑자/갑술/갑신/갑오/갑진/갑인
    xun_yi = _QIMEN_SANQI_LIUYI[xun_head_idx]
    zhifu_orig_palace = next(p for p, st in earth_plate.items() if st == xun_yi)
    zhifu_ring_palace = 2 if zhifu_orig_palace == 5 else zhifu_orig_palace
    zhifu_star = _QIMEN_STARS[zhifu_orig_palace - 1]
    zhishi_door = _QIMEN_DOORS[zhifu_ring_palace - 1]

    # 3) 시간(時干)이 놓인 지반 궁(甲이면 순수 육의)으로 천반 회전
    target_stem = xun_yi if hour_gan == "甲" else hour_gan
    target_palace = next(p for p, st in earth_plate.items() if st == target_stem)
    target_ring_palace = 2 if target_palace == 5 else target_palace

    src_pos = _RING_ORDER.index(zhifu_ring_palace)
    dst_pos = _RING_ORDER.index(target_ring_palace)
    star_shift = (dst_pos - src_pos) % 8

    # 직사문 이동 (시주 순수 경과 수만큼 양둔 순행 / 음둔 역행)
    hour_offset = so24.hour_idx % 10
    if is_yang:
        door_dst_palace = ((zhifu_orig_palace - 1 + hour_offset) % 9) + 1
    else:
        door_dst_palace = ((zhifu_orig_palace - 1 - hour_offset) % 9) + 1
    door_dst_ring = 2 if door_dst_palace == 5 else door_dst_palace
    door_shift = (_RING_ORDER.index(door_dst_ring) - src_pos) % 8

    # 4) 시주 순공(旬空) & 마성(馬星) 궁 계산
    xk_ji1, xk_ji2 = _xunkong_branches(so24.hour_idx)
    xunkong_palaces = {_JI_TO_PALACE[xk_ji1], _JI_TO_PALACE[xk_ji2]}
    maxing_ji = _yima_branch(so24.hour_idx % 12)
    maxing_palace = _JI_TO_PALACE[maxing_ji]

    palaces: dict[int, dict[str, Any]] = {}
    for p in range(1, 10):
        pname, direction, oh = _PALACE_META[p]
        if p == 5:
            palaces[5] = {
                "palace": 5, "name": pname, "direction": direction, "oheng": oh,
                "earth_stem": earth_plate[5], "heaven_stem": earth_plate[5],
                "star": "천금(天禽)", "door": "중궁(中宮)", "god": "중심(기곤2궁)",
                "is_xunkong": False, "is_maxing": False, "is_menpo": False, "pattern": "",
                "grade": "기준", "summary": "사건의 중심축을 나타내며 곤2궁(남서)의 기운과 함께 살핍니다.",
            }
            continue
        r_idx = _RING_ORDER.index(p)
        star_src_p = _RING_ORDER[(r_idx - star_shift) % 8]
        door_src_p = _RING_ORDER[(r_idx - door_shift) % 8]
        god_idx = ((r_idx - dst_pos) if is_yang else (dst_pos - r_idx)) % 8
        door_name = _QIMEN_DOORS[door_src_p - 1]
        star_name = _QIMEN_STARS[star_src_p - 1]
        god_name = _QIMEN_GODS[god_idx]
        h_stem = earth_plate[star_src_p]
        e_stem = earth_plate[p]
        is_xk = p in xunkong_palaces
        is_mx = p == maxing_palace
        is_mp = _oh_controls(_DOOR_OH_NUM[door_name], _PALACE_OH_NUM[p])

        # 격국 판별
        pat_name, pat_desc, pat_score = "", "", 0
        if (h_stem, e_stem) in _QIMEN_PATTERNS:
            pat_name, pat_desc, pat_score = _QIMEN_PATTERNS[(h_stem, e_stem)]
        elif h_stem == e_stem:
            pat_name, pat_desc, pat_score = ("복음(伏吟)", "변화가 더디고 기존 상태를 유지하기 좋은 정적인 흐름이에요.", -1)

        # 궁 전체 조합(문+성+신+격국+문박+공망) 종합 등급 산출
        combo_score = (
            _DOOR_SCORE.get(door_name, 0)
            + _STAR_SCORE.get(star_name, 0)
            + _GOD_SCORE.get(god_name, 0)
            + pat_score
            + (-1 if is_mp else 0)
            + (-1 if is_xk else 0)
        )
        if combo_score >= 4:
            grade = "대길"
        elif combo_score >= 2:
            grade = "길"
        elif combo_score <= -2:
            grade = "주의"
        else:
            grade = "평"

        _, d_desc = _DOOR_PLAIN.get(door_name, ("평", "균형을 지키며 차분히 살펴보는 방위예요."))
        extra_notes: list[str] = []
        if pat_name:
            extra_notes.append(f"{pat_name}: {pat_desc}")
        if is_mp:
            extra_notes.append("문박(문이 궁을 압박해 힘이 다소 줄어듦)")
        if is_xk:
            extra_notes.append("공망(속이 비어 변동·지연 가능)")
        if is_mx:
            extra_notes.append("마성(움직임·속도가 빨라짐)")
        summary_full = d_desc + (f" ({' · '.join(extra_notes)})" if extra_notes else "")

        palaces[p] = {
            "palace": p,
            "name": pname,
            "direction": direction,
            "oheng": oh,
            "earth_stem": e_stem,
            "heaven_stem": h_stem,
            "star": star_name,
            "door": door_name,
            "god": god_name,
            "is_xunkong": is_xk,
            "is_maxing": is_mx,
            "is_menpo": is_mp,
            "pattern": pat_name,
            "combo_score": combo_score,
            "grade": grade,
            "summary": summary_full,
        }

    # 5) 본인 궁(내 사주 일간 연결 또는 점시 일간) & 질문 카테고리별 용신 궁 선정
    valid_personal = personal_day_gan if (personal_day_gan in GAN) else None
    self_raw_stem = valid_personal or day_gan
    self_stem = xun_yi if self_raw_stem == "甲" else self_raw_stem
    self_palace_num = next((p for p in _RING_ORDER if palaces[p]["heaven_stem"] == self_stem), None)
    if self_palace_num is None:
        self_palace_num = next((p for p in _RING_ORDER if palaces[p]["earth_stem"] == self_stem), 2)
    self_palace = palaces[self_palace_num]
    personal_basis = (
        f"내 사주 일간({valid_personal}) 기준 (천반 {self_stem} → {self_palace['name']} {self_palace['direction']})"
        if valid_personal else
        f"점시 일간({day_gan}) 기준 (내 사주 미연결 · 천반 {self_stem} → {self_palace['name']} {self_palace['direction']})"
    )

    cat_key = category if category in _QIMEN_CATEGORY_META else "general"
    cat_meta = _QIMEN_CATEGORY_META[cat_key]
    if cat_meta["target_type"] == "maxing":
        ys_palace_num = maxing_palace
    elif cat_meta["target_type"] == "god":
        ys_palace_num = next((p for p in _RING_ORDER if palaces[p]["god"] == cat_meta["target_val"]), _RING_ORDER[0])
    elif cat_meta["target_type"] == "star":
        ys_palace_num = next((p for p in _RING_ORDER if palaces[p]["star"] == cat_meta["target_val"]), _RING_ORDER[0])
    else:
        ys_palace_num = next((p for p in _RING_ORDER if palaces[p]["door"] == cat_meta["target_val"]), _RING_ORDER[0])
    ys_palace = palaces[ys_palace_num]
    rel_text, rel_score = _oh_relation_text(_PALACE_OH_NUM[self_palace_num], _PALACE_OH_NUM[ys_palace_num], cat_meta["desc"])

    # 3x3 낙서 방위 그리드 순서 (위: 남쪽 4-9-2, 중: 3-5-7, 아래: 북쪽 8-1-6)
    grid_order = [4, 9, 2, 3, 5, 7, 8, 1, 6]
    good_dirs = [f"{palaces[p]['direction']}({palaces[p]['door']})" for p in _RING_ORDER if palaces[p]["grade"] in ("대길", "길")]
    caut_dirs = [f"{palaces[p]['direction']}({palaces[p]['door']})" for p in _RING_ORDER if palaces[p]["grade"] == "주의"]
    health_note = " 건강 관련 해석은 참고용이며, 증상이 있으면 반드시 전문가와 상담하세요." if cat_key == "health" else ""
    wealth_note = " 재물 해석은 흐름 참고용이며, 실제 투자·계약 조건을 함께 확인하세요." if cat_key == "wealth" else ""

    basis_label = (
        f"{y}-{mo:02d}-{d:02d} {h:02d}:{mi:02d} (한국 시간 KST · 30분 시보정) · "
        f"시가전반 절보법 · {'양둔' if is_yang else '음둔'} {ju_num}국 {yuan_name} (부두 {futou_ganji})"
    )
    overall_advice = (
        f"[{cat_meta['label']}] {rel_text} "
        f"용신 궁은 {ys_palace['name']}({ys_palace['direction']}, {ys_palace['door']}·{ys_palace['star']}·{ys_palace['god']}, 종합 {ys_palace['grade']})이며, "
        f"실천 방위는 {', '.join(good_dirs[:2]) or ys_palace['direction']} 쪽을 활용하고 "
        f"{caut_dirs[0] if caut_dirs else '주의 방위'} 쪽 일정은 조건을 한 번 더 점검한 뒤 움직이면 안전해요."
        f"{health_note}{wealth_note}"
    )

    return {
        "method_id": "qimen-shijia-zhuanpan-chaibu",
        "basis_label": basis_label,
        "datetime": f"{y}-{mo:02d}-{d:02d} {h:02d}:{mi:02d}",
        "timezone": "Asia/Seoul",
        "question": question.strip() or f"{cat_meta['label']} 흐름과 유리한 방위",
        "category": cat_key,
        "category_label": cat_meta["label"],
        "personal_connected": bool(valid_personal),
        "personal_basis": personal_basis,
        "pillars": {
            "year": GAN[so24.year_idx % 10] + JI[so24.year_idx % 12],
            "month": GAN[so24.month_idx % 10] + JI[so24.month_idx % 12],
            "day": day_gan + day_ji,
            "hour": hour_gan + hour_ji,
        },
        "is_yang": is_yang,
        "ju_num": ju_num,
        "yuan_name": yuan_name,
        "futou": futou_ganji,
        "dun_label": f"{'양둔(陽遁)' if is_yang else '음둔(陰遁)'} {ju_num}국 · {yuan_name}",
        "zhifu": zhifu_star,
        "zhishi": zhishi_door,
        "xunkong": [JI[xk_ji1], JI[xk_ji2]],
        "xunkong_palaces": sorted(xunkong_palaces),
        "maxing": f"{JI[maxing_ji]}({palaces[maxing_palace]['name']} {palaces[maxing_palace]['direction']})",
        "self_palace": {
            "palace": self_palace_num,
            "name": self_palace["name"],
            "direction": self_palace["direction"],
            "door": self_palace["door"],
            "star": self_palace["star"],
            "god": self_palace["god"],
            "grade": self_palace["grade"],
        },
        "yongshen_palace": {
            "label": cat_meta["desc"],
            "palace": ys_palace_num,
            "name": ys_palace["name"],
            "direction": ys_palace["direction"],
            "door": ys_palace["door"],
            "star": ys_palace["star"],
            "god": ys_palace["god"],
            "grade": ys_palace["grade"],
            "relation_note": rel_text,
            "relation_score": rel_score,
        },
        "grid": [palaces[p] for p in grid_order],
        "good_directions": good_dirs,
        "caution_directions": caut_dirs,
        "overall_advice": overall_advice,
        "disclaimer": "전통 술수 규칙(시가전반 절보법)에 따른 참고용 해석이에요. 중요한 결정은 실제 조건과 함께 살펴보세요.",
    }


# ===========================================================================
# 4. 대육임 (순수 Python 월장가시 천지반 · 사과 · 구종법 삼전 · 12천장 · 육친/공망)
# ===========================================================================
_GAN_JIGONG = {"甲": 2, "乙": 4, "丙": 5, "丁": 7, "戊": 5, "己": 7, "庚": 8, "辛": 10, "壬": 11, "癸": 1}
_GUIREN_DAY = {"甲": 1, "戊": 1, "庚": 1, "乙": 0, "己": 0, "丙": 11, "丁": 11, "壬": 3, "癸": 3, "辛": 6}
_GUIREN_NIGHT = {"甲": 7, "戊": 7, "庚": 7, "乙": 8, "己": 8, "丙": 9, "丁": 9, "壬": 5, "癸": 5, "辛": 2}
_TWELVE_GENERALS = [
    ("귀인(貴人)", "대길", "윗사람이나 결정적 조력자의 도움을 받기 좋은 귀한 흐름이에요."),
    ("등사(騰蛇)", "주의", "마음이 들뜨거나 작은 걱정이 커지기 쉬우니 사실부터 차분히 확인하세요."),
    ("주작(朱雀)", "평", "문서·연락·소식이 활발하지만 말실수나 구설만 조심하면 유리해요."),
    ("육합(六合)", "대길", "협업·계약·소개·인연이 부드럽게 성사되는 화합의 기운이에요."),
    ("구진(勾陳)", "주의", "일이 다소 지체되거나 얽히기 쉬우니 서두르지 말고 절차대로 푸세요."),
    ("청룡(青龍)", "대길", "기쁜 소식과 재물·승진·새로운 기회가 활짝 열리는 길한 기운이에요."),
    ("천공(天空)", "주의", "빈 약속이나 과장된 제안을 경계하고 실질적인 근거를 꼭 확인하세요."),
    ("백호(白虎)", "주의", "급한 추진이나 과로로 변수가 생기기 쉬우니 안전과 건강을 먼저 챙기세요."),
    ("태상(太常)", "길", "식복·선물·계약·일상의 편안한 안정과 좋은 대접이 따르는 기운이에요."),
    ("현무(玄武)", "주의", "숨겨진 변수나 착오가 생기기 쉬우니 금전·약속을 투명하게 확인하세요."),
    ("태음(太陰)", "길", "조용히 뒤에서 돕는 조력자와 내실 있는 실속이 쌓이는 안정적인 기운이에요."),
    ("천후(天后)", "길", "따뜻한 배려와 보호, 주변의 부드러운 지원이 따르는 편안한 기운이에요."),
]
_JI_OH_NUM = {0: 4, 1: 2, 2: 0, 3: 0, 4: 2, 5: 1, 6: 1, 7: 2, 8: 3, 9: 3, 10: 2, 11: 4}  # 목0 화1 토2 금3 수4
_GAN_OH_NUM = {0: 0, 1: 0, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 3, 8: 4, 9: 4}
# 복음과 형(刑) 매핑 (子↔卯, 寅→巳→申→寅, 丑→戌→未→丑, 자형 辰午酉亥는 None)
_XING_NEXT = {0: 3, 3: 0, 2: 5, 5: 8, 8: 2, 1: 10, 10: 7, 7: 1}
_LIUREN_CATEGORY_YONG = {
    "general": ("일반 흐름", {"관귀", "처재", "부모", "자손"}, "사건의 전체 흐름"),
    "contract": ("계약·사업", {"관귀", "부모", "처재"}, "계약·문서(부모)와 성사(관귀·처재)"),
    "wealth": ("재물·투자", {"처재", "자손"}, "재물(처재)과 수익 원천(자손)"),
    "move": ("이동·여행", {"자손", "부모"}, "이동·여정(부모·자손)과 안전"),
    "exam": ("시험·문서", {"부모", "관귀"}, "문서·합격(부모·관귀)"),
    "relation": ("연애·인간관계", {"처재", "관귀", "형제"}, "인연과 조화(처재·관귀)"),
    "health": ("건강·컨디션", {"자손", "부모"}, "회복력(자손)과 관리(부모)"),
}


def _oh_controls(a: int, b: int) -> bool:
    return (a + 2) % 5 == b  # 목0극토2, 토2극수4, 수4극화1, 화1극금3, 금3극목0


def _liuqin_of(day_gan_oh: int, ji_idx: int) -> tuple[str, str]:
    """일간 오행 대비 지지 육친(부모·형제·자손·처재·관귀)과 쉬운 설명."""
    t_oh = _JI_OH_NUM[ji_idx]
    if _oh_generates(t_oh, day_gan_oh):
        return ("부모", "문서·도움·기반")
    if t_oh == day_gan_oh:
        return ("형제", "동료·경쟁·분담")
    if _oh_generates(day_gan_oh, t_oh):
        return ("자손", "해결·회복·실행력")
    if _oh_controls(day_gan_oh, t_oh):
        return ("처재", "재물·실속·성과")
    return ("관귀", "직장·명예·책임·압박")


def _shehai_depth(top_ji: int, earth_pos: int, is_lower_kill: bool) -> int:
    """섭해과(涉害課) 천반신이 지반 본가에서 현재 자리까지 돌아오는 동안 겪는 극의 횟수."""
    top_oh = _JI_OH_NUM[top_ji]
    palace_gans: dict[int, list[int]] = {i: [] for i in range(12)}
    for g_idx, g_char in enumerate(GAN):
        palace_gans[_GAN_JIGONG[g_char]].append(_GAN_OH_NUM[g_idx])

    count = 0
    cur = earth_pos
    for _ in range(12):
        oh_list = [_JI_OH_NUM[cur]] + palace_gans[cur]
        for o in oh_list:
            if is_lower_kill and _oh_controls(o, top_oh):
                count += 1
            elif (not is_lower_kill) and _oh_controls(top_oh, o):
                count += 1
        if cur == top_ji:
            break
        cur = (cur + 1) % 12
    return count


def _resolve_liuren_sanchuan(
    day_gan_idx: int,
    day_ji_idx: int,
    shift: int,
    heaven_on: dict[int, int],
    gan_jigong: int,
    k1_up: int,
    k2_up: int,
    k3_up: int,
    k4_up: int,
) -> tuple[int, int, int, str, str]:
    """대육임 구종법(九宗法) 전체 발용 규칙.

    반환: (초전, 중전, 말전, 과체 코드명, 과체 쉬운 설명)
    """
    is_yang_day = (day_gan_idx % 2 == 0)
    day_gan_oh = _GAN_OH_NUM[day_gan_idx]

    lesson_specs = [
        (day_gan_oh, _JI_OH_NUM[k1_up], k1_up, gan_jigong),
        (_JI_OH_NUM[k1_up], _JI_OH_NUM[k2_up], k2_up, k1_up),
        (_JI_OH_NUM[day_ji_idx], _JI_OH_NUM[k3_up], k3_up, day_ji_idx),
        (_JI_OH_NUM[k3_up], _JI_OH_NUM[k4_up], k4_up, k3_up),
    ]

    # 1) 복음과(伏吟課): 천지반 동일 (shift == 0)
    if shift == 0:
        has_ke = _oh_controls(day_gan_oh, _JI_OH_NUM[k1_up]) or _oh_controls(_JI_OH_NUM[k1_up], day_gan_oh)
        if has_ke:
            chu = k1_up
            keti_code = "복음과(伏吟課 · 유극)"
            keti_desc = "흐름이 잠시 머물러 있지만 내부 변화의 계기가 있어 차분히 풀면 실마리가 보이는 국면이에요."
        elif is_yang_day:
            chu = k1_up
            keti_code = "복음과(伏吟課 · 자임)"
            keti_desc = "움직임이 더디고 제자리를 지키기 쉬운 흐름이라, 서두르기보다 기본을 다지며 때를 기다리는 편이 유리해요."
        else:
            chu = day_ji_idx
            keti_code = "복음과(伏吟課 · 자신)"
            keti_desc = "바깥 변화가 느린 정적인 흐름이라, 기존 계획을 안정적으로 지키며 내실을 챙기기 좋아요."
        zhong = _XING_NEXT.get(chu)
        if zhong is None:
            zhong = day_ji_idx if chu == k1_up else k1_up
            if zhong == chu:
                zhong = (chu + 6) % 12
        mo = _XING_NEXT.get(zhong)
        if mo is None or mo == chu or mo == zhong:
            mo = (zhong + 6) % 12
        return chu, zhong, mo, keti_code, keti_desc

    def _collect_ke(lower_kills: bool) -> list[tuple[int, int]]:
        seen: set[int] = set()
        out: list[tuple[int, int]] = []
        for lo_oh, up_oh, top_ji, e_pos in lesson_specs:
            cond = _oh_controls(lo_oh, up_oh) if lower_kills else _oh_controls(up_oh, lo_oh)
            if cond and top_ji not in seen:
                seen.add(top_ji)
                out.append((top_ji, e_pos))
        return out

    lower_ke = _collect_ke(True)
    upper_ke = _collect_ke(False)
    active_ke = lower_ke if lower_ke else upper_ke
    is_lower_kill = bool(lower_ke)

    # 2) 반음과(反吟課): 천지반 대충 (shift == 6)
    is_fanyin = (shift == 6)
    if is_fanyin and not active_ke:
        chu = _yima_branch(day_ji_idx)
        zhong = k3_up
        mo = k1_up
        return (
            chu, zhong, mo,
            "반음과(反吟課 · 무극 정란)",
            "상황이 빠르게 뒤바뀌거나 왕복 변동이 생기기 쉬운 흐름이라, 유연하게 대안을 준비하면 좋아요.",
        )

    # 3) 적극과(중심·원수) / 4) 비용과 / 5) 섭해과
    if active_ke:
        if len(active_ke) == 1:
            chu = active_ke[0][0]
            if is_fanyin:
                keti_code = "반음과(反吟課 · 유극)"
                keti_desc = "변동성이 큰 국면이지만 중심 축이 뚜렷해 핵심만 잡으면 빠르게 반전할 수 있어요."
            elif is_lower_kill:
                keti_code = "적극과(賊剋課 · 중심)"
                keti_desc = "아래에서 위로 움직이는 변화가 뚜렷해, 현장의 목소리와 세부 조건을 먼저 살필수록 유리해요."
            else:
                keti_code = "적극과(賊剋課 · 원수)"
                keti_desc = "위에서 아래로 순리대로 질서가 잡히는 흐름이라, 원칙과 계획을 따라 추진하기 좋아요."
        else:
            same_pol = [(t, e) for t, e in active_ke if (t % 2) == (day_gan_idx % 2)]
            if len(same_pol) == 1:
                chu = same_pol[0][0]
                keti_code = "반음·비용과(反吟比用)" if is_fanyin else "비용과(比用課)"
                keti_desc = "여러 선택지 중 나와 결이 맞는 방향을 가려내는 국면이라, 기준을 분명히 세우면 깔끔하게 풀려요."
            else:
                pool = same_pol if same_pol else active_ke
                def _meng_rank(ji: int) -> int:
                    if ji in (2, 8, 5, 11):
                        return 2
                    if ji in (0, 6, 3, 9):
                        return 1
                    return 0
                best = max(pool, key=lambda item: (_shehai_depth(item[0], item[1], is_lower_kill), _meng_rank(item[0])))
                chu = best[0]
                keti_code = "반음·섭해과(反吟涉害)" if is_fanyin else "섭해과(涉害課)"
                keti_desc = "여러 변수가 겹쳐 단계별로 풀어가야 하는 흐름이라, 급하게 결론 내리기보다 순서를 밟으면 안정적이에요."
        zhong = heaven_on[chu]
        mo = heaven_on[zhong]
        return chu, zhong, mo, keti_code, keti_desc

    # 6) 팔전과(八專課): 일간 기궁 == 일지(2과 중복)이고 상하 극 없음
    if gan_jigong == day_ji_idx:
        if is_yang_day:
            chu = (k1_up + 2) % 12
        else:
            chu = (k4_up - 2) % 12
        return (
            chu, k1_up, k1_up,
            "팔전과(八專課)",
            "한쪽으로 기운이 집중되는 흐름이라, 분산하기보다 가장 중요한 한 가지에 집중하면 힘이 붙어요.",
        )

    # 7) 요극과(遙剋課): 사과 상단 지지와 일간 사이의 원격 상극 (호시 → 탄사)
    unique_tops: list[int] = []
    for _, _, top_ji, _ in lesson_specs:
        if top_ji not in unique_tops:
            unique_tops.append(top_ji)
    hoshi = [t for t in unique_tops if _oh_controls(_JI_OH_NUM[t], day_gan_oh)]
    tansa = [t for t in unique_tops if _oh_controls(day_gan_oh, _JI_OH_NUM[t])]
    yao_pool = hoshi if hoshi else tansa
    if yao_pool:
        if len(yao_pool) > 1:
            same_pol = [t for t in yao_pool if (t % 2) == (day_gan_idx % 2)]
            chu = same_pol[0] if same_pol else yao_pool[0]
        else:
            chu = yao_pool[0]
        zhong = heaven_on[chu]
        mo = heaven_on[zhong]
        sub_lbl = "호시" if hoshi else "탄사"
        return (
            chu, zhong, mo,
            f"요극과(遙剋課 · {sub_lbl})",
            "당장 눈앞보다 조금 떨어진 변수나 원거리 조건이 영향을 주는 흐름이라, 전체 판을 넓게 보고 움직이면 좋아요.",
        )

    # 사과 중복 여부 확인 (3과 이하 불비과 → 별책과 / 4과 구비 → 묘성과)
    lesson_pairs = {(gan_jigong, k1_up), (k1_up, k2_up), (day_ji_idx, k3_up), (k3_up, k4_up)}
    if len(lesson_pairs) < 4:
        # 8) 별책과(別責課)
        if is_yang_day:
            he_gan = GAN[(day_gan_idx + 5) % 10]
            chu = heaven_on[_GAN_JIGONG[he_gan]]
        else:
            chu = (day_ji_idx + 4) % 12
        return (
            chu, k1_up, k1_up,
            "별책과(別責課)",
            "혼자 밀어붙이기보다 외부 조력자나 새로운 대안을 빌려올 때 의외의 돌파구가 열리는 흐름이에요.",
        )

    # 9) 묘성과(昴星課): 4과 구비 + 무극·무요극
    if is_yang_day:
        chu = heaven_on[9]  # 지반 유(酉) 위 천반신
        zhong = k3_up
        mo = k1_up
    else:
        chu = (9 - shift) % 12  # 천반 유(酉) 아래 지반신
        zhong = k1_up
        mo = k3_up
    return (
        chu, zhong, mo,
        "묘성과(昴星課)",
        "겉으로는 조용하지만 숨은 변수와 타이밍이 중요한 흐름이라, 성급한 행동보다 차분한 관찰과 준비가 유리해요.",
    )


def compute_liuren(
    year: int | None = None,
    month: int | None = None,
    day: int | None = None,
    hour: int | None = None,
    minute: int | None = None,
    question: str = "",
    category: str = "general",
    personal_day_gan: str | None = None,
) -> dict[str, Any]:
    """대육임 월장가시(月將加時) 천지반 · 사과 · 구종법 삼전 · 12천장 · 육친/공망 포국."""
    now = datetime.datetime.now(_KST)
    y = year or now.year
    mon = month or now.month
    d = day or now.day
    h = hour if hour is not None else now.hour
    mi = minute if minute is not None else now.minute

    so24 = sydtoso24yd(y, mon, d, h, mi, use_yajasi=True, use_30min_offset=True)
    terms = solor_to_so24(y, mon, d, h, mi, use_30min_offset=True)

    day_gan_idx = so24.day_idx % 10
    day_ji_idx = so24.day_idx % 12
    hour_ji_idx = so24.hour_idx % 12
    day_gan = GAN[day_gan_idx]
    day_ji = JI[day_ji_idx]
    day_gan_oh = _GAN_OH_NUM[day_gan_idx]

    # 중기(mid_dt) 통과 여부로 정확한 월장 산출 (중기 이전이면 직전 중기 유지)
    cur_dt_tuple = (y, mon, d, h, mi)
    mid_dt_tuple = (terms.mid_dt.year, terms.mid_dt.month, terms.mid_dt.day, terms.mid_dt.hour, terms.mid_dt.minute)
    mid_idx = (terms.mid_idx if cur_dt_tuple >= mid_dt_tuple else (terms.mid_idx - 2)) % 24
    woljang_idx = (11 - (mid_idx // 2)) % 12
    woljang_name = f"{JI[woljang_idx]}({JI_KR[woljang_idx]})장"

    shift = (woljang_idx - hour_ji_idx) % 12
    heaven_on = {earth: (earth + shift) % 12 for earth in range(12)}

    is_daytime = 5 <= h < 17
    guiren_heaven = (_GUIREN_DAY if is_daytime else _GUIREN_NIGHT)[day_gan]
    guiren_earth = (guiren_heaven - shift) % 12
    gen_dir = 1 if guiren_earth in (11, 0, 1, 2, 3, 4) else -1
    general_on: dict[int, tuple[str, str, str]] = {}
    for step, ginfo in enumerate(_TWELVE_GENERALS):
        h_pos = (guiren_heaven + step * gen_dir) % 12
        general_on[h_pos] = ginfo

    gan_jigong = _GAN_JIGONG[day_gan]
    k1_up = heaven_on[gan_jigong]
    k2_up = heaven_on[k1_up]
    k3_up = heaven_on[day_ji_idx]
    k4_up = heaven_on[k3_up]

    lessons = [
        {"name": "1과 (일간·나의 입장)", "bottom": f"{day_gan}({GAN_KR[day_gan_idx]})", "top": f"{JI[k1_up]}({JI_KR[k1_up]})", "general": general_on[k1_up][0], "grade": general_on[k1_up][1]},
        {"name": "2과 (나의 진행 흐름)", "bottom": f"{JI[k1_up]}({JI_KR[k1_up]})", "top": f"{JI[k2_up]}({JI_KR[k2_up]})", "general": general_on[k2_up][0], "grade": general_on[k2_up][1]},
        {"name": "3과 (상대·환경 입장)", "bottom": f"{day_ji}({JI_KR[day_ji_idx]})", "top": f"{JI[k3_up]}({JI_KR[k3_up]})", "general": general_on[k3_up][0], "grade": general_on[k3_up][1]},
        {"name": "4과 (환경의 변화)", "bottom": f"{JI[k3_up]}({JI_KR[k3_up]})", "top": f"{JI[k4_up]}({JI_KR[k4_up]})", "general": general_on[k4_up][0], "grade": general_on[k4_up][1]},
    ]

    chu, zhong, mo, keti_code, keti_desc = _resolve_liuren_sanchuan(
        day_gan_idx, day_ji_idx, shift, heaven_on, gan_jigong, k1_up, k2_up, k3_up, k4_up
    )

    km1, km2 = _xunkong_branches(so24.day_idx)
    kongwang_set = {km1, km2}

    cat_key = category if category in _LIUREN_CATEGORY_YONG else "general"
    cat_label, yong_liuqin_set, cat_yong_desc = _LIUREN_CATEGORY_YONG[cat_key]
    valid_personal = personal_day_gan if (personal_day_gan in GAN) else None
    personal_oh = _GAN_OH_NUM[GAN.index(valid_personal)] if valid_personal else day_gan_oh
    personal_basis = (
        f"내 사주 일간({valid_personal}) 기준 삼전 생극 대조 포함"
        if valid_personal else
        f"점시 일간({day_gan}) 기준 (내 사주 미연결)"
    )

    stage_defs = [
        ("초전 (시작·원인)", chu),
        ("중전 (진행·과정)", zhong),
        ("말전 (결말·결과)", mo),
    ]
    transmissions = []
    for stage_lbl, ji_val in stage_defs:
        lq_name, lq_plain = _liuqin_of(day_gan_oh, ji_val)
        is_kw = ji_val in kongwang_set
        g_name, g_grade, g_desc = general_on[ji_val]
        kw_note = " (공망이 걸려 일정이 지연되거나 조건이 바뀔 수 있어요)" if is_kw else ""
        transmissions.append({
            "stage": stage_lbl,
            "ji_idx": ji_val,
            "ji": f"{JI[ji_val]}({JI_KR[ji_val]})",
            "liuqin": lq_name,
            "liuqin_desc": lq_plain,
            "is_kongwang": is_kw,
            "general": g_name,
            "grade": g_grade,
            "desc": f"{lq_name}({lq_plain}) · {g_desc}{kw_note}",
        })

    yong_hits = [t["stage"].split(" ")[0] for t in transmissions if t["liuqin"] in yong_liuqin_set and not t["is_kongwang"]]
    good_cnt = sum(1 for t in transmissions if t["grade"] in ("대길", "길"))
    kw_cnt = sum(1 for t in transmissions if t["is_kongwang"])
    mo_rel_text, _ = _oh_relation_text(personal_oh, _JI_OH_NUM[mo], f"말전({JI[mo]}·{transmissions[2]['liuqin']})")
    health_note = " 건강 관련 내용은 참고용이며, 증상이 있으면 전문가와 상담하세요." if cat_key == "health" else ""
    wealth_note = " 재물 흐름은 참고 지표이며, 실제 계약·투자 조건을 함께 살피세요." if cat_key == "wealth" else ""

    if yong_hits and good_cnt >= 2 and kw_cnt == 0:
        flow_tone = f"{cat_yong_desc} 기운이 {', '.join(yong_hits)}에 살아 있어 전반적으로 순조롭게 전개되는 흐름이에요."
    elif kw_cnt > 0:
        flow_tone = "삼전 중 공망이 포함되어 초반 예상과 다르게 일정·조건이 바뀔 여지가 있으니 여유를 두고 점검하세요."
    else:
        flow_tone = f"{cat_yong_desc} 관점에서 속도를 조절하며 핵심 조건을 차례로 확인하면 안정적으로 풀리는 흐름이에요."

    basis_label = (
        f"{y}-{mon:02d}-{d:02d} {h:02d}:{mi:02d} (한국 시간 KST · 30분 시보정) · "
        f"월장가시({woljang_name}) · {'주귀인' if is_daytime else '야귀인'} · {keti_code}"
    )

    return {
        "method_id": "liuren-yuejiang-jiashi",
        "basis_label": basis_label,
        "datetime": f"{y}-{mon:02d}-{d:02d} {h:02d}:{mi:02d}",
        "timezone": "Asia/Seoul",
        "question": question.strip() or f"{cat_label} 사안의 전개와 결과",
        "category": cat_key,
        "category_label": cat_label,
        "personal_connected": bool(valid_personal),
        "personal_basis": personal_basis,
        "day_pillar": f"{day_gan}{day_ji}({GAN_KR[day_gan_idx]}{JI_KR[day_ji_idx]})",
        "hour_branch": f"{JI[hour_ji_idx]}({JI_KR[hour_ji_idx]})시",
        "woljang": woljang_name,
        "kongwang": [JI[km1], JI[km2]],
        "keti": keti_code,
        "keti_desc": keti_desc,
        "lessons": lessons,
        "transmissions": transmissions,
        "verdict": f"[{cat_label}] {keti_desc} {flow_tone} {mo_rel_text}{health_note}{wealth_note}",
        "disclaimer": "전통 대육임 구종법 규칙에 따른 참고용 해석이에요. 중요한 결정은 실제 조건과 함께 살펴보세요.",
    }


# ===========================================================================
# 5. 심리테스트 3종 (오행 에너지 유형 · 연애 스타일 · 재물·소비 심리)
# ===========================================================================
PSYCH_TESTS: list[dict[str, Any]] = [
    {
        "id": "oheng_energy",
        "title": "나의 오행 에너지 유형 테스트",
        "subtitle": "지금 내 마음속에서 가장 강하게 움직이는 다섯 가지 기운(목·화·토·금·수)을 알아보세요.",
        "duration": "약 1분 · 8문항",
        "questions": [
            {"q": "새로운 프로젝트나 모임이 시작될 때 나는?", "options": [
                {"label": "아이디어를 내며 성장 방향부터 그려본다", "key": "목"},
                {"label": "분위기를 띄우고 적극적으로 사람들을 모은다", "key": "화"},
                {"label": "전체가 안정적으로 굴러가도록 중간을 조율한다", "key": "토"},
                {"label": "목표와 규칙, 역할 분담을 깔끔하게 정리한다", "key": "금"},
                {"label": "상황을 조용히 관찰하며 핵심 전략을 세운다", "key": "수"},
            ]},
            {"q": "주말에 에너지가 가장 잘 충전되는 방식은?", "options": [
                {"label": "공원 산책이나 새로운 취미·배움 시작하기", "key": "목"},
                {"label": "친한 사람들과 맛있는 음식 먹으며 수다 떨기", "key": "화"},
                {"label": "집을 정돈하고 편안한 루틴대로 푹 쉬기", "key": "토"},
                {"label": "운동이나 밀린 일을 깔끔히 끝내고 성취감 느끼기", "key": "금"},
                {"label": "혼자 영화·독서·음악으로 조용히 생각 정리하기", "key": "수"},
            ]},
            {"q": "예상치 못한 문제가 생겼을 때 나의 첫 반응은?", "options": [
                {"label": "다른 돌파구나 새로운 대안부터 찾아본다", "key": "목"},
                {"label": "일단 빨리 부딪혀 보며 열정으로 해결한다", "key": "화"},
                {"label": "당황하지 않고 주변 사람들과 차분히 의논한다", "key": "토"},
                {"label": "원인을 냉정하게 분석하고 불필요한 요소를 자른다", "key": "금"},
                {"label": "한 발 물러서서 전체 흐름을 본 뒤 움직인다", "key": "수"},
            ]},
            {"q": "주변 사람들이 나에게 가장 자주 하는 칭찬은?", "options": [
                {"label": "추진력이 좋고 늘 성장하는 느낌이야", "key": "목"},
                {"label": "같이 있으면 밝고 에너지가 살아나", "key": "화"},
                {"label": "든든하고 믿음이 가서 편하게 의지하게 돼", "key": "토"},
                {"label": "일 처리가 깔끔하고 기준이 분명해서 좋아", "key": "금"},
                {"label": "생각이 깊고 핵심을 잘 짚어줘서 고마워", "key": "수"},
            ]},
            {"q": "내가 가장 스트레스를 받는 순간은?", "options": [
                {"label": "답답하게 묶여 아무것도 시도하지 못할 때", "key": "목"},
                {"label": "내 진심과 열정을 몰라주고 차갑게 반응할 때", "key": "화"},
                {"label": "주변 환경이 너무 급변해 중심이 흔들릴 때", "key": "토"},
                {"label": "약속과 원칙이 지켜지지 않고 애매하게 흘러갈 때", "key": "금"},
                {"label": "혼자 정리할 시간 없이 계속 시끄럽게 쫓길 때", "key": "수"},
            ]},
            {"q": "물건을 사거나 여행지를 고를 때 나의 기준은?", "options": [
                {"label": "새롭고 트렌디하며 영감을 주는 곳", "key": "목"},
                {"label": "화려하고 활기차며 사진이 잘 나오는 곳", "key": "화"},
                {"label": "검증되고 편안하며 실속 있는 곳", "key": "토"},
                {"label": "품질과 디테일이 완벽하고 깔끔한 곳", "key": "금"},
                {"label": "조용하고 분위기 있으며 여운이 남는 곳", "key": "수"},
            ]},
        ],
        "results": {
            "목": {"name": "성장하는 큰 나무형 (木)", "badge": "개척 · 기획 · 성장", "desc": "새로운 가능성을 발견하고 앞으로 뻗어 나가는 생명력이 강해요. 답답한 틀에 갇히기보다 스스로 배우고 도전할 때 가장 빛납니다.", "tip": "여러 일을 동시에 벌이기보다 핵심 목표 1~2개를 끝까지 키워내는 루틴을 만들어 보세요."},
            "화": {"name": "밝은 태양 리더형 (火)", "badge": "열정 · 표현 · 매력", "desc": "주변을 환하게 밝히는 따뜻한 에너지와 표현력이 돋보여요. 사람들과 소통하고 무대 앞에 설수록 기회가 빠르게 따라옵니다.", "tip": "에너지가 빠르게 오르는 만큼 하루 15분은 조용히 열기를 식히는 휴식 시간을 챙기세요."},
            "토": {"name": "든든한 대지 조율형 (土)", "badge": "신뢰 · 안정 · 중재", "desc": "흔들리지 않는 중심과 따뜻한 포용력으로 주변의 신뢰를 한 몸에 받아요. 장기적으로 자산을 지키고 팀을 단단하게 만드는 힘이 큽니다.", "tip": "남을 배려하느라 내 결정을 미루지 말고, 가끔은 가벼운 새로운 시도도 즐겨 보세요."},
            "금": {"name": "명쾌한 결단 전문가형 (金)", "badge": "원칙 · 완성도 · 결단", "desc": "군더더기 없는 판단력과 높은 완성도로 어떤 분야든 빠르게 전문성을 인정받아요. 약속과 기준이 분명해 큰 일을 맡기 좋은 타입입니다.", "tip": "스스로와 타인에게 세운 기준을 조금만 부드럽게 풀어주면 관계의 여유가 훨씬 커져요."},
            "수": {"name": "깊은 통찰 전략가형 (水)", "badge": "지혜 · 직관 · 유연함", "desc": "겉으로 드러나지 않는 본질을 꿰뚫어 보는 깊은 통찰력과 유연한 적응력을 지녔어요. 위기일수록 차분하게 해답을 찾아내는 힘이 뛰어납니다.", "tip": "머릿속으로 완벽히 정리될 때까지 기다리기보다, 70% 준비되면 바로 실행해 보세요."},
        },
    },
    {
        "id": "love_style",
        "title": "나의 연애 · 관계 스타일 테스트",
        "subtitle": "가까운 사람과 마음을 나누는 나의 진짜 패턴과 잘 맞는 파트너 유형을 확인해 보세요.",
        "duration": "약 1분 · 6문항",
        "questions": [
            {"q": "마음에 드는 사람이 생겼을 때 나는?", "options": [
                {"label": "먼저 대화를 걸고 솔직하게 호감을 표현한다", "key": "직진열정"},
                {"label": "천천히 시간을 두고 신뢰를 쌓으며 다가간다", "key": "안정신뢰"},
                {"label": "상대의 취향과 작은 변화를 세심하게 챙겨준다", "key": "섬세배려"},
                {"label": "서로의 일상을 존중하며 자연스럽게 가까워진다", "key": "독립존중"},
            ]},
            {"q": "연인이나 가까운 사람과 서운한 일이 생기면?", "options": [
                {"label": "그 자리에서 바로 솔직하게 말하고 풀어야 편하다", "key": "직진열정"},
                {"label": "감정을 가라앉힌 뒤 차분하게 대화를 요청한다", "key": "안정신뢰"},
                {"label": "상대가 상처받을까 봐 혼자 속으로 삭이는 편이다", "key": "섬세배려"},
                {"label": "잠시 각자 생각할 시간을 가진 뒤 정리해서 말한다", "key": "독립존중"},
            ]},
            {"q": "가장 행복함을 느끼는 데이트나 만남은?", "options": [
                {"label": "새로운 맛집·액티비티를 함께 즐기는 활기찬 시간", "key": "직진열정"},
                {"label": "익숙한 카페에서 미래 이야기를 나누는 편안한 시간", "key": "안정신뢰"},
                {"label": "서로의 하루를 세세히 들어주고 위로하는 따뜻한 시간", "key": "섬세배려"},
                {"label": "같은 공간에서 각자 좋아하는 일을 해도 편한 시간", "key": "독립존중"},
            ]},
            {"q": "상대에게 가장 중요하게 보는 매력 포인트는?", "options": [
                {"label": "밝은 에너지와 솔직한 애정 표현", "key": "직진열정"},
                {"label": "한결같은 태도와 약속을 지키는 책임감", "key": "안정신뢰"},
                {"label": "내 작은 감정 변화도 알아차려 주는 다정함", "key": "섬세배려"},
                {"label": "자기 분야가 뚜렷하고 서로의 영역을 존중하는 여유", "key": "독립존중"},
            ]},
            {"q": "관계에서 가장 지치게 만드는 상황은?", "options": [
                {"label": "반응이 미지근하고 마음을 숨길 때", "key": "직진열정"},
                {"label": "약속이 자주 바뀌고 예측이 안 될 때", "key": "안정신뢰"},
                {"label": "말투가 차갑거나 내 정성을 당연하게 여길 때", "key": "섬세배려"},
                {"label": "사소한 것까지 지나치게 간섭하고 구속할 때", "key": "독립존중"},
            ]},
            {"q": "내가 생각하는 이상적인 오래가는 관계란?", "options": [
                {"label": "시간이 지나도 설렘과 재미가 살아있는 관계", "key": "직진열정"},
                {"label": "어떤 어려움이 와도 든든한 내 편이 되어주는 관계", "key": "안정신뢰"},
                {"label": "말하지 않아도 마음을 따뜻하게 보듬어 주는 관계", "key": "섬세배려"},
                {"label": "서로의 성장을 응원하며 나란히 걸어가는 관계", "key": "독립존중"},
            ]},
        ],
        "results": {
            "직진열정": {"name": "솔직한 불꽃 표현형", "badge": "진심 · 활력 · 추진", "desc": "좋아하는 마음을 숨기지 않고 따뜻하게 표현해 관계에 활력을 불어넣는 타입이에요. 솔직하고 밝은 에너지가 큰 매력입니다.", "tip": "상대의 속도가 나보다 조금 느릴 때는 한 박자 여유를 두고 기다려 주면 관계가 더 깊어져요."},
            "안정신뢰": {"name": "든든한 평생 파트너형", "badge": "신뢰 · 일관성 · 안정", "desc": "한 번 마음을 열면 변함없는 믿음과 책임감으로 상대를 지키는 타입이에요. 시간이 지날수록 진가가 드러납니다.", "tip": "안정감 속에 가끔은 작은 깜짝 표현이나 데이트 변화를 더하면 설렘이 오래 유지돼요."},
            "섬세배려": {"name": "다정한 공감 힐러형", "badge": "배려 · 공감 · 정성", "desc": "상대의 작은 표정과 말투까지 세심하게 챙기며 깊은 정서적 유대감을 만드는 타입이에요. 함께 있으면 큰 위로를 줍니다.", "tip": "상대를 맞추느라 내 서운함을 숨기지 말고 '나는 이럴 때 고마워'처럼 부드럽게 먼저 알려 주세요."},
            "독립존중": {"name": "건강한 성장 동반자형", "badge": "존중 · 여유 · 성숙", "desc": "서로의 개인 시간과 가치관을 존중하며 성숙한 파트너십을 지향하는 타입이에요. 집착 없는 편안한 신뢰를 만듭니다.", "tip": "가끔은 논리보다 따뜻한 스킨십과 짧은 애정 표현을 더해주면 상대가 훨씬 큰 안도감을 느껴요."},
        },
    },
    {
        "id": "money_mind",
        "title": "나의 재물 · 소비 심리 테스트",
        "subtitle": "돈이 모이는 나의 무의식 습관과 재정 누수를 막는 맞춤 전략을 확인해 보세요.",
        "duration": "약 1분 · 6문항",
        "questions": [
            {"q": "예상치 못한 보너스나 여유 자금이 생기면?", "options": [
                {"label": "먼저 안전하게 저축·비상금 계좌로 옮긴다", "key": "안전축적"},
                {"label": "수익률이 좋은 투자처나 자산 배분을 살펴본다", "key": "전략투자"},
                {"label": "평소 갖고 싶던 물건이나 기분 좋은 경험에 쓴다", "key": "감성경험"},
                {"label": "내 역량을 키울 강의·도구·네트워킹에 투자한다", "key": "자기성장"},
            ]},
            {"q": "쇼핑할 때 나의 결제 스타일은?", "options": [
                {"label": "꼭 필요한지 며칠 고민하고 최저가까지 비교한다", "key": "안전축적"},
                {"label": "가성비와 향후 가치·활용도를 따져 합리적으로 산다", "key": "전략투자"},
                {"label": "마음에 쏙 들면 기분 전환 삼아 바로 결제하는 편이다", "key": "감성경험"},
                {"label": "시간을 아껴주거나 일의 효율을 높여주면 아끼지 않는다", "key": "자기성장"},
            ]},
            {"q": "재테크 정보를 접했을 때 나의 반응은?", "options": [
                {"label": "원금 손실 위험이 없는지부터 제일 먼저 확인한다", "key": "안전축적"},
                {"label": "데이터와 흐름을 분석해 분산 투자 계획을 세운다", "key": "전략투자"},
                {"label": "복잡한 숫자보다 주변에서 좋다는 이야기에 귀가 솔깃하다", "key": "감성경험"},
                {"label": "금융 투자보다 내 몸값과 사업 수입을 키우는 데 관심이 크다", "key": "자기성장"},
            ]},
            {"q": "지출이 평소보다 커지는 주된 이유는?", "options": [
                {"label": "큰 지출은 거의 없지만 가끔 가족·지인 챙길 때", "key": "안전축적"},
                {"label": "기회라고 생각한 투자나 큰 물건을 한 번에 결정할 때", "key": "전략투자"},
                {"label": "스트레스를 받거나 기분이 들뜰 때 소소한 소비가 쌓인다", "key": "감성경험"},
                {"label": "배움·장비·모임 등 더 나은 나를 위한 투자가 겹칠 때", "key": "자기성장"},
            ]},
            {"q": "내가 꿈꾸는 경제적 자유의 모습은?", "options": [
                {"label": "빚 없이 안정적인 현금과 내 집이 마련된 평온한 삶", "key": "안전축적"},
                {"label": "시스템과 자산이 스스로 수익을 만드는 여유로운 삶", "key": "전략투자"},
                {"label": "사랑하는 사람들과 원하는 여행·취미를 마음껏 즐기는 삶", "key": "감성경험"},
                {"label": "내 전문성과 브랜드로 원하는 일을 주도하며 버는 삶", "key": "자기성장"},
            ]},
            {"q": "통장 관리 방식으로 가장 끌리는 것은?", "options": [
                {"label": "자동이체로 매달 일정 금액을 무조건 묶어두기", "key": "안전축적"},
                {"label": "현금·적립식·성장 자산 비율을 정해 분기별 리밸런싱", "key": "전략투자"},
                {"label": "생활비와 즐거움 예산을 따로 떼어 죄책감 없이 쓰기", "key": "감성경험"},
                {"label": "수입 파이프라인을 2~3개로 늘려 현금흐름 키우기", "key": "자기성장"},
            ]},
        ],
        "results": {
            "안전축적": {"name": "단단한 금고 수호형", "badge": "안정 · 절약 · 실속", "desc": "불필요한 낭비를 줄이고 자산을 안전하게 지켜내는 힘이 탁월해요. 위기가 와도 쉽게 흔들리지 않는 단단한 재무 체력을 갖췄습니다.", "tip": "안전자산 비중을 유지하되, 여유 자금의 10~20%는 물가를 이기는 우량 적립식 자산으로 천천히 넓혀 보세요."},
            "전략투자": {"name": "기회 포착 전략가형", "badge": "분석 · 배분 · 확장", "desc": "돈의 흐름을 읽고 자산을 효율적으로 굴리는 감각이 뛰어나요. 장기적인 시야로 시스템을 만들수록 자산이 빠르게 불어납니다.", "tip": "확신이 설 때 비중을 한 번에 실기보다, 비상금 6개월치를 분리해 두고 분할 매수 원칙을 지켜 보세요."},
            "감성경험": {"name": "풍요로운 경험 향유형", "badge": "감성 · 활력 · 나눔", "desc": "돈을 단순한 숫자가 아니라 삶의 기쁨과 사람과의 추억으로 바꾸는 따뜻한 에너지가 있어요. 쓴 만큼 다시 버는 순환 감각도 좋습니다.", "tip": "월급날 '먼저 저축하고 남은 돈으로 즐기는' 자동이체 1개만 걸어두면 만족감과 저축을 동시에 잡을 수 있어요."},
            "자기성장": {"name": "몸값 상승 크리에이터형", "badge": "전문성 · 수입확장 · 도전", "desc": "절약보다 내 실력과 브랜드 가치를 키워 수입 파이프라인을 넓히는 데 강한 타입이에요. 본업과 부업에서 큰 돌파력을 보입니다.", "tip": "늘어난 수입이 그대로 생활비로 커지지 않도록 추가 수익의 절반은 자동 저축·투자 계좌로 보내 보세요."},
        },
    },
]


def get_psych_tests_meta() -> list[dict[str, Any]]:
    return [
        {
            "id": t["id"],
            "title": t["title"],
            "subtitle": t["subtitle"],
            "duration": t["duration"],
            "questions": t["questions"],
        }
        for t in PSYCH_TESTS
    ]


def score_psych_test(test_id: str, answers: list[str]) -> dict[str, Any]:
    test = next((t for t in PSYCH_TESTS if t["id"] == test_id), None)
    if not test:
        raise ValueError(f"알 수 없는 심리테스트입니다: {test_id}")
    counts: dict[str, int] = {}
    for a in answers:
        counts[a] = counts.get(a, 0) + 1
    top_key = max(counts.items(), key=lambda x: x[1])[0] if counts else next(iter(test["results"].keys()))
    res = dict(test["results"].get(top_key) or next(iter(test["results"].values())))
    res["soft_headline"] = f"{res['name']} 기질이 가장 뚜렷하게 나타나는 편이에요."
    total = max(1, len(answers))
    breakdown = [
        {"key": k, "name": test["results"][k]["name"], "percent": round(counts.get(k, 0) * 100 / total)}
        for k in test["results"].keys()
    ]
    breakdown.sort(key=lambda x: x["percent"], reverse=True)
    return {
        "test_id": test["id"],
        "test_title": test["title"],
        "top_key": top_key,
        "result": res,
        "breakdown": breakdown,
    }
