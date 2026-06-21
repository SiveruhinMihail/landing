import logging
from openai import OpenAI
from app.config import settings

logger = logging.getLogger(__name__)

class AiService:
    def __init__(self):
        self.api_key = settings.openai_api_key
        self.client = None
        if self.api_key:
            try:
                self.client = OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=self.api_key,
                )
                logger.info("OpenRouter client initialized")
            except Exception as e:
                logger.error(f"Failed to init OpenRouter client: {e}, using mock")

    def _get_sentiment_prompt(self, text: str) -> str:
        return f"""Определи тональность комментария пользователя. Ответь ровно одним словом: positive, negative или neutral.

Комментарий: {text}
Тональность:"""

    def _get_reply_prompt(self, name: str, text: str) -> str:
        return f"""Ты вежливый представитель службы поддержки разработчика. Пользователь {name} оставил комментарий:
"{text}"
Сгенерируй персонализированный ответ на русском языке, подтверждающий получение обращения и обещающий рассмотреть вопрос. Ответ должен быть коротким, до 100 слов."""

    def analyze_sentiment(self, text: str) -> str:
        if not self.client:
            return self._mock_sentiment()
        try:
            response = self.client.chat.completions.create(
                model=settings.ai_model,
                messages=[{"role": "user", "content": self._get_sentiment_prompt(text)}],
                temperature=0.3,
                max_tokens=10,
            )
            content = response.choices[0].message.content
            if not content:
                logger.warning("Empty AI sentiment response, falling back to neutral")
                return "neutral"
            result = content.strip().lower()
            if result in ("positive", "negative", "neutral"):
                logger.info(f"AI sentiment result: {result}")
                return result
            else:
                logger.warning(f"Unexpected sentiment response: {result}, falling back to neutral")
                return "neutral"
        except Exception as e:
            logger.error(f"AI sentiment failed: {e}, using mock")
            return self._mock_sentiment()

    def generate_reply(self, name: str, text: str) -> str:
        if not self.client:
            return self._mock_reply(name, text)
        try:
            response = self.client.chat.completions.create(
                model=settings.ai_model,
                messages=[{"role": "user", "content": self._get_reply_prompt(name, text)}],
                temperature=0.7,
                max_tokens=200,
            )
            content = response.choices[0].message.content
            if not content:
                logger.warning("Empty AI reply, using mock")
                return self._mock_reply(name, text)
            reply = content.strip()
            logger.info(f"AI reply generated ({len(reply)} chars)")
            return reply
        except Exception as e:
            logger.error(f"AI reply generation failed: {e}, using mock")
            return self._mock_reply(name, text)

    def _mock_sentiment(self) -> str:
        logger.info("AI sentiment: mock (neutral)")
        return "neutral"

    def _mock_reply(self, name: str, text: str) -> str:
        logger.info("AI reply: mock template")
        return f"Уважаемый(ая) {name}, спасибо за ваше обращение! Мы рассмотрим его в ближайшее время."