from __future__ import annotations

import copy

from contextpress.models import Conversation, Turn, clone_turn
from contextpress.normalizer import extract_text_for_processing
from contextpress.strategies.base import BaseStrategy
from contextpress.strategies.trim import _QUERY_SENTENCE, _best_sentence_score, _last_user_text
from contextpress.text_sim import tfidf_similarity_matrix
from contextpress.tools import preserve_structured_turn, tool_group_indices


def _threshold_for_aggr(aggressiveness: float) -> float:
    # 0.0 -> 0.95, 0.5 -> 0.82, 1.0 -> 0.70
    return 0.95 - float(aggressiveness) * 0.25


def _token_count(text: str) -> int:
    return len(text.split())


class RepetitionStrategy(BaseStrategy):
    def __init__(
        self,
        aggressiveness: float = 0.5,
        *,
        role_aware: bool = True,
        conv_type: str = "chat",
        **kwargs: object,
    ):
        super().__init__(aggressiveness, **kwargs)
        self.role_aware = role_aware
        self.conv_type = conv_type

    def _keep_for_question(self, turns: list[Turn], idx: int, query: str) -> bool:
        """On rag_doc, keep the question and the section it points at."""
        if self.conv_type != "rag_doc":
            return False
        for i in range(len(turns) - 1, -1, -1):
            if turns[i].role == "user":
                if idx == i:
                    return True
                break
        if not query.strip():
            return False
        text = extract_text_for_processing(turns[idx])
        return _best_sentence_score(text, query) >= _QUERY_SENTENCE

    def process(self, conversation: Conversation) -> Conversation:
        threshold = _threshold_for_aggr(self.aggressiveness)
        turns = conversation.turns
        indices_to_drop: set[int] = set()
        query = _last_user_text(turns) if self.conv_type == "rag_doc" else ""

        # Positions of non-system turns with their global index
        nst: list[tuple[int, Turn]] = [
            (i, t) for i, t in enumerate(turns) if not self._is_protected(t)
        ]

        def run_group(group: list[tuple[int, Turn]]) -> None:
            if len(group) < 2:
                return
            texts = []
            g_idx = []
            for gi, t in group:
                tx = extract_text_for_processing(t)
                if _token_count(tx) < 10:
                    continue
                texts.append(tx)
                g_idx.append(gi)
            if len(texts) < 2:
                return
            sim = tfidf_similarity_matrix(texts)
            if sim is None:
                return
            n = len(g_idx)
            for a in range(n):
                for b in range(a + 1, n):
                    if sim[a, b] > threshold:
                        ia, ib = g_idx[a], g_idx[b]
                        earlier, later = (ia, ib) if ia < ib else (ib, ia)
                        if self._keep_for_question(turns, earlier, query):
                            if self._keep_for_question(turns, later, query):
                                continue
                            drop = later
                        else:
                            drop = earlier
                        if preserve_structured_turn(turns[drop]):
                            continue
                        if len(tool_group_indices(turns, drop)) > 1:
                            continue
                        indices_to_drop.add(drop)

        if self.role_aware and self.conv_type != "rag_doc":
            user_group = [(i, t) for i, t in nst if t.role == "user"]
            asst_group = [(i, t) for i, t in nst if t.role == "assistant"]
            run_group(user_group)
            run_group(asst_group)
        else:
            run_group(nst)

        new_turns: list[Turn] = []
        for i, t in enumerate(turns):
            if i in indices_to_drop:
                continue
            new_turns.append(clone_turn(t))

        return Conversation(
            turns=new_turns,
            type=conversation.type,
            metadata=copy.deepcopy(conversation.metadata),
        )
