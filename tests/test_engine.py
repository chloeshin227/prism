"""
게임 엔진 자동 점검 스크립트.

실행 방법 (저장소 맨 위 폴더에서):
    python tests/test_engine.py

점검 내용
  1. 모든 이벤트 선택지의 최소·최대·현금 조건을 동시에 지킬 수 있는가
  2. 3개 시장 × 여러 판을 무작위 비중으로 끝까지 돌려도 오류 없이 12개월이 끝나는가
  3. 종료 후 등급과 최종 자산이 정상 범위인가
"""
import os
import random
import sys

# tests 폴더 안에서 실행해도 core, data 패키지를 찾을 수 있게 경로 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import core.game as G
from data.events import EVENTS
from data.market import IDS
from data.scenarios import SCENARIOS


def check_event_limits():
    """이벤트 선택지마다 조건이 서로 모순되지 않는지 확인한다."""
    bad = 0
    for sid, events in EVENTS.items():
        for month, ev in events.items():
            for i, o in enumerate(ev["options"]):
                need = sum(o["min"].get(a, 0) for a in IDS)
                conflict = [a for a in IDS if o["min"].get(a, 0) > o["max"].get(a, 100)]
                if need > 100 - o["cash_min"] or conflict:
                    print(f"  [실패] {sid} {month}월 선택지 {i}: 지킬 수 없는 조건")
                    bad += 1
    return bad


def random_targets(mins, maxs, cash_min):
    """한도 안에서 5% 단위 무작위 비중을 만든다. 합계가 넘으면 최소 비중만 사용한다."""
    for _ in range(50):
        t = {a: random.choice(range(0, 101, 5)) for a in IDS}
        t = {a: min(max(t[a], mins.get(a, 0)), maxs.get(a, 100)) for a in IDS}
        if sum(t.values()) <= 100 - cash_min:
            return t
    return {a: mins.get(a, 0) for a in IDS}


def play_random_games(trials=30):
    """무작위로 끝까지 플레이하며 오류와 이상한 결과를 센다."""
    bad = 0
    for sid in SCENARIOS:
        for n in range(trials):
            G.choose_scenario(sid)
            g = G.get_game()
            for m in range(12):
                ev = EVENTS[sid].get(m)
                if ev:
                    G.answer_event(m, random.randrange(len(ev["options"])))
                mins, maxs, cash_min = G.limits_for(g, m)
                if not G.advance(random_targets(mins, maxs, cash_min)):
                    print(f"  [실패] {sid} {n}번째 판 {m}월: 진행이 거부됨")
                    bad += 1
            try:
                G.finalize(g)
                k = G.metrics(g)
                assert k["final"] > 0 and k["grade"] in "SABC"
            except Exception as e:  # 어떤 오류든 실패로 기록
                print(f"  [실패] {sid} {n}번째 판 정산 오류: {e!r}")
                bad += 1
    return bad


if __name__ == "__main__":
    random.seed(7)
    total = check_event_limits() + play_random_games()
    print("모든 점검 통과" if total == 0 else f"실패 {total}건")
    sys.exit(1 if total else 0)
