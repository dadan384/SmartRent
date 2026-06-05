import customtkinter as ctk
from db import get_db_connection
from tkinter import filedialog, messagebox
import csv

class CheckoutHistoryPanel(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill="both", expand=True)

        # Colors
        self.bg_color = "#F8F4E1"
        self.text_color = "#4E1F00"
        self.button_color = "#74512D"
        self.button_hover_color = "#4E1F00"

        self.configure(fg_color=self.bg_color)

        # Header
        ctk.CTkLabel(
            self,
            text="Checkout History",
            font=("Arial", 24, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        # Export CSV Button
        self.export_csv_btn = ctk.CTkButton(
            self,
            text="Export CSV",
            command=self.export_csv,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 12, "bold"),
            corner_radius=10
        )
        self.export_csv_btn.pack(pady=10)

        # Scrollable frame for history
        self.scrollable_frame = ctk.CTkScrollableFrame(self, width=800, height=500, fg_color=self.bg_color)
        self.scrollable_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.history = []
        self.load_history()

    def load_history(self):
        """Load checkout history from the `checkout2` table and display it."""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        sql = """
            SELECT checkout_id, checkout_date, room_number, reason, tenant_name
            FROM checkout2
            ORDER BY checkout_date DESC
        """

        try:
            cursor.execute(sql)
            self.history = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load checkout history: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not self.history:
            ctk.CTkLabel(
                self.scrollable_frame,
                text="No checkout records found.",
                font=("Arial", 14),
                text_color=self.text_color
            ).pack(pady=20)
            return

        for record in self.history:
            reason = record["reason"] if record["reason"] else "No reason provided"
            label_text = (
                f"Checkout ID: {record['checkout_id']} | "
                f"Tenant: {record['tenant_name'] or 'Deleted Tenant'} | "
                f"Room: {record['room_number']} | "
                f"Date: {record['checkout_date'].strftime('%Y-%m-%d %H:%M')} | "
                f"Reason: {reason}"
            )
            ctk.CTkLabel(
                self.scrollable_frame,
                text=label_text,
                anchor="w",
                wraplength=780,
                justify="left",
                text_color=self.text_color
            ).pack(pady=5, padx=10, anchor="w")

    def export_csv(self):
        """Export checkout history to a CSV file."""
        if not self.history:
            messagebox.showinfo("No Data", "No checkout history available to export.")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        try:
            with open(file_path, mode="w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Checkout ID", "Tenant", "Room", "Checkout Date", "Reason"])
                for r in self.history:
                    writer.writerow([
                        r["checkout_id"],
                        r["tenant_name"] or "Deleted Tenant",
                        r["room_number"],
                        r["checkout_date"].strftime("%Y-%m-%d %H:%M"),
                        r["reason"] or "No reason"
                    ])
            messagebox.showinfo("Success", f"Checkout history exported successfully to {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export checkout history: {e}")
