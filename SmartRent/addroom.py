import customtkinter as ctk
from tkinter import messagebox
from db import get_db_connection

class AddRoomPanel(ctk.CTkFrame):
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
            text="Add New Room",
            font=("Arial", 24, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        # Form container
        form_frame = ctk.CTkFrame(self, fg_color=self.bg_color)
        form_frame.pack(pady=10, padx=20, fill="x")

        # Room Number
        ctk.CTkLabel(
            form_frame,
            text="Room Number:",
            font=("Arial", 14),
            text_color=self.text_color,
            anchor="w"
        ).pack(pady=5, padx=10, fill="x")
        self.room_number_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Enter room number",
            fg_color=self.header_color,
            text_color=self.text_color,
            font=("Arial", 14),
            corner_radius=10
        )
        self.room_number_entry.pack(pady=5, padx=10, fill="x")

        # Room Type
        ctk.CTkLabel(
            form_frame,
            text="Room Type:",
            font=("Arial", 14),
            text_color=self.text_color,
            anchor="w"
        ).pack(pady=5, padx=10, fill="x")
        self.room_type_var = ctk.StringVar(value="Economy")
        ctk.CTkOptionMenu(
            form_frame,
            values=["Economy", "Premium", "Deluxe"],
            variable=self.room_type_var,
            fg_color=self.header_color,
            button_color=self.button_color,
            button_hover_color=self.button_hover_color,
            text_color=self.text_color,
            font=("Arial", 14),
            corner_radius=10
        ).pack(pady=5, padx=10, fill="x")

        # Submit Button
        ctk.CTkButton(
            self,
            text="Add Room",
            command=self.add_room,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 16, "bold"),
            corner_radius=10
        ).pack(pady=20, padx=20, fill="x")

    def add_room(self):
        """Add a new room to the database."""
        room_number = self.room_number_entry.get().strip()
        room_type = self.room_type_var.get()

        if not room_number:
            messagebox.showerror("Input Error", "Room number is required.")
            return

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Check if the room type exists in the `rooms` table
            cursor.execute("SELECT DISTINCT price FROM rooms WHERE room_type = %s", (room_type,))
            room_type_data = cursor.fetchone()

            if not room_type_data:
                messagebox.showerror("Error", f"Room type '{room_type}' not found in the database.")
                return

            room_price = room_type_data["price"]

            # Insert the new room into the database
            cursor.execute("""
                INSERT INTO rooms (room_number, room_type, price, is_occupied)
                VALUES (%s, %s, %s, FALSE)
            """, (room_number, room_type, room_price))
            conn.commit()
            messagebox.showinfo("Success", f"Room {room_number} added successfully with a fixed price of ₱{room_price:.2f}.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add room: {e}")
        finally:
            cursor.close()
            conn.close()