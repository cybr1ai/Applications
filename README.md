# Image Text Copy Tool (Offline Desktop OCR)

A lightweight desktop app to extract text from screenshots or image files, edit it, and copy it to your clipboard.

## Why this matches your Option A MVP

- Desktop app (native feel via Tkinter)
- Offline OCR (Tesseract through `pytesseract`)
- Copy to clipboard built into OS via Tkinter clipboard API
- MVP flow:
  - Open image file or paste screenshot
  - Run OCR locally
  - Edit text
  - Copy text

## Features

- **Open image** (`Ctrl+O`)
- **Paste screenshot/image from clipboard** (`Ctrl+V`)
- **Run OCR** (`Ctrl+R`)
- **Copy extracted text** (`Ctrl+C`)
- **Editable text area** before copying
- Optional drag-and-drop support with `tkinterdnd2`

## Install

1. Install Python 3.10+
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Install **Tesseract OCR** engine:

- Windows: install from UB Mannheim or official package and ensure `tesseract.exe` is on PATH
- macOS (Homebrew): `brew install tesseract`
- Linux (Debian/Ubuntu): `sudo apt install tesseract-ocr`

## Run

```bash
python app.py
```

## Notes

- If drag-and-drop doesn't work, install `tkinterdnd2` and relaunch.
- Clipboard image paste support can vary by platform/window manager.
- For best OCR quality, use high-contrast screenshots.
