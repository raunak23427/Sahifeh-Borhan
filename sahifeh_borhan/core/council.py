"""Hierarchical 7-Agent Nahj al-Balagha Cognitive Council (نفس دیجیتال نهج‌البلاغه)."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import time
from typing import Any, Dict, Iterator, List, Optional, Tuple

from .knowledge import AGENT_EN_ROLES, NahjKnowledgeBase
from .providers import PROVIDER_PRESETS, ProviderConfig, UniversalLLMClient


@dataclass
class AgentPerspective:
    agent_id: int
    role_fa: str
    role_en: str
    score: float
    reflection: str


@dataclass
class CouncilResponse:
    question: str
    answer: str
    tone: str
    provider: str
    model: str
    trace: List[int]
    activated_edges: List[Tuple[int, int]]
    agent_scores: Dict[int, float]
    perspectives: List[AgentPerspective] = field(default_factory=list)
    citations: List[Dict[str, Any]] = field(default_factory=list)
    elapsed_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "question": self.question,
            "answer": self.answer,
            "tone": self.tone,
            "provider": self.provider,
            "model": self.model,
            "trace": self.trace,
            "activated_edges": [[a, b] for a, b in self.activated_edges],
            "agent_scores": self.agent_scores,
            "perspectives": [
                {
                    "agent_id": p.agent_id,
                    "role_fa": p.role_fa,
                    "role_en": p.role_en,
                    "score": p.score,
                    "reflection": p.reflection,
                }
                for p in self.perspectives
            ],
            "citations": self.citations,
            "elapsed_ms": self.elapsed_ms,
        }


class SahifehCouncil:
    """Orchestrates multi-perspective hierarchical reasoning rooted in Nahj al-Balagha."""

    def __init__(self, kb: Optional[NahjKnowledgeBase] = None) -> None:
        self.kb = kb or NahjKnowledgeBase()

    def route_tree(self, question: str) -> Tuple[List[int], List[Tuple[int, int]], Dict[int, float]]:
        """Select the active specialist branches of the 7-agent cognitive tree bottom-up."""
        scores = self.kb.score_agents(question)
        # Pick top leaf specialists (4..7) or mid-level branches (2, 3)
        leaf_ids = [4, 5, 6, 7]
        ranked_leaves = sorted(leaf_ids, key=lambda x: scores.get(x, 0.0), reverse=True)
        selected_leaves = [aid for aid in ranked_leaves[:2] if scores.get(aid, 0.0) > 0.0]

        activated_nodes: List[int] = []
        edges: List[Tuple[int, int]] = []

        # Activate parent branches for chosen leaves
        parents_needed = set()
        for leaf in selected_leaves:
            parent = 2 if leaf in (4, 5) else 3
            parents_needed.add(parent)
            activated_nodes.append(leaf)
            edges.append((parent, leaf))

        # If no leaf scored positively, activate the highest scoring mid-level branch (2 or 3)
        if not parents_needed:
            best_mid = 2 if scores.get(2, 0.0) >= scores.get(3, 0.0) else 3
            parents_needed.add(best_mid)

        for mid in sorted(parents_needed):
            if mid not in activated_nodes:
                activated_nodes.append(mid)
            edges.append((1, mid))

        activated_nodes.append(1)
        return activated_nodes, edges, scores

    def _build_agent_system_prompt(self, agent_id: int, tone: str) -> str:
        tone_key = "seriously" if tone == "youth" else str(agent_id)
        entry = self.kb.tone_prompts.get(tone_key) or self.kb.tone_prompts.get(str(agent_id)) or {}
        sys_p = entry.get(
            "system_prompt",
            "با اتکای عمیق به معارف اصیل نهج‌البلاغه و تحلیل دقیق لغوی، روانشناختی و حقوقی به پرسش پاسخ بده.",
        )
        tone_p = entry.get(
            "tone_prompt",
            "با لحنی حکیمانه، محترمانه، مستند و الهام‌بخش پاسخ بده.",
        )
        role_fa = self.kb.structure.get(str(agent_id), {}).get("role", f"عامل {agent_id}")
        mode_note = (
            "لحن صمیمی، روشن و قابل‌ارتباط با نسل جوان امروز ایران داشته باش اما اصالت و استناد به نهج‌البلاغه را حفظ کن."
            if tone == "youth"
            else "با وقار، متانت و ساختار حکیمانه پاسخ بده و کلام را با آیه یا فرازی اصیل از نهج‌البلاغه آغاز کن."
        )
        return (
            f"تو «صحیفه برهان» (نفس دیجیتال نهج‌البلاغه) در نقش تخصصی «{role_fa}» هستی.\n"
            f"مأموریت: {sys_p}\n"
            f"سبک و لحن: {tone_p}\n"
            f"راهنمای لحن انتخابی ({tone}): {mode_note}\n"
            "همیشه پاسخ را به زبان فارسی فصیح (یا به زبان سوال کاربر در صورت انگلیسی بودن) و مستند به متن عربی و ترجمه نهج‌البلاغه ارائه بده."
        )

    def _synthesize_offline(
        self,
        question: str,
        trace: List[int],
        scores: Dict[int, float],
        citations: List[Dict[str, Any]],
        tone: str,
    ) -> Tuple[str, List[AgentPerspective]]:
        perspectives: List[AgentPerspective] = []
        for aid in trace:
            if aid == 1:
                continue
            role_fa = self.kb.structure.get(str(aid), {}).get("role", f"عامل {aid}")
            role_en = AGENT_EN_ROLES.get(aid, role_fa)
            node_cits = [c for c in citations if c["agent_id"] == aid]
            if node_cits:
                c0 = node_cits[0]
                refl = (
                    f"بر پایه {c0['category']} {c0['number']} نهج‌البلاغه («{c0['arabic_text']}» — {c0['persian_translation']})، "
                    f"دیدگاه {role_fa}: " + ("؛ ".join(c0["insights"][:2]) or c0["persian_translation"])
                )
            else:
                refl = f"تحلیل تخصصی {role_fa} در چارچوب منظومه حکمت، عدالت و کرامت انسانی در نهج‌البلاغه."
            perspectives.append(AgentPerspective(aid, role_fa, role_en, scores.get(aid, 0.0), refl))

        greeting = (
            "سلام رفیق! بیایید با هم ببینیم روح زنده نهج‌البلاغه و منظومه فکری امیرالمؤمنین (ع) درباره دغدغه تو چه می‌گوید:"
            if tone == "youth"
            else "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ — عَلِیٌّ مَعَ الْحَقِّ وَالْحَقُّ مَعَ عَلِیٍّ\n\nدر پرتو معارف اصیل نهج‌البلاغه و جمع‌بندی شورای حکمت صحیفه برهان:"
        )

        lines = [greeting, ""]
        if citations:
            top = citations[0]
            lines.append(f"📜 **استناد محوری ({top['category']} {top['number']}):**")
            lines.append(f"> «{top['arabic_text']}»")
            lines.append(f"> ترجمه: {top['persian_translation']}")
            lines.append("")

        if perspectives:
            lines.append("🧭 **جمع‌بندی دیدگاه‌های تخصصی شورای صحیفه برهان:**")
            for p in perspectives:
                lines.append(f"- **{p.role_fa}:** {p.reflection}")
            lines.append("")

        lines.append(
            "✨ *(حالت آفلاین گراف دانش نهج‌البلاغه فعال است — برای استدلال زبانی عمیق‌تر می‌توانید هر API Key ابری یا مدل محلی Ollama / vLLM را در تنظیمات متصل کنید.)*"
        )
        return "\n".join(lines), perspectives

    def ask(
        self,
        question: str,
        provider_config: Optional[ProviderConfig] = None,
        tone: str = "classical",
        multi_step: bool = True,
    ) -> CouncilResponse:
        t0 = time.perf_counter()
        cfg = (provider_config or ProviderConfig(provider="offline")).resolved()
        preset = PROVIDER_PRESETS.get(cfg.provider, PROVIDER_PRESETS["custom"])

        trace, edges, scores = self.route_tree(question)
        citations = self.kb.search_citations(question, agent_ids=trace, limit=5)

        if preset.protocol == "offline":
            answer, perspectives = self._synthesize_offline(question, trace, scores, citations, tone)
            return CouncilResponse(
                question=question,
                answer=answer,
                tone=tone,
                provider="offline",
                model=cfg.model,
                trace=trace,
                activated_edges=edges,
                agent_scores=scores,
                perspectives=perspectives,
                citations=citations,
                elapsed_ms=round((time.perf_counter() - t0) * 1000, 2),
            )

        client = UniversalLLMClient(cfg)
        system, user, perspectives = self._synthesis_prompts(
            client, question, tone, multi_step, trace, scores, citations
        )
        final_answer = client.complete(system, user)
        return CouncilResponse(
            question=question,
            answer=final_answer,
            tone=tone,
            provider=cfg.provider,
            model=cfg.model,
            trace=trace,
            activated_edges=edges,
            agent_scores=scores,
            perspectives=perspectives,
            citations=citations,
            elapsed_ms=round((time.perf_counter() - t0) * 1000, 2),
        )

    def stream_answer(
        self, question: str, provider_config: ProviderConfig,
        tone: str = "classical", multi_step: bool = True,
    ) -> Iterator[str]:
        """Only the final synthesis is public, not intermediate specialist replies."""
        client = UniversalLLMClient(provider_config)
        if client.preset.protocol == "offline":
            yield self.ask(question, provider_config, tone, multi_step).answer
            return
        trace, _, scores = self.route_tree(question)
        citations = self.kb.search_citations(question, agent_ids=trace, limit=5)
        system, user, _ = self._synthesis_prompts(
            client, question, tone, multi_step, trace, scores, citations
        )
        yield from client.stream_generate(system, user)

    def _synthesis_prompts(
        self, client: UniversalLLMClient, question: str, tone: str, multi_step: bool,
        trace: List[int], scores: Dict[int, float], citations: List[Dict[str, Any]],
    ) -> Tuple[str, str, List[AgentPerspective]]:
        perspectives: List[AgentPerspective] = []
        # Bottom-up specialist deliberations (if multi_step enabled)
        specialist_ids = [aid for aid in trace if aid != 1]
        if multi_step:
            for aid in specialist_ids[:2]:
                role_fa = self.kb.structure.get(str(aid), {}).get("role", f"عامل {aid}")
                role_en = AGENT_EN_ROLES.get(aid, role_fa)
                sys_p = self._build_agent_system_prompt(aid, tone)
                ctx = json.dumps(self.kb.knowledges.get(aid, {}), ensure_ascii=False)[:6000]
                user_p = f"دانش تخصصی نهج‌البلاغه:\n{ctx}\n\nپرسش کاربر:\n{question}\n\nلطفاً دیدگاه تخصصی و مستند خود را در ۳ تا ۵ جمله ارائه بده."
                refl = client.complete(sys_p, user_p)
                perspectives.append(AgentPerspective(aid, role_fa, role_en, scores.get(aid, 0.0), refl))

        # Grand Synthesizer (Agent 1) integrates all specialist perspectives + grounded citations
        synth_sys = self._build_agent_system_prompt(1, tone)
        persp_block = "\n".join(f"- دیدگاه {p.role_fa}: {p.reflection}" for p in perspectives) or "—"
        cits_block = json.dumps(citations[:3], ensure_ascii=False, indent=2)
        synth_user = (
            f"استنادات مستقیم از پایگاه دانش نهج‌البلاغه:\n{cits_block}\n\n"
            f"دیدگاه‌های مشاوران تخصصی درخت صحیفه برهان:\n{persp_block}\n\n"
            f"پرسش کاربر:\n{question}\n\n"
            "لطفاً پاسخی جامع، روشن، عمیق و مستند به نهج‌البلاغه ارائه بده."
        )
        return synth_sys, synth_user, perspectives
