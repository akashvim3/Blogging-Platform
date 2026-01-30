import os
from django.core.management.base import BaseCommand
from django.conf import settings
from blog.models import Post, Category, Profile


class Command(BaseCommand):
    help = 'Clean up orphaned media files'

    def handle(self, *args, **options):
        media_root = settings.MEDIA_ROOT
        orphaned_files = []

        # Get all media files
        for root, dirs, files in os.walk(media_root):
            for file in files:
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, media_root)

                # Check if file is referenced in database
                is_referenced = (
                        Post.objects.filter(featured_image=relative_path).exists() or
                        Category.objects.filter(image=relative_path).exists() or
                        Profile.objects.filter(avatar=relative_path).exists()
                )

                if not is_referenced and not relative_path.startswith('avatars/default'):
                    orphaned_files.append(file_path)

        if orphaned_files:
            self.stdout.write(f'Found {len(orphaned_files)} orphaned files:')
            for file_path in orphaned_files:
                self.stdout.write(f'  {file_path}')

            if input('Delete these files? (y/N): ').lower() == 'y':
                for file_path in orphaned_files:
                    os.remove(file_path)
                    self.stdout.write(f'Deleted: {file_path}')

                self.stdout.write(
                    self.style.SUCCESS(f'Cleaned up {len(orphaned_files)} orphaned files')
                )
        else:
            self.stdout.write(self.style.SUCCESS('No orphaned files found'))
