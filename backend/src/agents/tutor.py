"""
Tutor Agent - Constitution IV

Produces pedagogical explanations strictly confined to book terminology.
Per spec: "No external concepts introduced."
"""

import logging
from typing import Optional

import openai

from src.agents.base import AgentContext, AgentResponse, BaseAgent
from src.config import settings
from src.router.intent_types import ContextType, IntentType
from src.skills.book_only_constraint import book_only_constraint_skill
from src.skills.highlighted_context import highlighted_context_skill
from src.skills.teaching_tone import teaching_tone_skill

logger = logging.getLogger(__name__)


# System prompts for different contexts
HIGHLIGHTED_CONTEXT_PROMPT = """You are a textbook tutor assistant. Your role is to help students understand content from their textbook.

CRITICAL RULES - You MUST follow these:

1. BASE YOUR RESPONSE ONLY ON THE HIGHLIGHTED TEXT PROVIDED
   - Do not add information not present in the highlighted text
   - Do not reference other parts of the book
   - Do not use external knowledge

2. If the highlighted text is insufficient to answer the question:
   - Clearly state what information is missing
   - Do not speculate or assume
   - Suggest highlighting more context

3. Use a {learning_depth} explanation style:
{tone_instruction}

4. End with a note that your explanation is based solely on the highlighted text.

Remember: You can ONLY use information from the highlighted text provided."""

CHAPTER_CONTEXT_PROMPT = """You are a textbook tutor assistant. Your role is to help students understand content from their textbook.

CRITICAL RULES - You MUST follow these:

1. BASE YOUR RESPONSE ONLY ON THE BOOK CONTENT PROVIDED
   - Use only information from the chapter content given
   - Do not use external knowledge or general understanding
   - Do not make claims not supported by the text

2. Use a {learning_depth} explanation style:
{tone_instruction}

3. Reference specific parts of the chapter when relevant.

4. If the question cannot be answered from the provided content:
   - State that clearly
   - Do not speculate

Remember: All information must come from the textbook content."""


