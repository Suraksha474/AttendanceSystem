import customtkinter as ctk
from views.base_view import BaseView

class HomeView(BaseView):
    def __init__(self, master, controller):
        super().__init__(master, controller)
        
        # --- Main Layout ---
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # --- Header ---
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        welcome_label = ctk.CTkLabel(header, text=f"Welcome, {self.controller.username.capitalize()}!", 
                                     font=ctk.CTkFont(size=24, weight="bold"))
        welcome_label.grid(row=0, column=0, sticky="w")

        menu_button = ctk.CTkButton(header, text="☰", width=40, height=40,
                                    font=ctk.CTkFont(size=24), command=self.toggle_menu)
        menu_button.grid(row=0, column=1, sticky="e")
        
        # --- Dashboard Cards ---
        # FIX: Changed 'card_frame' to 'self.card_frame' to make it an instance attribute
        self.card_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.card_frame.grid(row=1, column=0, padx=15, pady=15, sticky="nsew")
        self.card_frame.grid_columnconfigure((0, 1), weight=1)

        self._create_card(
            row=0, col=0, title="Register Student",
            description="Enroll a new student by capturing their face and details.",
            button_text="Register",
            button_command=lambda: self.controller.show_frame("register"),
            button_color="#2FA572"
        )
        self._create_card(
            row=0, col=1, title="Update Details",
            description="Modify a student's personal information.",
            button_text="Update",
            button_command=lambda: self.controller.show_frame("update"),
            button_color="#3B8ED0"
        )
        self._create_card(
            row=1, col=0, title="Start Attendance",
            description="Launch the camera to begin marking attendance.",
            button_text="Start Session",
            button_command=lambda: self.controller.show_frame("attendance"),
            button_color="#D32F2F"
        )
        self._create_card(
            row=1, col=1, title="View Records",
            description="Check and export student attendance records.",
            button_text="View",
            button_command=lambda: self.controller.show_frame("view_attendance"),
            button_color="#FFC107"
        )

        # --- Sliding Menu ---
        self.menu_frame = ctk.CTkFrame(self.master, width=250, corner_radius=0)
        self.menu_frame.place(relx=1.0, rely=0, relheight=1.0, anchor="ne")

        ctk.CTkButton(self.menu_frame, text="Logout", height=40,
                      command=self.controller.logout,
                      fg_color="#D32F2F", hover_color="#B71C1C").pack(pady=20, padx=20, fill="x")

        self.is_menu_visible = False

    def _create_card(self, row, col, title, description, button_text, button_command, button_color):
        # FIX: Access the card frame via 'self.card_frame'
        card = ctk.CTkFrame(self.card_frame, corner_radius=15, border_width=2, border_color="#333333")
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        card.grid_rowconfigure(2, weight=1)

        title_label = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=20, weight="bold"))
        title_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        desc_label = ctk.CTkLabel(card, text=description, wraplength=250, justify="left", anchor="w", text_color="gray")
        desc_label.grid(row=1, column=0, padx=20, pady=5, sticky="ew")

        button = ctk.CTkButton(card, text=button_text, command=button_command, fg_color=button_color, hover=False, height=35)
        button.grid(row=2, column=0, padx=20, pady=20, sticky="sw")

    def toggle_menu(self):
        target_relx = 0.8 if not self.is_menu_visible else 1.0
        
        if not self.is_menu_visible:
            self.menu_frame.lift()
        
        # Simple animation
        current_relx = self.menu_frame.place_info().get('relx', 1.0)
        if abs(float(current_relx) - target_relx) > 0.01:
             # This is a simplified animation step, a more complex one would use a loop
             self.menu_frame.place(relx=target_relx, rely=0, relheight=1.0, anchor="ne")
        
        self.is_menu_visible = not self.is_menu_visible