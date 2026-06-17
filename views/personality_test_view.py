"""Financial personality test view - 5 questions, profile result."""
import customtkinter as ctk


QUESTIONS = [
    {
        "text": "Maaşını aldığında ilk ne yaparsın?",
        "options": [
            ("Önce biriktiririm, kalanı harcıyorum", "tasarrufcu"),
            ("Fatura ve giderleri ödeyip kalanı kullanıyorum", "dengeci"),
            ("İstediğimi alırım, sonrasını düşünürüm", "plansiz"),
            ("Yatırım fırsatı araştırıyorum", "risk"),
        ],
    },
    {
        "text": "Beklenmedik 5.000₺ geldi. Ne yaparsın?",
        "options": [
            ("Birikime eklerim", "tasarrufcu"),
            ("Yarısını biriktirip yarısını harcıyorum", "dengeci"),
            ("Hemen bir şeyler alıyorum", "plansiz"),
            ("Kripto veya hisse senedine yatırıyorum", "risk"),
        ],
    },
    {
        "text": "Ay sonuna yaklaştığında genellikle ne düşünürsün?",
        "options": [
            ("Planladığım gibi gitti, tasarrufum yerinde", "tasarrufcu"),
            ("Dengeli geçti, ne çok ne az harcadım", "dengeci"),
            ("Param nasıl bitti anlamadım", "plansiz"),
            ("Daha fazla kazanmanın yolunu düşünüyorum", "risk"),
        ],
    },
    {
        "text": "Alışveriş yaparken nasıl karar verirsin?",
        "options": [
            ("Listeye bakarım, listede yoksa almam", "tasarrufcu"),
            ("Fiyat-performans karşılaştırması yaparım", "dengeci"),
            ("Beğenirsem anında alıyorum", "plansiz"),
            ("İndirim veya fırsat mı diye araştırıyorum", "risk"),
        ],
    },
    {
        "text": "Finansal hedefin nedir?",
        "options": [
            ("Mümkün olduğunca çok biriktirmek", "tasarrufcu"),
            ("Hem yaşamak hem biriktirmek", "dengeci"),
            ("Şu an iyi vakit geçirmek önemli", "plansiz"),
            ("Paramı büyütmek, erken emekli olmak", "risk"),
        ],
    },
]

PROFILES = {
    "tasarrufcu": {
        "emoji": "🏦",
        "title": "Planlı Tasarrufçu",
        "desc": (
            "Para yönetiminde oldukça disiplinlisin. "
            "Birikim yapmak senin için öncelik ve bu çok değerli bir alışkanlık. "
            "Ancak zaman zaman kendine küçük ödüller vermekten çekinme — "
            "hayatın tadını çıkarmak da önemli!"
        ),
        "tip": "💡 İpucu: Gelirinizin %20'sini biriktirip kalanını özgürce harcayabilirsiniz.",
        "color": "#52C41A",
    },
    "dengeci": {
        "emoji": "⚖️",
        "title": "Dengeli Finansçı",
        "desc": (
            "Harcama ve birikim arasında sağlıklı bir denge kuruyorsun. "
            "Ne aşırı tutumlu ne de savurgan — bu nadir bir özelliktir. "
            "Bu dengeyi korumaya devam et!"
        ),
        "tip": "💡 İpucu: Acil durum fonunuzu 3-6 aylık gideriniz kadar tutmayı hedefleyin.",
        "color": "#1677FF",
    },
    "plansiz": {
        "emoji": "🌊",
        "title": "Anlık Harcayan",
        "desc": (
            "Parayı anın tadını çıkarmak için kullanmayı seviyorsun. "
            "Hayattan zevk almak güzel, ama küçük bir bütçe planı "
            "seni gereksiz streslerden kurtarabilir. "
            "Bu uygulamayı kullanmaya devam et, fark yaratacak!"
        ),
        "tip": "💡 İpucu: Her ay sabit bir miktar otomatik birikimine aktar, kalanını özgürce harca.",
        "color": "#FF4D4F",
    },
    "risk": {
        "emoji": "🚀",
        "title": "Risk Alan Yatırımcı",
        "desc": (
            "Paranı büyütmeyi ve fırsatları değerlendirmeyi seviyorsun. "
            "Girişimci bir ruha sahipsin. Yatırım yaparken riski dağıtmayı "
            "ve acil durum fonunu korumayı unutma!"
        ),
        "tip": "💡 İpucu: Yatırıma ayırdığın parayı kaybetmeye hazır olduğun miktarla sınırlı tut.",
        "color": "#FA8C16",
    },
}


