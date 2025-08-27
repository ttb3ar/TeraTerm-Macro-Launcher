#!/usr/bin/env python3
"""
Tera Term Macro Launcher
A simple GUI launcher for Tera Term .ttl macro files
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import subprocess
import os
import sys
from pathlib import Path

class TeraTermLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Tera Term Macro Launcher")
        self.root.geometry("500x350")
        
        # Default Tera Term executable path (adjust as needed)
        self.teraterm_path = self.find_teraterm_executable()
        
        # Store macro file paths
        self.macro_files = []
        
        self.create_widgets()
        self.load_default_macros()
        
    def find_teraterm_executable(self):
        """Try to find Tera Term executable in common locations"""
        common_paths = [
            r"C:\Program Files\teraterm\ttermpro.exe",
            r"C:\Program Files (x86)\teraterm\ttermpro.exe",
            r"C:\teraterm\ttermpro.exe"
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                return path
        
        return "ttermpro.exe"  # Assume it's in PATH
    
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Tera Term Macro Launcher", 
                               font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Tera Term path configuration
        ttk.Label(main_frame, text="Tera Term Executable:").grid(row=1, column=0, sticky=tk.W, pady=5)
        
        path_frame = ttk.Frame(main_frame)
        path_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        
        self.path_var = tk.StringVar(value=self.teraterm_path)
        path_entry = ttk.Entry(path_frame, textvariable=self.path_var, width=50)
        path_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        browse_btn = ttk.Button(path_frame, text="Browse", command=self.browse_teraterm)
        browse_btn.grid(row=0, column=1)
        
        path_frame.columnconfigure(0, weight=1)
        
        # Macro files section
        ttk.Label(main_frame, text="Macro Files:", font=("Arial", 12, "bold")).grid(
            row=3, column=0, sticky=tk.W, pady=(10, 5))
        
        # Listbox for macro files
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        self.macro_listbox = tk.Listbox(list_frame, height=6)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.macro_listbox.yview)
        self.macro_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.macro_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        # Buttons frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Add Macro", command=self.add_macro).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Remove Selected", command=self.remove_macro).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Launch Selected", command=self.launch_selected).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Launch All", command=self.launch_all).grid(row=0, column=3, padx=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
    
    def load_default_macros(self):
        """Load .ttl files from current directory"""
        current_dir = Path.cwd()
        ttl_files = list(current_dir.glob("*.ttl"))
        
        for ttl_file in ttl_files:
            self.add_macro_file(str(ttl_file))
    
    def browse_teraterm(self):
        """Browse for Tera Term executable"""
        filename = filedialog.askopenfilename(
            title="Select Tera Term Executable",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")]
        )
        if filename:
            self.path_var.set(filename)
            self.teraterm_path = filename
    
    def add_macro(self):
        """Add a macro file to the list"""
        filename = filedialog.askopenfilename(
            title="Select Tera Term Macro File",
            filetypes=[("Tera Term Language files", "*.ttl"), ("All files", "*.*")]
        )
        if filename:
            self.add_macro_file(filename)
    
    def add_macro_file(self, filepath):
        """Add a macro file to the internal list and UI"""
        if filepath not in self.macro_files:
            self.macro_files.append(filepath)
            filename = os.path.basename(filepath)
            self.macro_listbox.insert(tk.END, f"{filename} ({filepath})")
    
    def remove_macro(self):
        """Remove selected macro from the list"""
        selection = self.macro_listbox.curselection()
        if selection:
            index = selection[0]
            self.macro_listbox.delete(index)
            del self.macro_files[index]
    
    def launch_macro(self, macro_path):
        """Launch a single macro file"""
        teraterm_exe = self.path_var.get()
        
        if not os.path.exists(teraterm_exe):
            messagebox.showerror("Error", f"Tera Term executable not found: {teraterm_exe}")
            return False
        
        if not os.path.exists(macro_path):
            messagebox.showerror("Error", f"Macro file not found: {macro_path}")
            return False
        
        try:
            # Launch Tera Term with the macro file
            cmd = [teraterm_exe, "/M=" + macro_path]
            subprocess.Popen(cmd)
            return True
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch macro: {str(e)}")
            return False
    
    def launch_selected(self):
        """Launch the selected macro"""
        selection = self.macro_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a macro to launch.")
            return
        
        index = selection[0]
        macro_path = self.macro_files[index]
        
        if self.launch_macro(macro_path):
            messagebox.showinfo("Success", f"Launched: {os.path.basename(macro_path)}")
    
    def launch_all(self):
        """Launch all macros in the list"""
        if not self.macro_files:
            messagebox.showwarning("Warning", "No macros to launch.")
            return
        
        success_count = 0
        for macro_path in self.macro_files:
            if self.launch_macro(macro_path):
                success_count += 1
        
        messagebox.showinfo("Launch Complete", 
                          f"Successfully launched {success_count} out of {len(self.macro_files)} macros.")


def main():
    root = tk.Tk()
    app = TeraTermLauncher(root)
    root.mainloop()


if __name__ == "__main__":
    main()
