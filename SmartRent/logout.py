import customtkinter as ctk

def logout(current_frame):
    """Logs out the user and returns to the login screen."""
    from login import LoginScreen  # Import here to avoid circular import
    for widget in current_frame.master.winfo_children():
        widget.destroy()
    LoginScreen(current_frame.master)