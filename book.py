import csv
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
from collections import Counter, defaultdict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import os
from datetime import datetime

# ==========================================
# 1. THEME & BRANDING CONSTANTS
# ==========================================
class AppTheme:
    """Centralized UI styling with Dark and Light support."""
    PRIMARY = "#2563eb"
    SECONDARY = "#0f172a"
    ACCENT = "#38bdf8"
    SUCCESS = "#10b981"
    DANGER = "#ef4444"
    WARNING = "#f59e0b"
    
    # Light Palette
    BG_LIGHT = "#f1f5f9"
    CARD_BG_LIGHT = "#ffffff"
    TEXT_MAIN_LIGHT = "#1e293b"
    TEXT_MUTED_LIGHT = "#64748b"
    
    # Dark Palette
    BG_DARK = "#0f172a"
    CARD_BG_DARK = "#1e293b"
    TEXT_MAIN_DARK = "#f8fafc"
    TEXT_MUTED_DARK = "#94a3b8"
    
    FONT_FAMILY = ("Inter", 10)
    HEADER_FONT = ("Inter", 18, "bold")

# ==========================================
# 2. DATA MODELS
# ==========================================
class Book:
    """Represents a validated Bibliographic entity."""
    def __init__(self, title, author, publisher, year, language, isbn):
        self.title = str(title).strip() if title and str(title).strip() != "" else "Untitled"
        self.author = str(author).strip() if author and str(author).strip() != "" else "Unknown Author"
        self.publisher = str(publisher).strip() if publisher and str(publisher).strip() != "" else "Unknown Publisher"
        self.year = self._parse_year(year)
        self.language = str(language).strip() if language and str(language).strip() != "" else "Not Specified"
        self.isbn = self._clean_isbn(isbn)
    
    def _parse_year(self, year_str):
        if not year_str:
            return None
        try:
            clean_year = "".join(filter(str.isdigit, str(year_str)))
            if len(clean_year) >= 4:
                year = int(clean_year[:4])
                return year if 1600 <= year <= 2026 else None
        except:
            return None
        return None
    
    def _clean_isbn(self, isbn):
        if not isbn:
            return None
        clean = str(isbn).strip().replace("-", "")
        return clean if clean else None

