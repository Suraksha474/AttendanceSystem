import customtkinter as ctk

class BaseView(ctk.CTkFrame):
    def __init__(self, master, controller):
        super().__init__(master, corner_radius=15, fg_color="#2B2B2B")
        self.controller = controller