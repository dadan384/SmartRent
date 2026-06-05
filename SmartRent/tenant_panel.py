import customtkinter as ctk
from db import get_db_connection
from tkinter import filedialog, messagebox
import csv
from datetime import datetime
from tkcalendar import DateEntry
import tkinter as tk
from datetime import timedelta

class TenantsPanel(ctk.CTkFrame):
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
            text="Tenants Panel",
            font=("Arial", 24, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        # Scrollable frame for tenants list
        self.scrollable_frame = ctk.CTkScrollableFrame(self, width=800, height=400, fg_color=self.bg_color)
        self.scrollable_frame.pack(padx=20, pady=10, fill="both", expand=True)

        # Export button
        self.export_csv_btn = ctk.CTkButton(
            self,
            text="Export Tenants to CSV",
            command=self.export_tenants_csv,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 14, "bold"),
            corner_radius=10
        )
        self.export_csv_btn.pack(pady=10)

        self.load_tenants()

    def load_tenants(self):
        """Load tenants from the database and display them."""
        # Clear the scrollable frame
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Load tenants from DB
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT t.tenant_id, t.name, t.room_number, t.check_in_date, t.check_out_date, r.room_type, r.price 
                FROM tenants t
                LEFT JOIN rooms r ON t.room_number = r.room_number
            """)
            tenants = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load tenants: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not tenants:
            ctk.CTkLabel(self.scrollable_frame, text="No tenants found.", text_color=self.text_color).pack(pady=20)
            return

        # Display tenants in scrollable frame
        for tenant in tenants:
            # Calculate stay duration (days)
            check_out_date = tenant["check_out_date"] if tenant["check_out_date"] else datetime.now().date()
            check_in_date = tenant["check_in_date"]
            stay_duration = (check_out_date - check_in_date).days

            # Calculate the total price for the stay
            total_price = tenant["price"] * stay_duration

            # Dynamic color coding based on stay duration
            text_color = "green" if stay_duration <= 7 else "red"

            label_text = (
                f"Tenant ID: {tenant['tenant_id']} | Name: {tenant['name']} | "
                f"Room: {tenant['room_number']} ({tenant['room_type']}) | "
                f"Duration: {stay_duration} days | Total Price: ₱{total_price:.2f}"
            )
            row_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="#F8F4E1", corner_radius=10)
            row_frame.pack(fill="x", padx=10, pady=5)

            ctk.CTkLabel(
                row_frame,
                text=label_text,
                anchor="w",
                wraplength=600,
                justify="left",
                text_color=text_color
            ).pack(side="left", padx=10, pady=5)

            # Extend Stay Button
            ctk.CTkButton(
                row_frame,
                text="Extend Stay",
                fg_color="#74512D",
                hover_color="#4E1F00",
                text_color="white",
                font=("Arial", 12, "bold"),
                corner_radius=10,
                command=lambda t=tenant: self.extend_stay_calendar(t)
            ).pack(side="right", padx=5, pady=5)

    def export_tenants_csv(self):
        """Export tenants data to a CSV file."""
        # Fetch tenants from DB
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT t.tenant_id, t.name, t.room_number, t.check_in_date, t.check_out_date, r.room_type, r.price 
                FROM tenants t
                LEFT JOIN rooms r ON t.room_number = r.room_number
            """)
            tenants = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch tenants for export: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not tenants:
            messagebox.showinfo("No Data", "No tenants available to export.")
            return

        # File save dialog to select path for CSV
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        # Export tenants data to CSV
        try:
            with open(file_path, mode="w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Tenant ID", "Name", "Room", "Check-In Date", "Check-Out Date", "Duration (Days)", "Total Price"])
                for tenant in tenants:
                    # Calculate stay duration (days)
                    check_out_date = tenant["check_out_date"] if tenant["check_out_date"] else datetime.now().date()
                    check_in_date = tenant["check_in_date"]
                    stay_duration = (check_out_date - check_in_date).days

                    # Calculate total price for stay
                    total_price = tenant["price"] * stay_duration

                    writer.writerow([
                        tenant["tenant_id"], tenant["name"], tenant["room_number"], tenant["check_in_date"],
                        tenant["check_out_date"], stay_duration, total_price
                    ])
            messagebox.showinfo("Success", f"Tenants data exported successfully to {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export tenants data: {e}")

    def extend_stay_calendar(self, tenant):
        """Open a calendar dialog to extend the tenant's stay and update the database."""
        old_checkout_date = tenant["check_out_date"]
        if isinstance(old_checkout_date, datetime):
            old_checkout_date = old_checkout_date.date()

        top = tk.Toplevel(self)
        top.title("Extend Stay")
        top.geometry("300x200")
        ctk.CTkLabel(top, text=f"Current check-out: {old_checkout_date}", font=("Arial", 12, "bold")).pack(pady=10)

        cal = DateEntry(
            top,
            mindate=old_checkout_date + timedelta(days=1),
            date_pattern="yyyy-mm-dd",
            width=18,
            font=("Arial", 12)
        )
        cal.pack(pady=10)

        def on_confirm():
            new_checkout_date = cal.get_date()
            if new_checkout_date <= old_checkout_date:
                messagebox.showerror("Invalid Date", "New check-out date must be after the current check-out date.")
                return
            # Calculate additional days and price
            additional_days = (new_checkout_date - old_checkout_date).days
            additional_price = tenant["price"] * additional_days

            # Update the database
            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "UPDATE tenants SET check_out_date = %s, balance = balance + %s WHERE tenant_id = %s",
                    (new_checkout_date, additional_price, tenant["tenant_id"])
                )
                conn.commit()
                messagebox.showinfo("Success", f"Stay extended! New check-out: {new_checkout_date}\nAdditional charge: ₱{additional_price:.2f}")
                self.load_tenants()
                top.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to extend stay: {e}")
            finally:
                cursor.close()
                conn.close()

        ctk.CTkButton(
            top,
            text="Confirm",
            command=on_confirm,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 12, "bold"),
            corner_radius=10
        ).pack(pady=10)