import customtkinter as ctk
from dashboard import Dashboard

class LoginScreen(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.pack(fill="both", expand=True)

        # Set the color palette
        self.bg_color = "#F8F4E1"
        self.input_bg_color = "#FEBA17"
        self.input_text_color = "#4E1F00"
        self.button_color = "#74512D"
        self.button_hover_color = "#4E1F00"

        # Set the background color
        self.configure(fg_color=self.bg_color)

        # Login form container
        form_frame = ctk.CTkFrame(self, fg_color=self.bg_color)
        form_frame.pack(expand=True)

        # Title
        ctk.CTkLabel(
            form_frame,
            text="SmartRent Admin Login",
            font=("Arial", 24, "bold"),
            text_color=self.input_text_color
        ).pack(pady=20)

        # Username entry
        self.username_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Username",
            fg_color=self.input_bg_color,
            text_color=self.input_text_color,
            font=("Arial", 14),
            corner_radius=10
        )
        self.username_entry.pack(pady=10, padx=20, fill="x")

        # Password entry
        self.show_password_var = ctk.BooleanVar(value=False)
        self.password_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Password",
            show="*",
            fg_color=self.input_bg_color,
            text_color=self.input_text_color,
            font=("Arial", 14),
            corner_radius=10
        )
        self.password_entry.pack(pady=10, padx=20, fill="x")

        # Show password checkbox
        def toggle_password():
            if self.show_password_var.get():
                self.password_entry.configure(show="")
            else:
                self.password_entry.configure(show="*")

        show_pw_checkbox = ctk.CTkCheckBox(
            form_frame,
            text="Show Password",
            variable=self.show_password_var,
            command=toggle_password,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color=self.input_text_color,
            font=("Arial", 12)
        )
        show_pw_checkbox.pack(pady=(0, 10), padx=20, anchor="w")

        # Login button
        login_btn = ctk.CTkButton(
            form_frame,
            text="Login",
            command=self.authenticate,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 16, "bold"),
            corner_radius=10
        )
        login_btn.pack(pady=20, padx=20, fill="x")

        # Error message label (hidden by default)
        self.error_label = ctk.CTkLabel(
            form_frame,
            text="",
            text_color="red",
            font=("Arial", 12)
        )
        self.error_label.pack(pady=5)

    def authenticate(self):
        """Authenticate the user."""
        username = self.username_entry.get()
        password = self.password_entry.get()
        if username == "admin" and password == "admin123":  # Replace with secure check if needed
            self.destroy()
            Dashboard(self.master)
        else:
            self.error_label.configure(text="Invalid credentials")