# ==========================================
# 3. BUSINESS LOGIC (Analytics Engine)
# ==========================================
class AnalyticsEngine:
    """Handles heavy data processing for dashboard functions."""
    def __init__(self, books):
        self.books = books
    
    def get_publication_trends(self):
        years = [b.year for b in self.books if b.year]
        return dict(sorted(Counter(years).items()))
    
    def get_top_authors(self, limit=5):
        authors = [b.author for b in self.books]
        return dict(Counter(authors).most_common(limit))
    
    def get_language_distribution(self):
        langs = [b.language for b in self.books]
        return dict(Counter(langs).most_common(10))
    
    def get_publisher_stats(self, limit=10):
        """Calculates Number of books published by top publishers."""
        pubs = [b.publisher for b in self.books if b.publisher != "Unknown Publisher"]
        return dict(Counter(pubs).most_common(limit))
    
    def get_publisher_detailed_stats(self, limit=10):
        """Get detailed publisher stats with book titles."""
        publisher_books = defaultdict(list)
        for b in self.books:
            if b.publisher != "Unknown Publisher":
                publisher_books[b.publisher].append(b.title)
        
        sorted_pubs = sorted(publisher_books.items(), key=lambda x: len(x[1]), reverse=True)[:limit]
        result = {}
        for pub, titles in sorted_pubs:
            result[pub] = {
                'count': len(titles),
                'titles': titles
            }
        return result
    
    def get_publisher_yearly_stats(self, limit=10):
        """Get detailed publisher stats by year with book titles."""
        all_years = sorted(set(b.year for b in self.books if b.year))
        yearly_data = {}
        
        for year in all_years:
            publisher_books = defaultdict(list)
            for b in self.books:
                if b.year == year and b.publisher != "Unknown Publisher":
                    publisher_books[b.publisher].append(b.title)
            
            sorted_pubs = sorted(publisher_books.items(), key=lambda x: len(x[1]), reverse=True)[:limit]
            year_result = {}
            for pub, titles in sorted_pubs:
                year_result[pub] = {
                    'count': len(titles),
                    'titles': titles
                }
            yearly_data[year] = year_result
        
        return yearly_data
    
    def get_isbn_analysis(self):
        total = len(self.books)
        missing = sum(1 for b in self.books if not b.isbn)
        present = total - missing
        return {"Missing": missing, "Present": present}
    
    def get_language_year_breakdown(self):
        """Calculates Number of books per year categorized by language."""
        lang_counts = Counter(b.language for b in self.books if b.language != "Not Specified")
        top_langs = [l for l, _ in lang_counts.most_common(3)]
        
        data = defaultdict(lambda: defaultdict(int))
        years_found = set()
        
        for b in self.books:
            if b.year and b.language in top_langs:
                data[b.year][b.language] += 1
                years_found.add(b.year)
        
        sorted_years = sorted(list(years_found))[-15:]
        return sorted_years, data, top_langs
    
    def get_books_per_year_by_language(self):
        """NEW: Returns comprehensive yearly breakdown by language for all languages."""
        yearly_lang_data = defaultdict(lambda: defaultdict(int))
        
        for b in self.books:
            if b.year and b.language != "Not Specified":
                yearly_lang_data[b.year][b.language] += 1
        
        return dict(sorted(yearly_lang_data.items()))
    
    def get_kpi_metrics(self):
        if not self.books:
            return {}
        return {
            "Total Records": f"{len(self.books):,}",
            "Unique Authors": f"{len(set(b.author for b in self.books)):,}",
            "Unique Languages": f"{len(set(b.language for b in self.books)):,}",
            "Database Health": f"{sum(1 for b in self.books if b.title != 'Untitled') / len(self.books) * 100:.1f}%"
        }
    
    def generate_full_report(self):
        """Generate comprehensive analytics report."""
        report = []
        report.append("=" * 120)
        report.append("DREAM BOOK ANALYTICS - COMPREHENSIVE REPORT")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("=" * 120)
        report.append("")
        
        # KPI Metrics
        report.append("KEY PERFORMANCE INDICATORS")
        report.append("-" * 120)
        metrics = self.get_kpi_metrics()
        for k, v in metrics.items():
            report.append(f"{k}: {v}")
        report.append("")
        
        # Top Authors
        report.append("TOP 5 PROLIFIC AUTHORS")
        report.append("-" * 120)
        authors = self.get_top_authors()
        for i, (author, count) in enumerate(authors.items(), 1):
            report.append(f"{i}. {author}: {count} books")
        report.append("")
        
        # Top Publishers by Year with Book Details
        report.append("TOP 10 ACTIVE PUBLISHERS BY YEAR WITH BOOK DETAILS")
        report.append("=" * 120)
        yearly_data = self.get_publisher_yearly_stats(10)
        
        for year in sorted(yearly_data.keys(), reverse=True):
            report.append(f"\n{'='*120}")
            report.append(f"YEAR: {year}")
            report.append(f"{'='*120}")
            publishers_data = yearly_data[year]
            
            if not publishers_data:
                report.append("No publisher data for this year.")
                continue
            
            for i, (pub, data) in enumerate(publishers_data.items(), 1):
                report.append(f"\n{i}. {pub}")
                report.append(f"   Total Books Published in {year}: {data['count']}")
                report.append(f"   Books:")
                for j, title in enumerate(data['titles'][:30], 1):
                    report.append(f"      {j}. {title}")
                if len(data['titles']) > 30:
                    report.append(f"      ... and {len(data['titles']) - 30} more books")
        
        report.append("")
        report.append("")
        
        # NEW: Books Per Year By Language
        report.append("BOOKS PUBLISHED PER YEAR CATEGORIZED BY LANGUAGE")
        report.append("=" * 120)
        yearly_lang = self.get_books_per_year_by_language()
        
        for year in sorted(yearly_lang.keys(), reverse=True):
            report.append(f"\n{'='*120}")
            report.append(f"YEAR: {year}")
            report.append(f"{'='*120}")
            lang_data = yearly_lang[year]
            
            total_year = sum(lang_data.values())
            report.append(f"Total Books Published: {total_year}")
            report.append("")
            
            sorted_langs = sorted(lang_data.items(), key=lambda x: x[1], reverse=True)
            for i, (lang, count) in enumerate(sorted_langs, 1):
                percentage = (count / total_year) * 100
                report.append(f"   {i}. {lang}: {count} books ({percentage:.1f}%)")
        
        report.append("")
        report.append("")
        
        # Language Distribution
        report.append("LANGUAGE DISTRIBUTION")
        report.append("-" * 120)
        langs = self.get_language_distribution()
        for lang, count in langs.items():
            percentage = (count / len(self.books)) * 100
            report.append(f"{lang}: {count} books ({percentage:.1f}%)")
        report.append("")
        
        # ISBN Analysis
        report.append("ISBN METADATA INTEGRITY")
        report.append("-" * 120)
        isbn_data = self.get_isbn_analysis()
        total = isbn_data["Present"] + isbn_data["Missing"]
        report.append(f"Books with ISBN: {isbn_data['Present']} ({isbn_data['Present']/total*100:.1f}%)")
        report.append(f"Books without ISBN: {isbn_data['Missing']} ({isbn_data['Missing']/total*100:.1f}%)")
        report.append("")
        
        # Publication Trends
        report.append("PUBLICATION TRENDS (Recent Years)")
        report.append("-" * 120)
        trends = self.get_publication_trends()
        recent_years = sorted(trends.keys())[-10:] if len(trends) > 10 else sorted(trends.keys())
        for year in recent_years:
            report.append(f"{year}: {trends[year]} publications")
        report.append("")
        
        report.append("=" * 120)
        report.append("END OF REPORT")
        report.append("=" * 120)
        
        return "\n".join(report)

