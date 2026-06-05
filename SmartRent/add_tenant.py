import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry  # Import DateEntry from tkcalendar
from db import get_db_connection
from datetime import datetime  # Ensure this is already imported

class AddTenantPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill="both", expand=True)

        # Set the color palette
        self.bg_color = "#F8F4E1"
        self.header_color = "#FEBA17"
        self.text_color = "#4E1F00"
        self.button_color = "#74512D"
        self.button_hover_color = "#4E1F00"

        # Set the background color
        self.configure(fg_color=self.bg_color)

        # Header
        ctk.CTkLabel(
            self,
            text="Add New Tenant",
            font=("Arial", 24, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        # Form container
        form_frame = ctk.CTkFrame(self, fg_color=self.bg_color)
        form_frame.pack(pady=10, padx=20, fill="x")

        # Tenant Name
        ctk.CTkLabel(
            form_frame,
            text="Tenant Name:",
            font=("Arial", 14),
            text_color=self.text_color,
            anchor="w"
        ).pack(pady=5, padx=10, fill="x")
        self.name_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter tenant name",
            fg_color=self.header_color,
            text_color=self.text_color,
            font=("Arial", 14),
            corner_radius=10
        )
        self.name_entry.pack(pady=5, padx=10, fill="x")

        # Room Type
        ctk.CTkLabel(
            form_frame,
            text="Room Type:",
            font=("Arial", 14),
            text_color=self.text_color,
            anchor="w"
        ).pack(pady=5, padx=10, fill="x")
        self.room_var = ctk.StringVar(value="Economy")
        ctk.CTkOptionMenu(
            form_frame,
            values=["Economy", "Premium", "Deluxe"],
            variable=self.room_var,
            fg_color=self.header_color,
            button_color=self.button_color,
            button_hover_color=self.button_hover_color,
            text_color=self.text_color,
            font=("Arial", 14),
            corner_radius=10
        ).pack(pady=5, padx=10, fill="x")

        # Check-in Date
        ctk.CTkLabel(
            form_frame,
            text="Check-in Date:",
            font=("Arial", 14),
            text_color=self.text_color,
            anchor="w"
        ).pack(pady=5, padx=10, fill="x")
        self.checkin_date = DateEntry(
            form_frame,
            date_pattern="yyyy-MM-dd",  # Format: YYYY-MM-DD
            background=self.header_color,
            foreground=self.text_color,
            font=("Arial", 12),
            borderwidth=2
        )
        self.checkin_date.pack(pady=5, padx=10, fill="x")

        # Check-out Date
        ctk.CTkLabel(
            form_frame,
            text="Check-out Date:",
            font=("Arial", 14),
            text_color=self.text_color,
            anchor="w"
        ).pack(pady=5, padx=10, fill="x")
        self.checkout_date = DateEntry(
            form_frame,
            date_pattern="yyyy-MM-dd",  # Format: YYYY-MM-DD
            background=self.header_color,
            foreground=self.text_color,
            font=("Arial", 12),
            borderwidth=2
        )
        self.checkout_date.pack(pady=5, padx=10, fill="x")

        # Submit Button
        ctk.CTkButton(
            self,
            text="Assign Room & Add Tenant",
            command=self.add_tenant,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 16, "bold"),
            corner_radius=10
        ).pack(pady=20, padx=20, fill="x")

    def add_tenant(self):
        """Add a new tenant to the database."""
        name = self.name_entry.get().strip()
        room_type = self.room_var.get()
        check_in = self.checkin_date.get()
        check_out = self.checkout_date.get()

        try:
            check_in_date = datetime.strptime(check_in, "%Y-%m-%d")
            check_out_date = datetime.strptime(check_out, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid Date", "Please use the calendar to select valid dates.")
            return

        # Get the current date
        today = datetime.now().date()

        # Validate that check-in and check-out dates are not in the past
        if check_in_date.date() < today:
            messagebox.showerror("Invalid Check-in Date", "Check-in date cannot be in the past.")
            return

        if check_out_date.date() < today:
            messagebox.showerror("Invalid Check-out Date", "Check-out date cannot be in the past.")
            return

        # Validate that check-out date is after check-in date
        if check_out_date <= check_in_date:
            messagebox.showerror("Invalid Date Range", "Check-out date must be after check-in date.")
            return

        if not name:
            messagebox.showerror("Input Error", "Name is required.")
            return

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT room_number, price FROM rooms WHERE room_type = %s AND is_occupied = FALSE LIMIT 1",
            (room_type,)
        )
        room = cursor.fetchone()

        if not room:
            messagebox.showerror("No Room Available", f"No available {room_type} room.")
            conn.close()
            return

        room_number = room["room_number"]
        price_per_day = room["price"]

        # Calculate the number of days and the total balance
        num_days = (check_out_date - check_in_date).days
        balance = price_per_day * num_days

        cursor.execute("""
            INSERT INTO tenants (name, room_number, check_in_date, check_out_date, balance)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, room_number, check_in, check_out, balance))

        cursor.execute("UPDATE rooms SET is_occupied = TRUE WHERE room_number = %s", (room_number,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"Tenant added to Room {room_number} with ₱{balance} balance.")
        self.master.update()  # Optional if used in a tabbed interface