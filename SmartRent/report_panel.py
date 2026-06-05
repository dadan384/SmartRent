import customtkinter as ctk
from db import get_db_connection
import csv
from tkinter import filedialog
from tkinter import messagebox

class ReportPanel(ctk.CTkFrame):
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
            text="Reports Panel",
            font=("Arial", 24, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        # Summary Section Header
        ctk.CTkLabel(
            self,
            text="Summary Statistics",
            font=("Arial", 18, "bold"),
            text_color=self.text_color
        ).pack(pady=10)

        # Summary Section
        self.summary_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=10)
        self.summary_frame.pack(padx=20, pady=10, fill="x")

        self.summary_label = ctk.CTkLabel(
            self.summary_frame,
            text="Loading summary...",
            font=("Arial", 14),
            text_color=self.text_color,
            justify="left",
            anchor="w"
        )
        self.summary_label.pack(padx=10, pady=10, anchor="w")

        # Export Button
        export_btn = ctk.CTkButton(
            self,
            text="Export Tenant Data to CSV",
            command=self.export_to_csv,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 14, "bold"),
            corner_radius=10
        )
        export_btn.pack(pady=20)

        # Load summary data
        self.show_summary()

    def export_to_csv(self):
        """Export tenant data to a CSV file."""
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tenants")
            data = cursor.fetchall()
            columns = [i[0] for i in cursor.description]
            cursor.close()
            conn.close()

            with open(file_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(data)

            messagebox.showinfo("Success", f"Tenant data exported successfully to {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export tenant data: {e}")

    def show_summary(self):
        """Fetch and display summary statistics."""
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # Fetch total tenants
            cursor.execute("SELECT COUNT(*) FROM tenants")
            total_tenants = cursor.fetchone()[0]

            # Fetch total balance due
            cursor.execute("SELECT SUM(balance) FROM tenants")
            total_balance = cursor.fetchone()[0] or 0

            # Fetch room occupancy
            cursor.execute("SELECT COUNT(*) FROM rooms WHERE is_occupied = TRUE")
            occupied = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM rooms")
            total_rooms = cursor.fetchone()[0]

            cursor.close()
            conn.close()

            # Update summary label
            stats = f"""
            Total Tenants: {total_tenants}
            Total Balance Due: ₱{total_balance:,.2f}
            Rooms Occupied: {occupied}/{total_rooms}
            """
            self.summary_label.configure(text=stats.strip())
        except Exception as e:
            self.summary_label.configure(text="Failed to load summary data.")
            messagebox.showerror("Error", f"Failed to load summary: {e}")