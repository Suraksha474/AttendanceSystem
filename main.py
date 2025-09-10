import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

import customtkinter as ctk
from ui_manager import LoginWindow
from db_manager import DBManager

if __name__ == "__main__":
    db_manager = DBManager()
    login_app = LoginWindow(db_manager)
    login_app.mainloop()