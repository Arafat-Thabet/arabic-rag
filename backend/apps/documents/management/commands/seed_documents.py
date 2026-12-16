from django.core.management.base import BaseCommand

from apps.documents.services import reindex_documents


class Command(BaseCommand):
    help = 'Seed documents from data/docs and uploaded files (reindex all).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--files',
            nargs='+',
            help='Specific filenames to index (default: all from data/docs + uploaded)',
        )

    def handle(self, *args, **options):
        filenames = options.get('files')
        if filenames:
            self.stdout.write(f'Indexing specific files: {", ".join(filenames)}')
        else:
            self.stdout.write('Indexing all documents from data/docs and uploaded files...')

        result = reindex_documents(filenames)

        self.stdout.write(self.style.SUCCESS(
            f'Done: {result["files"]} files, {result["indexed"]} indexed, '
            f'{result["skipped"]} skipped, {result["chunks"]} chunks created.'
        ))
        for r in result['results']:
            status = 'SKIPPED' if r['skipped'] else 'INDEXED'
            self.stdout.write(f'  [{status}] {r["filename"]} — {r["chunks"]} chunks')
