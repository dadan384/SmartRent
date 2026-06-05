import customtkinter as ctk
from db import get_db_connection

class RoomStatus(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill="both", expand=True)

        # Add a header
        ctk.CTkLabel(
            self,
            text="Room Status Overview",
            font=("Arial", 24, "bold"),
            text_color="#4E1F00"
        ).pack(pady=20)

        # Add a legend for room status
        legend_frame = ctk.CTkFrame(self, fg_color="transparent")
        legend_frame.pack(pady=10)

        ctk.CTkLabel(
            legend_frame,
            text="Legend:",
            font=("Arial", 14, "bold"),
            text_color="#4E1F00"
        ).grid(row=0, column=0, padx=10)

        ctk.CTkLabel(
            legend_frame,
            text="Available",
            font=("Arial", 12),
            text_color="green"
        ).grid(row=0, column=1, padx=10)

        ctk.CTkLabel(
            legend_frame,
            text="Occupied",
            font=("Arial", 12),
            text_color="red"
        ).grid(row=0, column=2, padx=10)

        # Load and display rooms
        self.load_rooms()

    def load_rooms(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT room_number, is_occupied FROM rooms")
        rooms = cursor.fetchall()
        cursor.close()
        conn.close()

        # Create a grid for room buttons
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(padx=20, pady=20)

        for index, (room, occupied) in enumerate(rooms):
            color = "red" if occupied else "green"
            status_text = "Occupied" if occupied else "Available"
            btn = ctk.CTkButton(
                grid,
                text=f"Room {room}\n{status_text}",
                fg_color=color,
                text_color="white",
                font=("Arial", 12, "bold"),
                corner_radius=10,
                hover_color="#4E1F00" if occupied else "#008000"
            )
            btn.grid(row=index // 4, column=index % 4, padx=10, pady=10)