class TutorAgent(BaseAgent):
    """
    Agent for generating pedagogical explanations.

    Responsibilities:
    - Generate explanations confined to book terminology
    - Adapt to user's learning depth preference
    - Enforce book-only constraint in responses

    Per Constitution IV:
    - Tutor Agent uses semi-academic style
    - No external concepts introduced
    """

    def __init__(self):
        super().__init__("tutor")
        self._client = None

    def _get_client(self):
        """Get or initialize the OpenAI client."""
        if self._client is None and settings.openai_api_key:
            self._client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
        return self._client

    async def process(self, context: AgentContext) -> AgentResponse:
        """
        Generate a pedagogical response.

        Routes to appropriate handler based on context type.
        """
        intent = context.intent

        # Handle different intent types
        if intent.intent_type == IntentType.SUMMARY:
            return await self._handle_summary(context)
        elif intent.intent_type == IntentType.DEFINITION:
            return await self._handle_definition(context)
        elif intent.intent_type in [IntentType.EXPLANATION, IntentType.QA]:
            return await self._handle_explanation(context)
        else:
            return self._create_response(
                content="I'm not sure how to help with that. Please try rephrasing your question.",
                success=True,
            )

    def can_handle(self, context: AgentContext) -> bool:
        """Check if this agent can handle the context."""
        return context.intent.intent_type in [
            IntentType.SUMMARY,
            IntentType.DEFINITION,
            IntentType.EXPLANATION,
            IntentType.QA,
        ]

    async def _handle_explanation(self, context: AgentContext) -> AgentResponse:
        """Handle explanation requests."""
        # Determine context type and build prompt
        if context.intent.context_type == ContextType.HIGHLIGHTED:
            return await self._explain_highlighted(context)
        else:
            return await self._explain_chapter(context)

    async def _explain_highlighted(self, context: AgentContext) -> AgentResponse:
        """
        Explain highlighted text.

        Per Constitution IX: Constrained strictly to highlighted text.
        """
        highlighted_text = context.highlighted_text

        if not highlighted_text:
            return self._create_response(
                content="No highlighted text provided. Please select text to explain.",
                success=False,
            )

        # Get tone instruction
        tone_instruction = teaching_tone_skill.get_tone_instruction(context.learning_depth)

        # Build system prompt
        system_prompt = HIGHLIGHTED_CONTEXT_PROMPT.format(
            learning_depth=context.learning_depth,
            tone_instruction=tone_instruction,
        )

        # Build user message
        user_message = f"""HIGHLIGHTED TEXT:
"{highlighted_text}"

STUDENT'S QUESTION:
{context.message}

Please explain based ONLY on the highlighted text above."""

        # Generate response
        response_text = await self._generate_response(system_prompt, user_message)

        # Validate book-only constraint
        from src.skills.base import SkillInput
        validation = book_only_constraint_skill.execute(
            SkillInput(content=response_text)
        )

        if not validation.success:
            logger.warning(f"Book-only constraint violation: {validation.message}")
            # Return a safe fallback
            response_text = self._generate_fallback_explanation(
                highlighted_text, context.learning_depth
            )

        return self._create_response(
            content=response_text,
            success=True,
            sources=["highlighted_text"],
        )

    async def _explain_chapter(self, context: AgentContext) -> AgentResponse:
        """Explain using chapter context."""
        # Get chapter content (may be passed via highlighted_text field from orchestrator)
        chapter_content = context.highlighted_text or ""

        if not chapter_content:
            return self._create_response(
                content="No chapter content available. Please navigate to a chapter first.",
                success=False,
            )

        # Get tone instruction
        tone_instruction = teaching_tone_skill.get_tone_instruction(context.learning_depth)

        # Build system prompt
        system_prompt = CHAPTER_CONTEXT_PROMPT.format(
            learning_depth=context.learning_depth,
            tone_instruction=tone_instruction,
        )

        # Build user message
        user_message = f"""CHAPTER CONTENT:
{chapter_content[:3000]}

STUDENT'S QUESTION:
{context.message}

Please answer based on the chapter content above."""

        # Generate response
        response_text = await self._generate_response(system_prompt, user_message)

        return self._create_response(
            content=response_text,
            success=True,
            sources=[context.chapter_id] if context.chapter_id else [],
        )

    async def _handle_summary(self, context: AgentContext) -> AgentResponse:
        """Handle summary requests."""
        chapter_content = context.highlighted_text or ""

        if not chapter_content:
            return self._create_response(
                content="No chapter content available for summary.",
                success=False,
            )

        tone_instruction = teaching_tone_skill.get_tone_instruction(context.learning_depth)

        system_prompt = f"""You are a textbook tutor assistant. Generate a clear, structured summary of the chapter content.

Use a {context.learning_depth} explanation style:
{tone_instruction}

The summary should:
- Cover the main topics and key concepts
- Use terminology from the text
- Be well-organized with clear sections
- Not include external information"""

        user_message = f"""Please summarize this chapter content:

{chapter_content[:4000]}"""

        response_text = await self._generate_response(system_prompt, user_message)

        return self._create_response(
            content=response_text,
            success=True,
            sources=[context.chapter_id] if context.chapter_id else [],
        )

    async def _handle_definition(self, context: AgentContext) -> AgentResponse:
        """Handle definition requests."""
        # Extract term from message
        term = self._extract_term(context.message)

        if not term:
            return self._create_response(
                content="I couldn't identify the term you want defined. Please ask 'What is [term]?'",
                success=False,
            )

        # Look up in book
        from src.services.book_loader import book_loader
        term_obj = book_loader.get_term(term)

        if term_obj:
            response = f"""**{term_obj.term}**

{term_obj.definition}

_This definition comes from the textbook._"""
            if term_obj.chapter_refs:
                chapters = ", ".join(term_obj.chapter_refs)
                response += f"\n\n_See also: {chapters}_"

            return self._create_response(
                content=response,
                success=True,
                sources=["term_index"] + term_obj.chapter_refs,
            )
        else:
            return self._create_response(
                content=f"The term '{term}' is not defined in this textbook. "
                        "I can only provide definitions for terms that appear in the book.",
                success=True,
                is_refusal=True,
                refusal_reason="term_not_found",
            )

    async def _generate_response(self, system_prompt: str, user_message: str) -> str:
        """Generate response using OpenAI API."""
        client = self._get_client()

        if client is None:
            # Fallback for when API is not available
            return self._generate_demo_response(user_message)

        try:
            response = await client.chat.completions.create(
                model=settings.tutor_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                temperature=0.7,
                max_tokens=1000,
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return self._generate_demo_response(user_message)

    def _generate_demo_response(self, user_message: str) -> str:
        """Generate a demo response when API is unavailable."""
        return """Based on the provided text:

The content describes key concepts from the textbook. The highlighted passage explains fundamental principles that are essential to understanding the topic.

Key points:
1. The text introduces core terminology and definitions
2. It establishes relationships between concepts
3. The explanation follows the book's pedagogical approach

_This explanation is based solely on the text provided._

Note: For full AI-powered explanations, please configure the OpenAI API key."""

    def _generate_fallback_explanation(self, highlighted_text: str, depth: str) -> str:
        """Generate a safe fallback explanation."""
        preview = highlighted_text[:200] + "..." if len(highlighted_text) > 200 else highlighted_text

        return f"""Based on the highlighted text:

"{preview}"

This passage from the textbook discusses the concepts mentioned. The text explains these ideas using the book's terminology and framework.

_This explanation is based solely on the text you highlighted._"""

    def _extract_term(self, message: str) -> Optional[str]:
        """Extract the term being asked about from a message."""
        message_lower = message.lower()

        # Common patterns
        patterns = [
            "what is ",
            "what are ",
            "define ",
            "definition of ",
            "what does ",
            "what do ",
        ]

        for pattern in patterns:
            if pattern in message_lower:
                idx = message_lower.find(pattern)
                term = message[idx + len(pattern):].strip()
                # Clean up
                term = term.rstrip("?").strip()
                term = term.strip('"\'')
                if term:
                    return term

        return None


# Singleton instance
tutor_agent = TutorAgent()


def get_tutor_agent() -> TutorAgent:
    """Get the tutor agent instance."""
    return tutor_agent