# ==========================================
# 4. GUI COMPONENTS
# ==========================================
class StatCard(tk.Frame):
    def __init__(self, parent, label, value, color, dark_mode=False):
        bg_color = AppTheme.CARD_BG_DARK if dark_mode else AppTheme.CARD_BG_LIGHT
        text_muted = AppTheme.TEXT_MUTED_DARK if dark_mode else AppTheme.TEXT_MUTED_LIGHT
        
        super().__init__(parent, bg=bg_color, 
                         highlightbackground="#334155" if dark_mode else "#e2e8f0",
                         highlightthickness=1, padx=20, pady=15)
        
        tk.Label(self, text=label, font=("Inter", 9, "bold"), 
                 fg=text_muted, bg=bg_color).pack(anchor="w")
        tk.Label(self, text=value, font=("Inter", 16, "bold"), 
                 fg=color, bg=bg_color).pack(anchor="w", pady=(5, 0))

class DreamBookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AQDS | Enterprise Book Analytics")
        self.root.geometry("1400x900")
        
        # State Management - START IN DARK MODE
        self.dark_mode = True
        self.books = []
        self.filtered_books = []
        self.engine = None
        
        self._setup_styles()
        self._show_login()
    
    def _setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._update_element_styles()
    
    def _update_element_styles(self):
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        fg = AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT
        card = AppTheme.CARD_BG_DARK if self.dark_mode else AppTheme.CARD_BG_LIGHT
        
        self.style.configure("Treeview", font=("Inter", 9), rowheight=32,
                             background=card, foreground=fg, fieldbackground=card)
        self.style.configure("Treeview.Heading", font=("Inter", 10, "bold"),
                             background="#1e293b" if self.dark_mode else "#f8fafc", foreground=fg)
        self.root.configure(bg=bg)
    
    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self._update_element_styles()
        
        if hasattr(self, 'current_view_name'):
            view_map = {
                "summary": self._render_summary,
                "trends": self._render_trends,
                "authors": self._render_authors,
                "languages": self._render_languages,
                "publishers": self._render_publishers,
                "isbn": self._render_isbn,
                "lang_year": self._render_lang_year,
                "yearly_lang": self._render_yearly_language_breakdown
            }
            view_map.get(self.current_view_name, self._render_summary)()
        else:
            self._show_dashboard()
    
    def _clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def _show_login(self):
        self._clear_screen()
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        fg = AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT
        
        container = tk.Frame(self.root, bg=bg)
        container.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(container, text="📖", font=("Inter", 40), fg=AppTheme.PRIMARY, bg=bg).pack()
        tk.Label(container, text="DREAM BOOK ANALYTICS", font=("Inter", 10, "bold"), 
                 fg=AppTheme.PRIMARY, bg=bg).pack()
        tk.Label(container, text="System Authentication", font=("Inter", 22, "bold"), 
                 fg=fg, bg=bg).pack(pady=(5, 30))
        
        frame = tk.Frame(container, bg=bg)
        frame.pack(padx=50)
        
        tk.Label(frame, text="Username", bg=bg, fg=fg).grid(row=0, sticky="w")
        self.u_in = ttk.Entry(frame, width=40)
        self.u_in.grid(row=1, pady=(5, 15))
        
        tk.Label(frame, text="Password", bg=bg, fg=fg).grid(row=2, sticky="w")
        self.p_in = ttk.Entry(frame, width=40, show="●")
        self.p_in.grid(row=3, pady=(5, 30))
        
        btn = tk.Button(container, text="LOGIN TO DASHBOARD", command=self._handle_login,
                        bg=AppTheme.PRIMARY, fg="white", font=("Inter", 10, "bold"),
                        bd=0, padx=80, pady=12, cursor="hand2")
        btn.pack()
    
    def _handle_login(self):
        if self.u_in.get() == "admin" and self.p_in.get() == "admin123":
            self._show_dashboard()
        else:
            messagebox.showerror("Login Error", "Invalid credentials")
    
    def _show_dashboard(self):
        self._clear_screen()
        
        sidebar = tk.Frame(self.root, width=280, bg=AppTheme.SECONDARY)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        tk.Label(sidebar, text="📖 DREAM BOOK", fg="white", bg=AppTheme.SECONDARY,
                 font=("Inter", 14, "bold")).pack(pady=(40, 10))
        tk.Label(sidebar, text="AQDS ANALYTICS", fg=AppTheme.ACCENT, bg=AppTheme.SECONDARY,
                 font=("Inter", 8, "bold")).pack(pady=(0, 30))
        
        menu = [
            ("📂 Upload Dataset", self._import_csv),
            ("🏠 Dashboard Home", self._render_summary),
            ("📈 Publication Trends", self._render_trends),
            ("👥 Prolific Authors", self._render_authors),
            ("🌐 Language Ratios", self._render_languages),
            ("🏢 Publisher Volume", self._render_publishers),
            ("🔖 ISBN Metadata", self._render_isbn),
            ("📅 Language Over Time", self._render_lang_year),
            ("📊 Yearly Language Analysis", self._render_yearly_language_breakdown)
        ]
        
        for text, cmd in menu:
            tk.Button(sidebar, text=f"  {text}", anchor="w", bg=AppTheme.SECONDARY,
                      fg="#94a3b8", bd=0, font=("Inter", 10), padx=30, pady=10,
                      activebackground=AppTheme.PRIMARY, activeforeground="white",
                      cursor="hand2", command=cmd).pack(fill="x")
        
        tk.Button(sidebar, text="  💾 Save Report", anchor="w", bg="#10b981", fg="white",
                  bd=0, font=("Inter", 10, "bold"), padx=30, pady=12,
                  activebackground="#059669", activeforeground="white",
                  cursor="hand2", command=self._save_report).pack(fill="x", padx=20, pady=(20, 10))
        
        tk.Button(sidebar, text="🌓 Toggle Light Mode" if self.dark_mode else "🌓 Toggle Dark Mode",
                  bg="#1e293b", fg="white", bd=0, font=("Inter", 9),
                  command=self._toggle_theme).pack(side="bottom", fill="x", pady=(0, 10), padx=30)
        
        tk.Button(sidebar, text="Sign Out", bg="#1e293b", fg=AppTheme.DANGER, bd=0,
                  font=("Inter", 10, "bold"), command=self._show_login).pack(side="bottom", 
                                                                              fill="x", pady=20, padx=30)
        
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        self.content = tk.Frame(self.root, bg=bg)
        self.content.pack(side="right", fill="both", expand=True, padx=40, pady=30)
        
        self._render_empty_state()
    
    def _render_empty_state(self):
        for w in self.content.winfo_children():
            w.destroy()
        
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        tk.Button(self.content, text="Upload Books CSV to Start", command=self._import_csv,
                  bg=AppTheme.PRIMARY, fg="white", bd=0, padx=20, pady=10,
                  font=("Inter", 11, "bold"), cursor="hand2").place(relx=0.5, rely=0.5, anchor="center")
    
    def _import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not path:
            return
        
        try:
            data = []
            with open(path, newline='', encoding="utf-8-sig") as f:
                sample = f.read(4096)
                f.seek(0)
                dialect = csv.Sniffer().sniff(sample)
                reader = csv.DictReader(f, dialect=dialect)
                
                def find_col(keywords):
                    for h in reader.fieldnames:
                        clean_h = h.lower().replace("_", " ").replace(".", " ").strip()
                        if any(kw in clean_h for kw in keywords):
                            return h
                    return None
                
                cols = {
                    'title': find_col(["title", "book", "name"]),
                    'lang': find_col(["language", "lang"]),
                    'auth': find_col(["author", "writer"]),
                    'pub': find_col(["publisher", "pub"]),
                    'year': find_col(["year", "date"]),
                    'isbn': find_col(["isbn", "id"])
                }
                
                for row in reader:
                    data.append(Book(row.get(cols['title']), row.get(cols['auth']),
                                     row.get(cols['pub']), row.get(cols['year']),
                                     row.get(cols['lang']), row.get(cols['isbn'])))
            
            self.books = data
            self.filtered_books = list(data)
            self.engine = AnalyticsEngine(self.books)
            messagebox.showinfo("Success", f"Successfully loaded {len(data)} books!")
            self._render_summary()
        
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to process file: {str(e)}")
    
    def _save_report(self):
        """Save comprehensive analytics report to text file."""
        if not self.engine:
            messagebox.showwarning("No Data", "Please import a dataset first!")
            return
        
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile=f"book_analytics_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        )
        
        if not path:
            return
        
        try:
            report = self.engine.generate_full_report()
            with open(path, 'w', encoding='utf-8') as f:
                f.write(report)
            
            messagebox.showinfo("Report Saved Successfully!", 
                                f"Comprehensive analytics report saved to:\n\n{path}\n\n" +
                                "The report includes:\n• Top 10 Publishers by Year with book lists\n" +
                                "• Books published per year by language\n• Complete analytics breakdown\n" +
                                "• Visual data summaries")
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save report: {str(e)}")
    
    def _prepare_view(self, title, view_name):
        self.current_view_name = view_name
        for w in self.content.winfo_children():
            w.destroy()
        
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        fg = AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT
        tk.Label(self.content, text=title, font=AppTheme.HEADER_FONT, bg=bg, fg=fg).pack(anchor="w", pady=(0, 20))
    
    def _get_fig(self, figsize=(10, 5)):
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        fg = AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT
        
        fig = Figure(figsize=figsize, dpi=100, facecolor=bg)
        ax = fig.add_subplot(111)
        ax.set_facecolor(bg)
        ax.tick_params(axis='x', colors=fg)
        ax.tick_params(axis='y', colors=fg)
        ax.xaxis.label.set_color(fg)
        ax.yaxis.label.set_color(fg)
        ax.title.set_color(fg)
        
        for spine in ax.spines.values():
            spine.set_color(AppTheme.TEXT_MUTED_DARK if self.dark_mode else AppTheme.TEXT_MUTED_LIGHT)
        
        return fig, ax
    
    def _render_summary(self):
        if not self.engine:
            return
        
        self._prepare_view("Intelligence Overview", "summary")
        
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        card_bg = AppTheme.CARD_BG_DARK if self.dark_mode else AppTheme.CARD_BG_LIGHT
        fg = AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT
        
        kpi_frame = tk.Frame(self.content, bg=bg)
        kpi_frame.pack(fill="x", pady=10)
        
        metrics = self.engine.get_kpi_metrics()
        colors = [AppTheme.PRIMARY, AppTheme.SUCCESS, AppTheme.ACCENT, AppTheme.WARNING]
        
        for i, (label, val) in enumerate(metrics.items()):
            StatCard(kpi_frame, label, val, colors[i], self.dark_mode).pack(side="left", expand=True, fill="x", padx=10)
        
        search_panel = tk.Frame(self.content, bg=card_bg, pady=15, padx=15,
                                highlightbackground="#334155" if self.dark_mode else "#cbd5e1",
                                highlightthickness=1)
        search_panel.pack(fill="x", pady=(20, 10))
        
        tk.Label(search_panel, text="🔎 LIVE SEARCH FILTERS", font=("Inter", 9, "bold"),
                 bg=card_bg, fg=fg).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))
        
        tk.Label(search_panel, text="Book Name:", bg=card_bg, fg=fg).grid(row=1, column=0, sticky="w")
        self.name_filter = tk.StringVar()
        self.name_filter.trace_add("write", self._apply_search)
        ttk.Entry(search_panel, textvariable=self.name_filter, width=40).grid(row=1, column=1, padx=(10, 30), sticky="w")
        
        tk.Label(search_panel, text="Year:", bg=card_bg, fg=fg).grid(row=1, column=2, sticky="w")
        self.year_filter = tk.StringVar()
        self.year_filter.trace_add("write", self._apply_search)
        ttk.Entry(search_panel, textvariable=self.year_filter, width=15).grid(row=1, column=3, padx=10, sticky="w")
        
        t_frame = tk.Frame(self.content, bg=bg)
        t_frame.pack(fill="both", expand=True, pady=10)
        
        cols = ("Title", "Author", "Year", "Language")
        self.tree = ttk.Treeview(t_frame, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.pack(side="left", fill="both", expand=True)
        
        self._refresh_table()
    
    def _apply_search(self, *args):
        nq, yq = self.name_filter.get().lower(), self.year_filter.get().lower()
        self.filtered_books = [b for b in self.books 
                               if nq in b.title.lower() and (yq == "" or yq in str(b.year))]
        self._refresh_table()
    
    def _refresh_table(self):
        self.tree.delete(*self.tree.get_children())
        for b in self.filtered_books[:200]:
            self.tree.insert("", "end", values=(b.title, b.author, 
                                                b.year if b.year else "—", b.language))
    
    def _render_trends(self):
        if not self.engine:
            return
        
        self._prepare_view("Publication Trends", "trends")
        data = self.engine.get_publication_trends()
        
        fig, ax = self._get_fig()
        ax.plot(list(data.keys()), list(data.values()), color='#4ECDC4', lw=3, 
                marker='o', markersize=8, markerfacecolor='#FF6B6B', 
                markeredgecolor='white', markeredgewidth=2)
        ax.fill_between(list(data.keys()), list(data.values()), alpha=0.3, color='#4ECDC4')
        ax.grid(True, linestyle='--', alpha=0.3)
        ax.set_xlabel("Year", fontweight='bold')
        ax.set_ylabel("Number of Publications", fontweight='bold')
        ax.set_title("Publication Trends Over Time", fontweight='bold', fontsize=12, pad=15)
        
        FigureCanvasTkAgg(fig, master=self.content).get_tk_widget().pack(fill="both", expand=True)
    
    def _render_authors(self):
        if not self.engine:
            return
        
        self._prepare_view("Top 5 Prolific Authors", "authors")
        data = self.engine.get_top_authors()
        
        fig, ax = self._get_fig()
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
        bars = ax.barh(list(data.keys()), list(data.values()), color=colors[:len(data)],
                       edgecolor='white', linewidth=2)
        ax.invert_yaxis()
        ax.set_xlabel("Number of Books", fontweight='bold')
        ax.set_title("Top 5 Most Prolific Authors", fontweight='bold', fontsize=12, pad=15)
        
        for bar in bars:
            width = bar.get_width()
            ax.text(width + max(data.values()) * 0.01, bar.get_y() + bar.get_height()/2.,
                    f'{int(width)}', ha='left', va='center', fontweight='bold',
                    color=AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT)
        
        FigureCanvasTkAgg(fig, master=self.content).get_tk_widget().pack(fill="both", expand=True)
    
    def _render_languages(self):
        if not self.engine:
            return
        
        self._prepare_view("Language Distribution", "languages")
        data = self.engine.get_language_distribution()
        
        fig, ax = self._get_fig(figsize=(8, 8))
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', 
                  '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52B788']
        ax.pie(data.values(), labels=data.keys(), autopct='%1.1f%%', colors=colors[:len(data)],
               textprops={'color': "white" if self.dark_mode else "black", 'fontweight': 'bold'},
               startangle=90, explode=[0.05] * len(data))
        ax.set_title("Language Distribution", fontweight='bold', fontsize=12, pad=15)
        
        FigureCanvasTkAgg(fig, master=self.content).get_tk_widget().pack(fill="both", expand=True)
    
    def _render_publishers(self):
        """Visualizes: Top 10 active publishers with individual colors for each bar."""
        if not self.engine:
            return
        
        self._prepare_view("Top 10 Active Publishers", "publishers")
        data = self.engine.get_publisher_stats(10)
        
        if not data:
            bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
            tk.Label(self.content, text="No publisher data available.", 
                     fg=AppTheme.DANGER, bg=bg).pack()
            return
        
        fig, ax = self._get_fig(figsize=(12, 6))
        pubs = list(data.keys())
        counts = list(data.values())
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
                  '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52B788']
        
        bars = ax.bar(pubs, counts, color=colors[:len(pubs)], edgecolor='white', linewidth=2)
        ax.set_ylabel("Total Books Published", fontweight='bold', fontsize=11)
        ax.set_title("Top 10 Most Active Publishers", pad=20, fontweight='bold', fontsize=14)
        plt.setp(ax.get_xticklabels(), rotation=45, horizontalalignment='right', fontsize=9)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + max(counts) * 0.01,
                    f'{int(height)}', ha='center', va='bottom', fontsize=10, fontweight='bold',
                    color=AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT)
        
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        fig.tight_layout()
        
        FigureCanvasTkAgg(fig, master=self.content).get_tk_widget().pack(fill="both", expand=True)
    
    def _render_isbn(self):
        if not self.engine:
            return
        
        self._prepare_view("ISBN Integrity", "isbn")
        res = self.engine.get_isbn_analysis()
        
        fig, ax = self._get_fig(figsize=(7, 7))
        colors_isbn = ['#10b981', '#ef4444']
        wedges, texts, autotexts = ax.pie([res["Present"], res["Missing"]],
                                           labels=["With ISBN", "Missing ISBN"],
                                           autopct='%1.1f%%', colors=colors_isbn,
                                           textprops={'color': "white" if self.dark_mode else "black",
                                                      'fontweight': 'bold'},
                                           startangle=90, explode=[0.05, 0.05])
        ax.set_title("ISBN Metadata Integrity", fontweight='bold', fontsize=12, pad=15)
        
        FigureCanvasTkAgg(fig, master=self.content).get_tk_widget().pack(fill="both", expand=True)
    
    def _render_lang_year(self):
        """Visualizes: Number of books per year categorized by language (top 3 languages)."""
        if not self.engine:
            return
        
        self._prepare_view("Annual Publication by Language", "lang_year")
        years, data, langs = self.engine.get_language_year_breakdown()
        
        if not years:
            bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
            tk.Label(self.content, text="Insufficient data for language trends.",
                     fg=AppTheme.DANGER, bg=bg).pack()
            return
        
        fig, ax = self._get_fig(figsize=(12, 6))
        markers = ['o', 's', '^', 'D']
        colors_lang = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        
        for i, l in enumerate(langs):
            counts = [data[y][l] for y in years]
            ax.plot(years, counts, label=l, marker=markers[i % len(markers)], lw=3,
                    color=colors_lang[i], markersize=8, markerfacecolor=colors_lang[i],
                    markeredgecolor='white', markeredgewidth=2)
        
        ax.set_xlabel("Year", fontweight='bold', fontsize=11)
        ax.set_ylabel("Book Count", fontweight='bold', fontsize=11)
        ax.set_title("Annual Publications by Language (Top 3)", fontweight='bold', fontsize=12, pad=15)
        ax.legend(facecolor=AppTheme.CARD_BG_DARK if self.dark_mode else AppTheme.CARD_BG_LIGHT,
                  labelcolor=AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT,
                  framealpha=0.9, loc='best')
        ax.grid(True, alpha=0.3, linestyle='--')
        
        FigureCanvasTkAgg(fig, master=self.content).get_tk_widget().pack(fill="both", expand=True)
    
    def _render_yearly_language_breakdown(self):
        """NEW: Detailed view showing books per year by ALL languages with table format."""
        if not self.engine:
            return
        
        self._prepare_view("📊 Books Per Year By Language - Detailed Analysis", "yearly_lang")
        
        bg = AppTheme.BG_DARK if self.dark_mode else AppTheme.BG_LIGHT
        card_bg = AppTheme.CARD_BG_DARK if self.dark_mode else AppTheme.CARD_BG_LIGHT
        fg = AppTheme.TEXT_MAIN_DARK if self.dark_mode else AppTheme.TEXT_MAIN_LIGHT
        
        # Get the data
        yearly_data = self.engine.get_books_per_year_by_language()
        
        if not yearly_data:
            tk.Label(self.content, text="No data available for yearly language analysis.",
                     fg=AppTheme.DANGER, bg=bg).pack()
            return
        
        # Create scrollable frame
        canvas = tk.Canvas(self.content, bg=bg, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.content, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Summary statistics
        summary_frame = tk.Frame(scrollable_frame, bg=card_bg, padx=20, pady=15,
                                 highlightbackground="#334155" if self.dark_mode else "#cbd5e1",
                                 highlightthickness=1)
        summary_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(summary_frame, text="📈 Summary Statistics", font=("Inter", 12, "bold"),
                 fg=AppTheme.PRIMARY, bg=card_bg).pack(anchor="w", pady=(0, 10))
        
        total_years = len(yearly_data)
        all_langs = set()
        for year_data in yearly_data.values():
            all_langs.update(year_data.keys())
        
        stats_text = f"Total Years Analyzed: {total_years}  |  Unique Languages: {len(all_langs)}"
        tk.Label(summary_frame, text=stats_text, font=("Inter", 10),
                 fg=fg, bg=card_bg).pack(anchor="w")
        
        # Display data for each year
        for year in sorted(yearly_data.keys(), reverse=True):
            year_frame = tk.Frame(scrollable_frame, bg=card_bg, padx=20, pady=15,
                                  highlightbackground="#334155" if self.dark_mode else "#cbd5e1",
                                  highlightthickness=1)
            year_frame.pack(fill="x", padx=10, pady=10)
            
            lang_data = yearly_data[year]
            total_books = sum(lang_data.values())
            
            # Year header
            header_text = f"📅 YEAR {year} - Total Books: {total_books}"
            tk.Label(year_frame, text=header_text, font=("Inter", 11, "bold"),
                     fg=AppTheme.ACCENT, bg=card_bg).pack(anchor="w", pady=(0, 10))
            
            # Create table for languages
            table_frame = tk.Frame(year_frame, bg=card_bg)
            table_frame.pack(fill="x")
            
            # Sort languages by count
            sorted_langs = sorted(lang_data.items(), key=lambda x: x[1], reverse=True)
            
            # Display up to 10 languages, then show "and X more..."
            display_limit = 10
            for i, (lang, count) in enumerate(sorted_langs[:display_limit]):
                percentage = (count / total_books) * 100
                
                row_frame = tk.Frame(table_frame, bg=card_bg)
                row_frame.pack(fill="x", pady=2)
                
                # Language name
                tk.Label(row_frame, text=f"{i+1}. {lang}:", font=("Inter", 9),
                         fg=fg, bg=card_bg, width=25, anchor="w").pack(side="left")
                
                # Count
                tk.Label(row_frame, text=f"{count} books", font=("Inter", 9, "bold"),
                         fg=AppTheme.SUCCESS, bg=card_bg, width=15, anchor="w").pack(side="left")
                
                # Percentage
                tk.Label(row_frame, text=f"({percentage:.1f}%)", font=("Inter", 9),
                         fg=AppTheme.TEXT_MUTED_DARK if self.dark_mode else AppTheme.TEXT_MUTED_LIGHT,
                         bg=card_bg, width=10, anchor="w").pack(side="left")
                
                # Visual bar
                bar_width = int(percentage * 2)  # Scale for visualization
                bar_frame = tk.Frame(row_frame, bg=AppTheme.PRIMARY, height=8, width=bar_width)
                bar_frame.pack(side="left", padx=5)
            
            # Show "and X more" if there are more languages
            if len(sorted_langs) > display_limit:
                remaining = len(sorted_langs) - display_limit
                tk.Label(table_frame, text=f"... and {remaining} more language(s)",
                         font=("Inter", 9, "italic"),
                         fg=AppTheme.TEXT_MUTED_DARK if self.dark_mode else AppTheme.TEXT_MUTED_LIGHT,
                         bg=card_bg).pack(anchor="w", pady=(5, 0))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel for scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

if __name__ == "__main__":
    root = tk.Tk()
    if os.name == 'nt':
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass
    app = DreamBookApp(root)
    root.mainloop()