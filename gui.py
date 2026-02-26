import os
import compressor
import tkinter as tk
from tkinter import messagebox
import tkinterdnd2 as dnd


class PDFCompressorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Compressor")
        self.root.geometry("400x200")

        # Label to show dropped file
        self.label = tk.Label(root, text="Drag and drop a PDF here", width=40, height=4, relief="ridge")
        self.label.pack(pady=20)

        # Enable drag-and-drop
        self.label.drop_target_register(dnd.DND_FILES)
        self.label.dnd_bind('<<Drop>>', self.on_drop)

        # Compress button
        self.compress_btn = tk.Button(root, text="Compress", command=self.compress_file, state=tk.DISABLED)
        self.compress_btn.pack(pady=10)

        self.file_path = None

    def on_drop(self, event):
        # Take the first file only
        file_path = event.data.strip('{}')  # Remove braces added by TkinterDnD
        if file_path.lower().endswith(".pdf"):
            self.file_path = file_path
            self.label.config(text=f"File: {file_path.split('/')[-1]}")
            self.compress_btn.config(state=tk.NORMAL)
        else:
            messagebox.showerror("Invalid file", "Please drop a PDF file.")
            self.file_path = None
            self.compress_btn.config(state=tk.DISABLED)

    def getFilename(self, path: str):
        """Grab the filename at the end of a Windows filepath."""
        return path.replace('/', '\\').split('\\')[-1]
    
    def compress_file(self):
        if not self.file_path:
            messagebox.showwarning("No file", "No file to compress.")
            return
        if compressor.run(self.file_path):
            messagebox.showinfo("Compression completed", f"{os.path.basename(self.file_path)}")