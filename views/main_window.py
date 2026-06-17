"""Main application window with sidebar navigation."""
import customtkinter as ctk

from config import APP_NAME
from views.dashboard_view import DashboardView
from views.transaction_view import TransactionView
from views.category_view import CategoryView
from views.report_view import ReportView
from views.recurring_view import RecurringView
from views.personality_test_view import PersonalityTestView
from views.calendar_view import CalendarView
from views.exchange_view import ExchangeView


class MainWindow(ctk.CTk):
    """The root application window. Hosts the sidebar and content area."""

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.title(APP_NAME)
        self.geometry("1180x720")
        self.minsize(1000, 640)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()

        self.content_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=12, pady=12)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        self.current_view = None
        self.show_dashboard()

    # ------------------------------------------------------------------
    # Sidebar
    # ------------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)

        title = ctk.CTkLabel(
            sidebar, text="💰 Bütçe Takip",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        title.grid(row=0, column=0, padx=20, pady=(20, 30))

        buttons = [
            ("📊 Gösterge Paneli", self.show_dashboard),
            ("💸 İşlemler", self.show_transactions),
            ("📅 Takvim", self.show_calendar),
            ("🔁 Tekrarlayan", self.show_recurring),
            ("🏷️ Kategoriler", self.show_categories),
            ("💱 Döviz Kurları", self.show_exchange),
            ("📄 PDF Rapor", self.show_report),
            ("🧠 Kişilik Testi", self.show_personality_test),
        ]
        for i, (label, cmd) in enumerate(buttons, start=1):
            btn = ctk.CTkButton(
                sidebar, text=label, command=cmd,
                anchor="w", height=40, corner_radius=8,
            )
            btn.grid(row=i, column=0, padx=20, pady=4, sticky="ew")

        # Theme switcher pinned to the bottom
        sidebar.grid_rowconfigure(len(buttons) + 1, weight=1)
        ctk.CTkLabel(sidebar, text="Görünüm Modu:", text_color="gray").grid(
            row=len(buttons) + 2, column=0, padx=20, pady=(10, 0)
        )
        theme_menu = ctk.CTkOptionMenu(
            sidebar, values=["Sistem", "Açık", "Koyu"],
            command=self._change_theme,
        )
        theme_menu.set("Sistem")
        theme_menu.grid(row=len(buttons) + 3, column=0, padx=20, pady=(5, 20))

    def _change_theme(self, value):
        mapping = {"Sistem": "System", "Açık": "Light", "Koyu": "Dark"}
        ctk.set_appearance_mode(mapping[value])

    # ------------------------------------------------------------------
    # View switching
    # ------------------------------------------------------------------
    def _swap(self, view_class):
        if self.current_view is not None:
            self.current_view.destroy()
        self.current_view = view_class(self.content_frame, self.db, self._refresh)
        self.current_view.grid(row=0, column=0, sticky="nsew")

    def _refresh(self):
        """Rebuild the current view (used after data changes)."""
        if self.current_view is None:
            return
        self._swap(self.current_view.__class__)

    def show_dashboard(self):
        self._swap(DashboardView)

    def show_transactions(self):
        self._swap(TransactionView)

    def show_calendar(self):
        self._swap(CalendarView)

    def show_recurring(self):
        self._swap(RecurringView)

    def show_categories(self):
        self._swap(CategoryView)

    def show_exchange(self):
        self._swap(ExchangeView)

    def show_report(self):
        self._swap(ReportView)

    def show_personality_test(self):
        self._swap(PersonalityTestView)
