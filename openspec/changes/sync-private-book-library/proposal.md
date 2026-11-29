## Why
The books in `docs/books/` and the `book-library` skill are git-ignored, so they exist on one machine only. They are copyrighted or personal and must never reach git, GitHub or a container image.

## What Changes
- Add pinned rclone to the dev container, with its login in a per-machine volume.
- Add `scripts/books-sync push|pull` to copy the books and the skill to and from private cloud storage.
- Pull automatically on container creation when rclone is configured.

## Impact
- Affects the development container image, setup and how-to. Nothing is ever deleted by a sync.
