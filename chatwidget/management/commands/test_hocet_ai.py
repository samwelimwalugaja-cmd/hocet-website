from django.core.management.base import BaseCommand

from chatwidget.matching import find_best_match
from chatwidget.openai_utils import (
    DECLINE_EN,
    DECLINE_SW,
    build_context,
    build_system_prompt,
    detect_language,
    get_openai_response,
    load_knowledge_base,
)

SAMPLES = [
    "HOCET ni nini?",
    "What is HOCET?",
    "HOCET Secondary School ilianzishwa lini?",
    "Tell me about the school projects",
    "Nani alishinda kombe la dunia?",
    "Nifundishe kutengeneza chapati",
    "Who won the world cup?",
]


class Command(BaseCommand):
    help = "Test HOCET AI language detection, knowledge base and boundaries."

    def add_arguments(self, parser):
        parser.add_argument(
            "--message",
            help="Test one specific question instead of the built-in samples.",
        )
        parser.add_argument(
            "--live",
            action="store_true",
            help="Call the OpenAI API. Without this flag the command is a dry run.",
        )

    def handle(self, *args, **options):
        blocks = load_knowledge_base()
        self.stdout.write(f"Knowledge base entries loaded: {len(blocks)}")
        if not blocks:
            self.stderr.write("No knowledge base entries found. Check hocet_info.json.")
            return

        context = build_context(blocks)
        samples = [options["message"]] if options.get("message") else SAMPLES

        for message in samples:
            language = detect_language(message)
            decline = DECLINE_SW if language == "sw" else DECLINE_EN
            prompt = build_system_prompt(language, context)
            match, score = find_best_match(message, language=language)

            self.stdout.write("")
            self.stdout.write(f"Q [{language}]: {message}")
            self.stdout.write(f"Detected language: {language}")
            self.stdout.write(f"Decline rule in prompt: {decline in prompt}")
            self.stdout.write(
                f"Local FAQ match: {match.question if match else 'none'} ({score:.1f}%)"
            )

            if match is not None:
                self.stdout.write(f"A [{language}]: {match.answer}")
                continue

            if not options.get("live"):
                self.stdout.write("Dry run only. Add --live to call OpenAI.")
                continue

            try:
                reply = get_openai_response(message, language=language)
            except Exception as exc:
                self.stderr.write(f"API error: {exc}")
                continue
            self.stdout.write(f"A [{language}]: {reply}")
