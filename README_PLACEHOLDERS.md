Placeholder images generator

Run the script to create placeholder images used by the app:

```powershell
python .\scripts\generate_placeholders.py
```

Files will be created under `imagens/teams/` with names like:
- `qatar-flag.svg`
- `qatar-logo.svg`
- `qatar-photo.jpg`
- `qatar-coach.jpg`
- `qatar-player-01.jpg` ... `qatar-player-15.jpg`

Notes:
- The script writes simple SVG content to files (including `.jpg` extension for convenience). Modern browsers will render the SVG content regardless of extension when served statically.
- If you prefer real photos, replace the generated files with actual images preserving the same filenames.
