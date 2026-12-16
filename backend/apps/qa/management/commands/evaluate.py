import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.qa.services.evaluation import run_evaluation


class Command(BaseCommand):
    help = "Evaluate retrieval against the Sanad Arabic question set."

    def add_arguments(self, parser):
        parser.add_argument("--questions", type=Path, default=settings.SANAD_EVAL_QUESTIONS)
        parser.add_argument("--output", type=Path)
        parser.add_argument("--fail-on-error", action="store_true")

    def handle(self, *args, **options):
        report = run_evaluation(options["questions"])
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        if options["output"]:
            options["output"].write_text(rendered + "\n", encoding="utf-8")
        self.stdout.write(rendered)
        if options["fail_on_error"] and report["correct"] != report["total"]:
            raise CommandError("Evaluation failed.")