class PersonalityTestView(ctk.CTkFrame):
    """5-question financial personality quiz with profile result."""

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self, text="🧠 Finansal Kişilik Testi",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 15))

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self._answers = {}
        self._show_quiz()

    # ------------------------------------------------------------------

    def _clear(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _show_quiz(self):
        self._clear()
        self._answers = {}

        scroll = ctk.CTkScrollableFrame(self.content, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew")
        scroll.grid_columnconfigure(0, weight=1)

        for q_idx, q in enumerate(QUESTIONS):
            card = ctk.CTkFrame(scroll, corner_radius=12)
            card.grid(row=q_idx, column=0, sticky="ew", pady=8)
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=f"{q_idx + 1}. {q['text']}",
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w",
                wraplength=700,
                justify="left",
            ).grid(row=0, column=0, padx=18, pady=(15, 10), sticky="w")

            var = ctk.StringVar(value="")
            self._answers[q_idx] = var

            for o_idx, (label, value) in enumerate(q["options"]):
                ctk.CTkRadioButton(
                    card,
                    text=label,
                    variable=var,
                    value=value,
                    font=ctk.CTkFont(size=13),
                ).grid(row=o_idx + 1, column=0, padx=28, pady=4, sticky="w")

            # spacer
            ctk.CTkLabel(card, text="").grid(row=len(q["options"]) + 1, pady=4)

        ctk.CTkButton(
            scroll,
            text="Sonucu Göster →",
            height=44,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._show_result,
        ).grid(row=len(QUESTIONS), column=0, pady=20, ipadx=20)

    def _show_result(self):
        # Tally scores
        scores = {"tasarrufcu": 0, "dengeci": 0, "plansiz": 0, "risk": 0}
        for q_idx, var in self._answers.items():
            val = var.get()
            if val in scores:
                scores[val] += 1
            else:
                # unanswered
                pass

        unanswered = sum(1 for v in self._answers.values() if v.get() == "")
        if unanswered > 0:
            import tkinter.messagebox as mb
            mb.showwarning("Eksik cevap", f"{unanswered} soruyu henüz cevaplamadın.")
            return

        winner = max(scores, key=lambda k: scores[k])
        profile = PROFILES[winner]

        self._clear()

        wrapper = ctk.CTkFrame(self.content, corner_radius=0, fg_color="transparent")
        wrapper.grid(row=0, column=0, sticky="nsew")
        wrapper.grid_columnconfigure(0, weight=1)

        # Result card
        card = ctk.CTkFrame(wrapper, corner_radius=16)
        card.grid(row=0, column=0, pady=20, ipadx=10, ipady=10)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text=profile["emoji"],
            font=ctk.CTkFont(size=52),
        ).grid(row=0, column=0, pady=(30, 6))

        ctk.CTkLabel(
            card,
            text="Finansal Profiliniz:",
            text_color="gray",
            font=ctk.CTkFont(size=14),
        ).grid(row=1, column=0)

        ctk.CTkLabel(
            card,
            text=profile["title"],
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=profile["color"],
        ).grid(row=2, column=0, pady=(4, 16))

        ctk.CTkLabel(
            card,
            text=profile["desc"],
            font=ctk.CTkFont(size=13),
            wraplength=480,
            justify="center",
        ).grid(row=3, column=0, padx=30)

        ctk.CTkLabel(
            card,
            text=profile["tip"],
            font=ctk.CTkFont(size=13),
            text_color="gray",
            wraplength=480,
            justify="center",
        ).grid(row=4, column=0, padx=30, pady=(14, 30))

        # Score breakdown
        breakdown = ctk.CTkFrame(wrapper, corner_radius=12)
        breakdown.grid(row=1, column=0, pady=(0, 20), sticky="ew", padx=60)
        breakdown.grid_columnconfigure((0, 1, 2, 3), weight=1)

        labels = {"tasarrufcu": "Tasarrufçu", "dengeci": "Dengeci",
                  "risk": "Risk Alan", "plansiz": "Anlık Harcayan"}

        for i, (key, label) in enumerate(labels.items()):
            ctk.CTkLabel(
                breakdown, text=label,
                text_color="gray", font=ctk.CTkFont(size=12),
            ).grid(row=0, column=i, padx=10, pady=(14, 4))
            ctk.CTkLabel(
                breakdown,
                text=f"{scores[key]}/5",
                font=ctk.CTkFont(size=20, weight="bold"),
                text_color=PROFILES[key]["color"],
            ).grid(row=1, column=i, padx=10, pady=(0, 14))

        ctk.CTkButton(
            wrapper,
            text="🔄 Testi Yeniden Yap",
            height=40,
            fg_color="gray", hover_color="#555555",
            command=self._show_quiz,
        ).grid(row=2, column=0, pady=(0, 20))
