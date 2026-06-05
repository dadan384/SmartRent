import customtkinter as ctk
from login import LoginScreen

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.geometry("1000x600")
app.title("SmartRent: Apartment Management System")

LoginScreen(app)

app.mainloop()