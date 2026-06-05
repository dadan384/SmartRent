import customtkinter as ctk
from db import get_db_connection
from tkinter import filedialog, messagebox
import csv
from datetime import datetime
from decimal import Decimal  # For precise financial calculations

class PaymentsPanel(ctk.CTkFrame):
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
            text="Payments Panel",
            font=("Arial", 24, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        # Scrollable frame for tenant balances
        self.scrollable_frame = ctk.CTkScrollableFrame(self, width=800, height=400, fg_color=self.bg_color)
        self.scrollable_frame.pack(padx=20, pady=10, fill="both", expand=True)

        # Export button
        self.export_csv_btn = ctk.CTkButton(
            self,
            text="Export Payments to CSV",
            command=self.export_payments_csv,
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 14, "bold"),
            corner_radius=10
        )
        self.export_csv_btn.pack(pady=10)

        self.load_payments()

    def load_payments(self):
        """Load tenants and their balances from the database and display them."""
        # Clear the scrollable frame
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT t.tenant_id, t.name, t.room_number, t.balance
                FROM tenants t
                WHERE t.balance > 0
            """)
            tenants = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load tenants: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not tenants:
            ctk.CTkLabel(
                self.scrollable_frame,
                text="No tenants with outstanding balances.",
                font=("Arial", 14, "italic"),
                text_color=self.text_color
            ).pack(pady=20)
            return

        # Display tenants with balances
        for tenant in tenants:
            tenant_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="#FFFFFF", corner_radius=10)
            tenant_frame.pack(fill="x", padx=10, pady=5)

            tenant_info = (
                f"Tenant: {tenant['name']} | Room: {tenant['room_number']} | "
                f"Balance: ₱{tenant['balance']:.2f}"
            )
            
            ctk.CTkLabel(
                tenant_frame,
                text=tenant_info,
                anchor="w",
                text_color=self.text_color,
                font=("Arial", 12)
            ).pack(side="left", padx=10)

            ctk.CTkButton(
                tenant_frame,
                text="Pay",
                command=lambda tid=tenant['tenant_id'], balance=tenant['balance']: self.open_payment_window(tid, balance),
                fg_color=self.button_color,
                hover_color=self.button_hover_color,
                text_color="white",
                font=("Arial", 12, "bold"),
                corner_radius=10
            ).pack(side="right", padx=10)

    def open_payment_window(self, tenant_id, remaining_balance):
        """Open a window where the user can input payment amount for a specific tenant."""
        self.payment_window = ctk.CTkToplevel(self)
        self.payment_window.title("Payment Entry")
        self.payment_window.geometry("400x300")
        self.payment_window.configure(fg_color=self.bg_color)

        ctk.CTkLabel(
            self.payment_window,
            text=f"Remaining Balance: ₱{remaining_balance:.2f}",
            font=("Arial", 16, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        self.payment_amount_entry = ctk.CTkEntry(
            self.payment_window,
            placeholder_text="Enter Payment Amount",
            fg_color="#FFFFFF",
            text_color=self.text_color,
            font=("Arial", 14),
            corner_radius=10
        )
        self.payment_amount_entry.pack(pady=10, padx=20, fill="x")

        ctk.CTkButton(
            self.payment_window,
            text="Process Payment",
            command=lambda: self.process_payment(tenant_id, remaining_balance),
            fg_color=self.button_color,
            hover_color=self.button_hover_color,
            text_color="white",
            font=("Arial", 14, "bold"),
            corner_radius=10
        ).pack(pady=20)

    def process_payment(self, tenant_id, remaining_balance):
        """Process a payment, update the balance, and insert the payment into the database."""
        try:
            payment_amount = self.payment_amount_entry.get().strip()
            if not payment_amount:
                messagebox.showerror("Error", "Payment amount is required.")
                return

            payment_amount = Decimal(payment_amount)
            if payment_amount <= 0:
                messagebox.showerror("Error", "Payment amount must be greater than zero.")
                return

            change = Decimal("0.00")
            if payment_amount >= remaining_balance:
                change = payment_amount - remaining_balance
                payment_to_apply = remaining_balance
                new_balance = Decimal("0.00")
            else:
                payment_to_apply = payment_amount
                new_balance = remaining_balance - payment_amount

            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)

            # Insert payment record into the database
            payment_date = datetime.now()
            cursor.execute("""
                INSERT INTO payments (tenant_id, amount, payment_date)
                VALUES (%s, %s, %s)
            """, (tenant_id, payment_to_apply, payment_date))

            # Update tenant's remaining balance
            cursor.execute("""
                UPDATE tenants
                SET balance = %s
                WHERE tenant_id = %s
            """, (new_balance, tenant_id))

            conn.commit()

            if change > 0:
                messagebox.showinfo("Change", f"Payment exceeds balance. Change: ₱{change:.2f}\nRemaining balance: ₱{new_balance:.2f}")
            else:
                messagebox.showinfo("Success", f"Payment of ₱{payment_to_apply:.2f} has been processed. Remaining balance: ₱{new_balance:.2f}")

            # Close the payment window and refresh the payments list
            self.payment_window.destroy()
            self.load_payments()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to process payment: {e}")
        finally:
            cursor.close()
            conn.close()

    def export_payments_csv(self):
        """Export payments data to a CSV file."""
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT p.payment_id, p.tenant_id, p.amount, p.payment_date, t.name AS tenant_name, t.room_number
                FROM payments p
                LEFT JOIN tenants t ON p.tenant_id = t.tenant_id
            """)
            payments = cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch payments for export: {e}")
            return
        finally:
            cursor.close()
            conn.close()

        if not payments:
            messagebox.showinfo("No Data", "No payments available to export.")
            return

        # File save dialog to select path for CSV
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        try:
            with open(file_path, mode="w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Payment ID", "Tenant ID", "Tenant Name", "Room", "Amount", "Payment Date"])
                for payment in payments:
                    writer.writerow([
                        payment["payment_id"],
                        payment["tenant_id"],
                        payment["tenant_name"],
                        payment["room_number"],
                        payment["amount"],
                        payment["payment_date"].strftime("%Y-%m-%d %H:%M")
                    ])
            messagebox.showinfo("Success", f"Payments exported successfully to {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export payments: {e}")