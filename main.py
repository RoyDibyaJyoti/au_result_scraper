"""Main GUI Application - Standard Tkinter (MacOS Compatible - Professional UI)"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk
import threading
import os
import pandas as pd
from datetime import datetime
import config
from data_extractor import extract_from_html_file
from pdf_generator import MarksheetPDFGenerator
from analytics import ResultAnalytics
import traceback

# Attempt to import pypdf for merging PDFs (Optional dependency)
try:
    from pypdf import PdfReader, PdfWriter
    HAS_PYPDF = True
except ImportError:
    PdfReader = None
    PdfWriter = None
    HAS_PYPDF = False


class AUResultApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Andhra University Result Scraper & Analyzer")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 600)
        
        # Enhanced Color Themes with Better Contrast
        self.themes = {
            'dark': {
                'bg_main': '#1a1a2e',
                'bg_panel': '#16213e',
                'bg_input': '#0f3460',
                'bg_header': '#0f3460',
                'bg_button_primary': '#e94560',
                'bg_button_success': '#00d9a0',
                'bg_button_danger': '#ff4757',
                'bg_button_hover': '#ff6b81',
                'fg_text': '#eaeaea',
                'fg_button_text': '#ffffff',
                'fg_dim': '#a0a0a0',
                'border': '#1f4068',
                'log_fg': '#00fff5',
                'stats_fg': '#00d9a0',
                'tab_bg': '#1a1a2e',
                'progress_trough': '#0f3460',
                'accent': '#e94560'
            },
            'light': {
                'bg_main': '#f5f6fa',
                'bg_panel': '#ffffff',
                'bg_input': '#dfe4ea',
                'bg_header': '#2f3640',
                'bg_button_primary': '#3742fa',
                'bg_button_success': '#2ed573',
                'bg_button_danger': '#ff4757',
                'bg_button_hover': '#5352ed',
                'fg_text': '#2f3640',
                'fg_button_text': '#ffffff',
                'fg_dim': '#747d8c',
                'border': '#ced6e0',
                'log_fg': '#3742fa',
                'stats_fg': '#2ed573',
                'tab_bg': '#f1f2f6',
                'progress_trough': '#dfe4ea',
                'accent': '#3742fa'
            }
        }
        
        self.current_theme = 'dark'
        self.colors = self.themes['dark']

        self.root.configure(bg=self.colors['bg_main'])
        self._configure_styles()
        
        # Variables
        self.scraper = None
        self.is_scraping = False
        self.results_data = []
        self.captcha_image = None
        self.captcha_event = threading.Event()
        self.captcha_value = None
        self.current_captcha_reg = None
        
        # Update 1: Store current notice info for folder naming
        self.current_notice_index = None
        self.current_notice_name = "Results"
        
        # Entry variables
        self.start_reg_entry = None
        self.end_reg_entry = None
        self.notice_index_entry = None
        
        # Theme toggle button reference
        self.theme_btn = None
        
        # Update 1: Map Notice Index to Friendly Names
        self.NOTICE_TITLES = {
            1: "1-1 Regular Students",
            2: "1-2 Regular Students",
            3: "2-1 Regular Students",
            4: "2-2 Regular Students",
            5: "3-1 Regular Students",
            6: "3-2 Regular Students",
            41: "1-1 Supplementary",
            42: "1-2 Supplementary",
            43: "2-1 Supplementary",
            44: "2-2 Supplementary",
            45: "3-1 Supplementary",
            46: "3-2 Supplementary",
        }
        
        self._create_ui()
        
        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _configure_styles(self):
        """Configure ttk styles for a modern look"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TFrame', background=self.colors['bg_main'])
        style.configure('Card.TFrame', background=self.colors['bg_panel'])
        style.configure('TLabel', background=self.colors['bg_main'], foreground=self.colors['fg_text'])
        style.configure('Header.TLabel', background=self.colors['bg_header'], foreground='white', font=('Helvetica', 18, 'bold'))
        style.configure('Panel.TLabel', background=self.colors['bg_panel'], foreground=self.colors['fg_text'])
        style.configure('Title.TLabel', background=self.colors['bg_panel'], foreground=self.colors['fg_text'], font=('Helvetica', 13, 'bold'))
        style.configure('TEntry', padding=5, font=('Helvetica', 11))
        style.configure('TButton', padding=10, font=('Helvetica', 11, 'bold'))
        
        style.configure('Horizontal.TProgressbar', 
                        background=self.colors['accent'], 
                        troughcolor=self.colors['progress_trough'],
                        borderwidth=0,
                        lightcolor=self.colors['accent'],
                        darkcolor=self.colors['accent'])
        
        style.configure('TNotebook', background=self.colors['bg_main'], borderwidth=0)
        style.configure('TNotebook.Tab', 
                        background=self.colors['bg_panel'], 
                        foreground=self.colors['fg_dim'],
                        padding=[15, 10],
                        font=('Helvetica', 11, 'bold'))
        style.map('TNotebook.Tab',
                  background=[('selected', self.colors['bg_header'])],
                  foreground=[('selected', 'white')])

    def _create_ui(self):
        """Create main UI"""
        # Header with theme toggle
        header_frame = tk.Frame(self.root, bg=self.colors['bg_header'], height=70)
        header_frame.pack(fill='x', side='top')
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🎓 Andhra University Result Scraper",
            font=('Helvetica', 22, 'bold'),
            bg=self.colors['bg_header'],
            fg='white'
        )
        title_label.pack(pady=15)
        
        # Theme toggle button
        self.theme_btn = tk.Button(
            header_frame,
            text="🌙 Dark",
            command=self._toggle_theme,
            bg=self.colors['bg_header'],
            fg='white',
            font=('Helvetica', 11, 'bold'),
            relief='raised',
            borderwidth=2,
            cursor='hand2',
            padx=15,
            pady=5
        )
        self.theme_btn.place(x=1050, y=20)
        
        # Main content area
        main_frame = tk.Frame(self.root, bg=self.colors['bg_main'])
        main_frame.pack(fill='both', expand=True)
        
        # Left panel - Controls (SCROLLABLE)
        left_panel = tk.Frame(main_frame, bg=self.colors['bg_panel'], width=340)
        left_panel.pack(side='left', fill='both', padx=0, pady=0)
        left_panel.pack_propagate(False)
        
        sep = tk.Frame(main_frame, bg=self.colors['border'], width=1)
        sep.pack(side='left', fill='y')
        
        self._create_scrollable_control_panel(left_panel)
        
        # Right panel - Display (SCROLLABLE)
        right_panel = tk.Frame(main_frame, bg=self.colors['bg_main'])
        right_panel.pack(side='right', fill='both', expand=True, padx=20, pady=20)
        
        self._create_display_panel(right_panel)
        
        # Bottom Progress Bar (Full Width)
        self._create_bottom_progress_bar()

    def _toggle_theme(self):
        """Toggle between light and dark mode"""
        if self.current_theme == 'dark':
            self.current_theme = 'light'
            self.colors = self.themes['light']
            if self.theme_btn is not None:
                self.theme_btn.configure(text="☀️ Light")
        else:
            self.current_theme = 'dark'
            self.colors = self.themes['dark']
            if self.theme_btn is not None:
                self.theme_btn.configure(text="🌙 Dark")
        
        self._apply_theme()

    def _apply_theme(self):
        """Apply current theme to all widgets"""
        self.root.configure(bg=self.colors['bg_main'])
        self._configure_styles()
        
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame) and widget.cget('height') == 70:
                widget.configure(bg=self.colors['bg_header'])
                for child in widget.winfo_children():
                    if isinstance(child, tk.Label):
                        child.configure(bg=self.colors['bg_header'])
                    elif isinstance(child, tk.Button):
                        child.configure(bg=self.colors['bg_header'])
        
        self._update_widget_colors(self.root)
        
        if hasattr(self, 'log_text'):
            self.log_text.configure(bg=self.colors['tab_bg'], fg=self.colors['log_fg'])
        if hasattr(self, 'stats_text'):
            self.stats_text.configure(bg=self.colors['tab_bg'], fg=self.colors['stats_fg'])
        if hasattr(self, 'captcha_tab'):
            self.captcha_tab.configure(bg=self.colors['tab_bg'])
            for child in self.captcha_tab.winfo_children():
                self._update_widget_colors(child)
        
        # Update buttons with theme colors (but keep relief and borderwidth)
        if hasattr(self, 'start_btn'):
            self.start_btn.configure(bg=self.colors['bg_button_success'], fg=self.colors['fg_button_text'])
        if hasattr(self, 'stop_btn'):
            self.stop_btn.configure(bg=self.colors['bg_button_danger'], fg=self.colors['fg_button_text'])

    def _update_widget_colors(self, widget):
        """Recursively update widget colors - SKIP BUTTONS"""
        try:
            # SKIP ALL BUTTONS - they have hard-coded colors
            if isinstance(widget, tk.Button):
                return
            
            if isinstance(widget, (tk.Frame, tk.LabelFrame)):
                widget.configure(bg=self.colors['bg_panel'])
            elif isinstance(widget, tk.Label):
                widget.configure(bg=self.colors['bg_panel'], fg=self.colors['fg_text'])
            elif isinstance(widget, tk.Entry):
                widget.configure(bg=self.colors['bg_input'], fg=self.colors['fg_text'], 
                                insertbackground=self.colors['fg_text'],
                                highlightbackground=self.colors['border'])
            elif isinstance(widget, scrolledtext.ScrolledText):
                widget.configure(bg=self.colors['tab_bg'], fg=self.colors['log_fg'])
        except:
            pass
        
        for child in widget.winfo_children():
            self._update_widget_colors(child)

    def _create_scrollable_control_panel(self, parent):
        """Create scrollable control panel"""
        canvas = tk.Canvas(parent, bg=self.colors['bg_panel'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_panel'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=339)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Configuration section
        config_frame = tk.LabelFrame(
            scrollable_frame, 
            text=" ⚙️  Configuration ", 
            font=('Helvetica', 12, 'bold'),
            bg=self.colors['bg_panel'],
            fg=self.colors['fg_text'],
            padx=15,
            pady=15,
            borderwidth=1,
            relief='flat'
        )
        config_frame.pack(fill='x', padx=15, pady=20)
        
        # Create entries
        self.start_reg_entry = self._create_labeled_entry(config_frame, "Start Registration No:", config.START_REG_NO)
        self.end_reg_entry = self._create_labeled_entry(config_frame, "End Registration No:", config.END_REG_NO)
        self.notice_index_entry = self._create_labeled_entry(config_frame, "Notice Index:", str(config.RESULT_NOTICE_INDEX))
        
        # Headless mode
        self.headless_var = tk.BooleanVar(value=config.HEADLESS_BROWSER)
        chk_frame = tk.Frame(config_frame, bg=self.colors['bg_panel'])
        chk_frame.pack(pady=10, anchor='w')
        
        tk.Checkbutton(
            chk_frame,
            text="Run Browser in Background (Headless)",
            variable=self.headless_var,
            bg=self.colors['bg_panel'],
            fg=self.colors['fg_text'],
            selectcolor=self.colors['bg_input'],
            activebackground=self.colors['bg_panel'],
            activeforeground=self.colors['fg_text'],
            highlightthickness=0,
            font=('Helvetica', 10)
        ).pack(anchor='w')
        
        # Buttons Container
        button_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_panel'])
        button_frame.pack(fill='x', padx=15, pady=10)
        
        # Start Button - MACOS FIX: relief='raised' + borderwidth=2
        self.start_btn = tk.Button(
            button_frame,
            text="🚀 START SCRAPING",
            command=self._start_scraping,
            bg="#00d9a0",
            fg="#ffffff",
            activebackground="#00b885",
            activeforeground="#ffffff",
            font=('Helvetica', 13, 'bold'),
            relief='raised',
            borderwidth=2,
            cursor='hand2',
            pady=15
        )
        self.start_btn.pack(pady=(0, 10), fill='x')
        
        # Stop Button - MACOS FIX: relief='raised' + borderwidth=2
        self.stop_btn = tk.Button(
            button_frame,
            text="⏹️ STOP PROCESS",
            command=self._stop_scraping,
            bg="#ff4757",
            fg="#ffffff",
            activebackground="#ff3344",
            activeforeground="#ffffff",
            font=('Helvetica', 13, 'bold'),
            relief='raised',
            borderwidth=2,
            state='disabled',
            cursor='hand2',
            pady=15
        )
        self.stop_btn.pack(pady=(0, 20), fill='x')
        
        # Actions Section
        action_frame = tk.LabelFrame(
            scrollable_frame,
            text=" 📊 Actions ",
            font=('Helvetica', 12, 'bold'),
            bg=self.colors['bg_panel'],
            fg=self.colors['fg_text'],
            padx=15,
            pady=15,
            borderwidth=1,
            relief='flat'
        )
        action_frame.pack(fill='x', padx=15, pady=10)
        
        # Action Buttons - MACOS FIX: relief='raised' + borderwidth=2
        tk.Button(
            action_frame, 
            text="📄 Generate PDFs", 
            command=self._generate_pdfs,
            bg="#e94560",
            fg="#ffffff",
            activebackground="#ff6b81",
            activeforeground="#ffffff",
            font=('Helvetica', 11, 'bold'),
            relief='raised',
            borderwidth=2,
            cursor='hand2',
            pady=12
        ).pack(pady=5, fill='x')
        
        tk.Button(
            action_frame, 
            text="📈 Run Analytics", 
            command=self._run_analytics,
            bg="#e94560",
            fg="#ffffff",
            activebackground="#ff6b81",
            activeforeground="#ffffff",
            font=('Helvetica', 11, 'bold'),
            relief='raised',
            borderwidth=2,
            cursor='hand2',
            pady=12
        ).pack(pady=5, fill='x')
        
        tk.Button(
            action_frame, 
            text="📁 Open Results Folder", 
            command=self._open_results_folder,
            bg="#e94560",
            fg="#ffffff",
            activebackground="#ff6b81",
            activeforeground="#ffffff",
            font=('Helvetica', 11, 'bold'),
            relief='raised',
            borderwidth=2,
            cursor='hand2',
            pady=12
        ).pack(pady=5, fill='x')

    def _create_labeled_entry(self, parent, text, default_value):
        """Helper to create consistent labeled entries"""
        tk.Label(
            parent, 
            text=text, 
            bg=self.colors['bg_panel'], 
            fg=self.colors['fg_text'],
            font=('Helvetica', 11, 'bold'),
            anchor='w'
        ).pack(fill='x', pady=(0, 5))
        
        entry = tk.Entry(
            parent, 
            width=35, 
            bg=self.colors['bg_input'], 
            fg=self.colors['fg_text'], 
            insertbackground=self.colors['fg_text'],
            relief='flat',
            font=('Consolas', 12),
            highlightthickness=2,
            highlightbackground=self.colors['border'],
            highlightcolor=self.colors['accent']
        )
        entry.insert(0, default_value)
        entry.pack(fill='x', pady=(0, 15))
        return entry

    def _create_display_panel(self, parent):
        """Create display panel with scrollable tabs"""
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill='both', expand=True)
        
        font_face = 'Consolas'
        font_size = 11

        # Log Tab
        self.log_tab = tk.Frame(self.notebook, bg=self.colors['tab_bg'])
        self.notebook.add(self.log_tab, text='📝 System Log')
        
        self.log_text = scrolledtext.ScrolledText(
            self.log_tab,
            bg=self.colors['tab_bg'],
            fg=self.colors['log_fg'],
            font=(font_face, font_size),
            wrap='word',
            state='disabled',
            relief='flat',
            highlightthickness=0,
            padx=10,
            pady=10
        )
        self.log_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # CAPTCHA Tab
        self.captcha_tab = tk.Frame(self.notebook, bg=self.colors['tab_bg'])
        self.notebook.add(self.captcha_tab, text='🔐 CAPTCHA Solver')
        
        captcha_container = tk.Frame(self.captcha_tab, bg=self.colors['tab_bg'])
        captcha_container.pack(expand=True)
        
        self.captcha_reg_label = tk.Label(
            captcha_container,
            text="🎫 Captcha for Roll: --",
            bg=self.colors['tab_bg'],
            fg=self.colors['stats_fg'],
            font=('Helvetica', 14, 'bold')
        )
        self.captcha_reg_label.pack(pady=10)
        
        self.captcha_label = tk.Label(
            captcha_container,
            text="CAPTCHA will appear here during scraping",
            bg=self.colors['tab_bg'],
            fg=self.colors['fg_dim'],
            font=('Helvetica', 14)
        )
        self.captcha_label.pack(pady=10)
        
        self.captcha_image_label = tk.Label(captcha_container, bg=self.colors['tab_bg'])
        self.captcha_image_label.pack(pady=10)
        
        self.captcha_entry = tk.Entry(
            captcha_container, 
            width=30, 
            font=('Helvetica', 14),
            bg=self.colors['bg_input'],
            fg=self.colors['fg_text'],
            insertbackground=self.colors['fg_text'],
            relief='flat',
            highlightthickness=2,
            highlightbackground=self.colors['border']
        )
        self.captcha_entry.bind('<Return>', lambda e: self._submit_captcha())
        self.captcha_entry.pack(pady=15)
        
        tk.Button(
            captcha_container,
            text="Submit CAPTCHA",
            command=self._submit_captcha,
            bg="#00d9a0",
            fg="#ffffff",
            font=('Helvetica', 12, 'bold'),
            relief='raised',
            borderwidth=2,
            cursor='hand2',
            padx=20,
            pady=8
        ).pack(pady=5)
        
        self.captcha_status_label = tk.Label(
            captcha_container,
            text="",
            bg=self.colors['tab_bg'],
            fg='#ffd700',
            font=('Helvetica', 11, 'bold')
        )
        self.captcha_status_label.pack(pady=10)
        
        # Stats Tab
        self.stats_tab = tk.Frame(self.notebook, bg=self.colors['tab_bg'])
        self.notebook.add(self.stats_tab, text='📊 Statistics')
        
        self.stats_text = scrolledtext.ScrolledText(
            self.stats_tab,
            bg=self.colors['tab_bg'],
            fg=self.colors['stats_fg'],
            font=(font_face, font_size),
            wrap='word',
            state='disabled',
            relief='flat',
            highlightthickness=0,
            padx=10,
            pady=10
        )
        self.stats_text.pack(fill='both', expand=True, padx=10, pady=10)

    def _create_bottom_progress_bar(self):
        """Create progress bar at bottom with full width"""
        progress_frame = tk.Frame(self.root, bg=self.colors['bg_panel'], height=60)
        progress_frame.pack(fill='x', side='bottom')
        progress_frame.pack_propagate(False)
        
        progress_container = tk.Frame(progress_frame, bg=self.colors['bg_input'], height=25)
        progress_container.pack(pady=10, padx=20, fill='x')
        progress_container.pack_propagate(False)
        
        self.progress_bar = ttk.Progressbar(
            progress_container, 
            mode='determinate', 
            style='Horizontal.TProgressbar'
        )
        self.progress_bar.pack(fill='both', expand=True, padx=1, pady=1)
        self.progress_bar['value'] = 0
        
        self.status_label = tk.Label(
            progress_frame, 
            text="● Ready to start", 
            bg=self.colors['bg_panel'], 
            fg=self.colors['stats_fg'],
            font=('Helvetica', 11, 'bold'),
            pady=2
        )
        self.status_label.pack(pady=0, anchor='w', padx=20)

    def _log(self, message):
        """Add message to log"""
        self.log_text.configure(state='normal')
        timestamp = datetime.now().strftime("%H:%M:%S")
        if "Error" in message or "✗" in message:
            self.log_text.insert('end', f"[{timestamp}] ", 'error')
            self.log_text.insert('end', f"{message}\n")
        elif "Success" in message or "✓" in message:
            self.log_text.insert('end', f"[{timestamp}] ", 'success')
            self.log_text.insert('end', f"{message}\n")
        else:
            self.log_text.insert('end', f"[{timestamp}] {message}\n")
            
        self.log_text.see('end')
        self.log_text.configure(state='disabled')
        
        self.log_text.tag_config('error', foreground='#ff6b6b')
        self.log_text.tag_config('success', foreground='#00d9a0')

    def _on_closing(self):
        """Handle window close event - cleanup Chrome"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            self._cleanup_scraper()
            self.root.destroy()

    def _cleanup_scraper(self):
        """Ensure Chrome browser is properly closed"""
        self._log("🧹 Cleaning up resources...")
        
        if self.scraper:
            try:
                self.scraper.stop()
                self._log("✓ Browser closed successfully")
            except Exception as e:
                self._log(f"⚠ Cleanup warning: {e}")
        
        self.is_scraping = False
        self.captcha_event.set()

    def _get_notice_folder_name(self, index):
        """Update 1: Get friendly folder name based on notice index"""
        try:
            return self.NOTICE_TITLES.get(int(index), f"Notice_{index}_Results")
        except:
            return f"Notice_{index}_Results"

    def _find_results_folder(self):
        """Find the most recent results folder with data.csv"""
        # First, try the current notice name
        if hasattr(self, 'current_notice_name') and self.current_notice_name:
            potential_folder = os.path.join("results", self.current_notice_name)
            if os.path.exists(os.path.join(potential_folder, "data.csv")):
                return potential_folder
        
        # If not found, look for the most recent results folder
        if os.path.exists("results"):
            folders = [f for f in os.listdir("results") 
                      if os.path.isdir(os.path.join("results", f)) 
                      and os.path.exists(os.path.join("results", f, "data.csv"))]
            if folders:
                # Use the most recently modified folder
                folders.sort(key=lambda x: os.path.getmtime(os.path.join("results", x)), reverse=True)
                base_folder = os.path.join("results", folders[0])
                # Update current_notice_name for future use
                self.current_notice_name = folders[0]
                return base_folder
        
        return None

    def _start_scraping(self):
        """Start scraping in background thread"""
        if self.is_scraping:
            messagebox.showwarning("Warning", "Scraping already in progress!")
            return

        if self.start_reg_entry is None or self.end_reg_entry is None or self.notice_index_entry is None:
            messagebox.showerror("Error", "UI is not ready. Please restart the app.")
            return
        
        start_reg = self.start_reg_entry.get().strip()
        end_reg = self.end_reg_entry.get().strip()
        notice_index = int(self.notice_index_entry.get().strip())
        headless = self.headless_var.get()
        
        if not start_reg or not end_reg:
            messagebox.showerror("Error", "Please enter registration numbers")
            return
        
        # Update 1: Set current notice info
        self.current_notice_index = notice_index
        self.current_notice_name = self._get_notice_folder_name(notice_index)
        
        self.is_scraping = True
        self.start_btn.configure(state='disabled', bg='#555555')
        self.stop_btn.configure(state='normal')
        self.progress_bar['value'] = 0
        self.status_label.configure(text="● Scraping in progress...", fg='#ffd700')
        
        thread = threading.Thread(
            target=self._scraping_worker,
            args=(start_reg, end_reg, notice_index, headless),
            daemon=True
        )
        thread.start()

    def _scraping_worker(self, start_reg, end_reg, notice_index, headless):
        """Background scraping worker"""
        try:
            from scraper import ResultScraper
            base_folder = os.path.join("results", self.current_notice_name)
            html_folder = os.path.join(base_folder, "html")
            os.makedirs(html_folder, exist_ok=True)
            
            self.scraper = ResultScraper(
                start_reg=start_reg,
                end_reg=end_reg,
                notice_index=notice_index,
                headless=headless,
                html_folder=html_folder,
                progress_callback=self._update_progress,
                log_callback=self._log,
                captcha_callback=self._handle_captcha
            )
            
            results = self.scraper.run()
            self.results_data = results
            # Update 1: Pass notice name to CSV builder
            self._build_data_csv(results, start_reg, end_reg, self.current_notice_name)
            self.root.after(0, self._refresh_statistics_tab)
            
            self._log(f"✓ Scraping completed! {len(results)} results processed")
            messagebox.showinfo("Success", f"Scraping completed!\n{len(results)} results processed")
            
        except Exception as e:
            self._log(f"✗ Error: {e}")
            messagebox.showerror("Error", f"Scraping failed: {e}")
        
        finally:
            self.is_scraping = False
            self._cleanup_scraper()
            self.root.after(0, lambda: self.start_btn.configure(state='normal', bg="#00d9a0"))
            self.root.after(0, lambda: self.stop_btn.configure(state='disabled'))
            self.root.after(0, lambda: self.status_label.configure(text="● Ready to start", fg=self.colors['stats_fg']))

    def _build_data_csv(self, results, start_reg=None, end_reg=None, notice_name="Results"):
        """Build results/data.csv from scraped HTML files"""
        # Update 1: Use dynamic folder name
        base_folder = os.path.join("results", notice_name)
        os.makedirs(base_folder, exist_ok=True)
        os.makedirs(os.path.join(base_folder, "html"), exist_ok=True)
        
        data_file = os.path.join(base_folder, "data.csv")

        status_by_reg = {
            str(item.get('reg_no')): item.get('status', 'unknown')
            for item in results
            if item.get('reg_no') is not None
        }

        regs_to_include = set(status_by_reg.keys())

        if start_reg and end_reg and str(start_reg).isdigit() and str(end_reg).isdigit():
            start_num = int(start_reg)
            end_num = int(end_reg)
            for reg_no in range(start_num, end_num + 1):
                reg_str = str(reg_no)
                html_file = os.path.join(base_folder, "html", f"{reg_str}.html")
                legacy_html_file = os.path.join("results", "html", f"{reg_str}.html")
                if os.path.exists(html_file) or os.path.exists(legacy_html_file):
                    regs_to_include.add(reg_str)

        rows = []
        for reg_no in sorted(regs_to_include):
            status = status_by_reg.get(reg_no, 'success')
            row = {
                'registration_number': reg_no,
                'status': status,
                'abc_id': None,
                'name': None,
                'course': None,
                'semester': None,
                'subjects': '[]',
                'gpa': None,
                'cgpa': None,
                'remark': None,
                'revaluation_info': '{}',
                'extraction_timestamp': None,
            }

            html_file = os.path.join(base_folder, "html", f"{reg_no}.html")
            legacy_html_file = os.path.join("results", "html", f"{reg_no}.html")
            source_html_file = html_file if os.path.exists(html_file) else legacy_html_file
            if os.path.exists(source_html_file):
                try:
                    extracted = extract_from_html_file(source_html_file)
                    row.update({
                        'registration_number': extracted.get('registration_number') or reg_no,
                        'abc_id': extracted.get('abc_id'),
                        'name': extracted.get('name'),
                        'course': extracted.get('course'),
                        'semester': extracted.get('semester'),
                        'subjects': str(extracted.get('subjects', [])),
                        'gpa': extracted.get('gpa'),
                        'cgpa': extracted.get('cgpa'),
                        'remark': extracted.get('remark'),
                        'revaluation_info': str(extracted.get('revaluation_info', {})),
                        'extraction_timestamp': extracted.get('extraction_timestamp'),
                    })
                except Exception as e:
                    self._log(f"✗ Data extraction failed for {reg_no}: {e}")

            rows.append(row)

        columns = [
            'registration_number', 'status', 'abc_id', 'name', 'course',
            'semester', 'subjects', 'gpa', 'cgpa', 'remark',
            'revaluation_info', 'extraction_timestamp',
        ]

        if rows:
            df = pd.DataFrame(rows)
        else:
            df = pd.DataFrame(columns=columns)

        for col in columns:
            if col not in df.columns:
                df[col] = None

        df = df[columns]
        df.to_csv(data_file, index=False)
        self._log(f"✓ Saved extracted data to {data_file} ({len(df)} rows)")

    def _refresh_statistics_tab(self):
        """Show quick statistics"""
        # Update 1: Use dynamic folder name or find folder
        base_folder = None
        if hasattr(self, 'current_notice_name') and self.current_notice_name:
            base_folder = os.path.join("results", self.current_notice_name)
        else:
            base_folder = self._find_results_folder()
        
        if not base_folder:
            data_file = "results/data.csv"
        else:
            data_file = os.path.join(base_folder, "data.csv")
        
        lines = []

        if not os.path.exists(data_file):
            lines.append("No data file found. Run scraping first.")
        else:
            try:
                df = pd.read_csv(data_file)
                if df.empty:
                    lines.append("No student records available.")
                else:
                    total = len(df)
                    success = int((df['status'] == 'success').sum()) if 'status' in df.columns else 0
                    failed = total - success
                    with_name = int(df['name'].notna().sum()) if 'name' in df.columns else 0

                    lines.append(f"Total Records: {total}")
                    lines.append(f"Successful Results: {success}")
                    lines.append(f"Other Status: {failed}")
                    lines.append(f"Records With Name: {with_name}")

                    if 'remark' in df.columns:
                        passed = int(df['remark'].fillna('').str.contains('PASSED', case=False).sum())
                        lines.append(f"Passed: {passed}")
                        lines.append(f"Failed/Other: {total - passed}")

                    if 'gpa' in df.columns:
                        gpa_vals = pd.to_numeric(df['gpa'], errors='coerce').dropna()
                        if not gpa_vals.empty:
                            lines.append(f"Average GPA: {gpa_vals.mean():.2f}")
                            lines.append(f"Highest GPA: {gpa_vals.max():.2f}")
                            lines.append(f"Lowest GPA: {gpa_vals.min():.2f}")
            except Exception as e:
                lines = [f"Unable to compute statistics: {e}"]

        self.stats_text.configure(state='normal')
        self.stats_text.delete('1.0', 'end')
        self.stats_text.insert('end', "\n".join(lines) + "\n")
        self.stats_text.configure(state='disabled')
    
    def _update_progress(self, current, total, status):
        """Update progress bar"""
        progress = (current / total * 100) if total > 0 else 0
        self.root.after(0, lambda: self.progress_bar.configure(value=progress))
        self.root.after(0, lambda: self.status_label.configure(text=f"● {current}/{total} - {status}", fg='#ffd700'))
    
    def _handle_captcha(self, captcha_image_path, reg_no=None):
        """Handle CAPTCHA display and input"""
        try:
            self.captcha_value = None
            self.captcha_event.clear()
            self.current_captcha_reg = reg_no

            captcha_img = Image.open(captcha_image_path)
            captcha_img = captcha_img.resize((300, 100), Image.Resampling.LANCZOS)
            self.captcha_image = ImageTk.PhotoImage(captcha_img)
            
            self.root.after(0, lambda: self._show_captcha(reg_no))
            self._log("⌛ Waiting for CAPTCHA input...")

            self.captcha_event.wait()

            if not self.is_scraping:
                return None

            return self.captcha_value
            
        except Exception as e:
            self._log(f"✗ CAPTCHA display error: {e}")
            return None
    
    def _show_captcha(self, reg_no=None):
        """Show CAPTCHA in GUI"""
        self.notebook.select(self.captcha_tab)
        
        if reg_no:
            self.captcha_reg_label.configure(text=f"🎫 Captcha for Roll: {reg_no}")
        else:
            self.captcha_reg_label.configure(text="🎫 Captcha for Roll: --")
        
        # Update 3: Only set image if it exists
        if self.captcha_image is not None:
            self.captcha_image_label.configure(image=self.captcha_image)
        self.captcha_label.configure(text="Enter the CAPTCHA shown above:")
        self.captcha_entry.delete(0, 'end')
        self.captcha_entry.focus()
        self.captcha_status_label.configure(text="")

    def _submit_captcha(self):
        """Submit CAPTCHA"""
        captcha = self.captcha_entry.get().strip()
        if captcha:
            self.captcha_value = captcha
            self.captcha_status_label.configure(text="⏳ Submitted! Scraping data...")
            self.captcha_entry.configure(state='disabled')
            
            # Update 3: Clear image immediately after submission
            self.captcha_image_label.configure(image='')
            self.captcha_image = None 
            
            self.captcha_event.set()
            self._log(f"✓ CAPTCHA submitted: {captcha}")
            self.root.after(2000, lambda: self._reset_captcha_ui())
        else:
            messagebox.showwarning("Warning", "Please enter CAPTCHA")

    def _reset_captcha_ui(self):
        """Reset captcha UI after submission"""
        if self.is_scraping:
            self.captcha_entry.configure(state='normal')
            self.captcha_status_label.configure(text="")
            # Ensure image stays cleared until new one arrives
            self.captcha_image_label.configure(image='')

    def _stop_scraping(self):
        """Stop scraping"""
        self._cleanup_scraper()
        self.start_btn.configure(state='normal', bg="#00d9a0")
        self.stop_btn.configure(state='disabled')
        self.status_label.configure(text="● Stopped by user", fg='#ff6b6b')
        self.captcha_status_label.configure(text="")
        self.captcha_entry.configure(state='normal')
        self._log("⏹️ Scraping stopped by user")

    def _generate_pdfs(self):
        """Generate PDF marksheets"""
        try:
            self._log("📄 Generating PDF marksheets...")
            
            # Find the results folder (auto-detect if needed)
            base_folder = self._find_results_folder()
            
            if not base_folder:
                messagebox.showerror("Error", "No results folder found. Run scraping first.")
                return
            
            self._log(f"📁 Using results folder: {base_folder}")
            
            data_file = os.path.join(base_folder, "data.csv")
            
            if not os.path.exists(data_file):
                messagebox.showerror("Error", "No data.csv found. Run scraping first.")
                return
            
            df = pd.read_csv(data_file)
            if df.empty:
                messagebox.showerror("Error", "Data file is empty. Run scraping first.")
                return

            required_cols = {'registration_number', 'status'}
            if not required_cols.issubset(df.columns):
                messagebox.showerror("Error", "Data file format is invalid. Re-run scraping.")
                return

            pdf_output_folder = os.path.join(base_folder, "PDFs")
            os.makedirs(pdf_output_folder, exist_ok=True)
            self._log(f"📁 Saving PDFs to: {pdf_output_folder}")

            generator = MarksheetPDFGenerator(output_folder=pdf_output_folder)
            count = 0
            pdf_files = []
            all_data_rows = []

            for idx, row in df.iterrows():
                if row['status'] == 'success':
                    html_file = os.path.join(base_folder, "html", f"{row['registration_number']}.html")
                    legacy_html_file = os.path.join("results", "html", f"{row['registration_number']}.html")
                    source_html_file = html_file if os.path.exists(html_file) else legacy_html_file
                    
                    # Debug log
                    self._log(f"🔍 Looking for: {source_html_file}")
                    
                    if os.path.exists(source_html_file):
                        try:
                            data = extract_from_html_file(source_html_file)
                            reg_no = str(row['registration_number'])
                            filename = f"{reg_no}_marksMemo.pdf"
                            filepath = os.path.join(pdf_output_folder, filename)
                            
                            generator.generate(data, filename=filename)
                            count += 1
                            pdf_files.append(filepath)
                            all_data_rows.append(row)
                            self._log(f"✓ Generated PDF for {reg_no}")
                        except Exception as e:
                            self._log(f"✗ Error generating PDF for {row['registration_number']}: {e}")
                            self._log(f"Traceback: {traceback.format_exc()}")
                    else:
                        self._log(f"⚠ HTML file not found for {row['registration_number']}")

            self._log(f"✓ Generated {count} individual PDF marksheets")
            
            # Update 2: Generate Combined Excel Summary
            if all_data_rows:
                summary_df = pd.DataFrame(all_data_rows)
                summary_file = os.path.join(base_folder, "All_Results_Summary.xlsx")
                try:
                    summary_df.to_excel(summary_file, index=False)
                    self._log(f"✓ Generated Combined Excel Summary: {summary_file}")
                except ModuleNotFoundError as e:
                    csv_summary_file = os.path.join(base_folder, "All_Results_Summary.csv")
                    summary_df.to_csv(csv_summary_file, index=False)
                    self._log(f"⚠ {e}. Saved CSV summary instead: {csv_summary_file}")
            
            # Update 2: Attempt to Merge PDFs (if pypdf available)
            if HAS_PYPDF and PdfWriter is not None and pdf_files:
                try:
                    merger = PdfWriter()
                    for pdf in pdf_files:
                        merger.append(pdf)
                    
                    combined_pdf_path = os.path.join(base_folder, "All_Marksheets_Combined.pdf")
                    merger.write(combined_pdf_path)
                    merger.close()
                    self._log(f"✓ Generated Combined PDF: {combined_pdf_path}")
                except Exception as e:
                    self._log(f"⚠ Could not merge PDFs: {e}")
            elif pdf_files and not HAS_PYPDF:
                self._log("⚠ Install 'pypdf' to enable Combined PDF merging: pip install pypdf")

            messagebox.showinfo("Success", f"Generated {count} PDFs\nCheck folder: {base_folder}")
            
        except Exception as e:
            self._log(f"✗ PDF generation error: {e}")
            self._log(f"Traceback: {traceback.format_exc()}")
            messagebox.showerror("Error", f"PDF generation failed: {e}")

    def _run_analytics(self):
        """Run analytics on scraped data"""
        try:
            self._log("📈 Running analytics...")

            base_folder = self._find_results_folder()
            if not base_folder:
                messagebox.showerror("Error", "No results folder found. Run scraping first.")
                return

            data_file = os.path.join(base_folder, "data.csv")
            analytics = ResultAnalytics(data_file=data_file)
            analytics.output_folder = os.path.join(base_folder, "analytics")
            os.makedirs(analytics.output_folder, exist_ok=True)
            if analytics.load_data():
                analytics.generate_all_analytics()
                self._refresh_statistics_tab()
                self._log("✓ Analytics completed!")
                messagebox.showinfo("Success", f"Analytics generated!\nCheck folder: {analytics.output_folder}")
            else:
                self._refresh_statistics_tab()
                messagebox.showerror("Error", "No data to analyze")
        
        except Exception as e:
            self._log(f"✗ Analytics error: {e}")
            messagebox.showerror("Error", f"Analytics failed: {e}")

    def _open_results_folder(self):
        """Open results folder"""
        # Update 1: Open specific notice folder
        base_folder = self._find_results_folder()
        
        if base_folder and os.path.exists(base_folder):
            if os.name == 'nt':  # Windows
                os.startfile(base_folder)
            else:  # macOS/Linux
                os.system(f"open '{base_folder}'")
        else:
            # Fallback to main results folder
            if os.path.exists("results"):
                if os.name == 'nt':
                    os.startfile("results")
                else:
                    os.system("open results")
            else:
                messagebox.showinfo("Info", "Results folder not found")

    def run(self):
        """Start the application"""
        self.root.mainloop()


if __name__ == "__main__":
    app = AUResultApp()
    app.run()