#!/usr/bin/env python3
"""Desktop OCR-to-clipboard tool for screenshots and image files.

MVP features:
- Open image file
- Paste image from clipboard (when supported)
- Optional drag-and-drop (if tkinterdnd2 is installed)
- Run offline OCR with Tesseract via pytesseract
- Show editable text and copy it to clipboard
"""

from __future__ import annotations

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageGrab, ImageOps
import pytesseract

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD  # type: ignore
except Exception:  # pragma: no cover - optional dependency
    DND_FILES = None
    TkinterDnD = None


SUPPORTED_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif", ".webp")


class OCRClipboardApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Image Text Copy Tool (Offline OCR)")
        self.root.geometry("900x650")

        self.current_image: Image.Image | None = None
        self.current_image_path: str | None = None
        self.status_var = tk.StringVar(value="Ready.")

        self._build_ui()
        self._bind_shortcuts()
        self._enable_optional_drag_drop()

    def _build_ui(self) -> None:
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill=tk.X)

        ttk.Button(top, text="Open Image…", command=self.open_image_dialog).pack(side=tk.LEFT)
        ttk.Button(top, text="Paste Screenshot", command=self.paste_image).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(top, text="Run OCR", command=self.run_ocr).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(top, text="Copy Text", command=self.copy_text).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(top, text="Clear", command=self.clear_text).pack(side=tk.LEFT, padx=(8, 0))

        self.drop_label = ttk.Label(
            self.root,
            text="Drop image here (if drag-and-drop is enabled), or click Open Image… / Paste Screenshot",
            anchor="center",
            padding=10,
            relief=tk.GROOVE,
        )
        self.drop_label.pack(fill=tk.X, padx=10)

        text_frame = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.text = tk.Text(text_frame, wrap=tk.WORD, undo=True)
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.text.yview)
        self.text.configure(yscrollcommand=scrollbar.set)

        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        status_bar = ttk.Label(self.root, textvariable=self.status_var, anchor=tk.W, padding=(10, 6))
        status_bar.pack(fill=tk.X)

    def _bind_shortcuts(self) -> None:
        self.root.bind("<Control-o>", lambda _: self.open_image_dialog())
        self.root.bind("<Control-v>", lambda _: self.paste_image())
        self.root.bind("<Control-r>", lambda _: self.run_ocr())
        self.root.bind("<Control-c>", lambda _: self.copy_text())

    def _enable_optional_drag_drop(self) -> None:
        """Enable drag-and-drop when tkinterdnd2 is available."""
        if DND_FILES is None:
            self.status_var.set("Ready. (Install tkinterdnd2 to enable drag-and-drop.)")
            return

        try:
            self.root.drop_target_register(DND_FILES)
            self.root.dnd_bind("<<Drop>>", self._on_drop)
            self.drop_label.configure(text="Drop image here, then click Run OCR.")
            self.status_var.set("Drag-and-drop enabled.")
        except Exception:
            self.status_var.set("Ready. (Drag-and-drop unavailable in this Tk build.)")

    def _on_drop(self, event: tk.Event) -> None:
        raw = event.data.strip()
        if raw.startswith("{") and raw.endswith("}"):
            raw = raw[1:-1]
        path = raw.split("}")[0].strip("{}")
        if not os.path.isfile(path):
            self.status_var.set("Dropped item is not a file.")
            return
        self.load_image(path)

    def open_image_dialog(self) -> None:
        path = filedialog.askopenfilename(
            title="Choose an image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp"), ("All files", "*.*")],
        )
        if path:
            self.load_image(path)

    def load_image(self, path: str) -> None:
        ext = os.path.splitext(path)[1].lower()
        if ext not in SUPPORTED_EXTENSIONS:
            messagebox.showerror("Unsupported file", f"Unsupported image type: {ext}")
            return

        try:
            image = Image.open(path)
            image.load()
        except Exception as exc:
            messagebox.showerror("Image load error", f"Could not load image:\n{exc}")
            return

        self.current_image = image
        self.current_image_path = path
        self.status_var.set(f"Loaded: {os.path.basename(path)}")

    def paste_image(self) -> None:
        try:
            grabbed = ImageGrab.grabclipboard()
        except Exception as exc:
            messagebox.showerror("Clipboard error", f"Could not read clipboard image:\n{exc}")
            return

        if isinstance(grabbed, Image.Image):
            self.current_image = grabbed
            self.current_image_path = None
            self.status_var.set("Pasted image from clipboard.")
            return

        if isinstance(grabbed, list) and grabbed:
            first = grabbed[0]
            if isinstance(first, str) and os.path.isfile(first):
                self.load_image(first)
                return

        messagebox.showinfo("No image", "No image found in clipboard.")

    def _preprocess_for_ocr(self, image: Image.Image) -> Image.Image:
        gray = ImageOps.grayscale(image)
        return gray

    def run_ocr(self) -> None:
        if self.current_image is None:
            messagebox.showinfo("No image", "Load or paste an image first.")
            return

        try:
            processed = self._preprocess_for_ocr(self.current_image)
            text = pytesseract.image_to_string(processed)
        except pytesseract.TesseractNotFoundError:
            messagebox.showerror(
                "Tesseract not found",
                "Tesseract OCR engine is not installed or not in PATH.\n"
                "Install Tesseract and retry.",
            )
            return
        except Exception as exc:
            messagebox.showerror("OCR error", f"Could not run OCR:\n{exc}")
            return

        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", text.strip())
        count = len(text.strip())
        self.status_var.set(f"OCR complete. Extracted {count} characters.")

    def copy_text(self) -> None:
        text = self.text.get("1.0", tk.END).strip()
        if not text:
            messagebox.showinfo("Nothing to copy", "No text available to copy.")
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.status_var.set("Text copied to clipboard.")

    def clear_text(self) -> None:
        self.text.delete("1.0", tk.END)
        self.status_var.set("Text cleared.")


def main() -> int:
    root = TkinterDnD.Tk() if TkinterDnD is not None else tk.Tk()
    app = OCRClipboardApp(root)
    _ = app
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
