import customtkinter as ctk
from tkinter import messagebox
from db import get_db_connection
import os

class CheckoutPanel(ctk.CTkFrame):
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
            text="Tenant Checkout Panel",
            font=("Arial", 24, "bold"),
            text_color=self.text_color
        ).pack(pady=20)

        # Container for tenant list
        self.container = ctk.CTkFrame(self, fg_color=self.bg_color)
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        # Load tenants for checkout
        self.load_checkouts()

    def load_checkouts(self):
        """Load tenants with their details for checkout."""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT t.tenant_id, t.name, t.room_number, t.balance, r.room_type
            FROM tenants t
            JOIN rooms r ON t.room_number = r.room_number
        """)
        tenants = cursor.fetchall()
        cursor.close()
        conn.close()

        # Clear the container before reloading tenants
        for widget in self.container.winfo_children():
            widget.destroy()

        if not tenants:
            ctk.CTkLabel(
                self.container,
                text="No tenants available for checkout.",
                font=("Arial", 16),
                text_color=self.text_color
            ).pack(pady=20)
            return

        for tenant in tenants:
            info = (
                f"Name: {tenant['name']} | Room: {tenant['room_number']} ({tenant['room_type']}) | "
                f"Balance: ₱{tenant['balance']:.2f}"
            )

            row = ctk.CTkFrame(self.container, fg_color=self.header_color)
            row.pack(fill="x", padx=10, pady=5)

            ctk.CTkLabel(
                row,
                text=info,
                anchor="w",
                text_color=self.text_color,
                font=("Arial", 14)
            ).pack(side="left", padx=10)

            ctk.CTkButton(
                row,
                text="Check Out",
                command=lambda tid=tenant['tenant_id'], room=tenant['room_number']: self.checkout(tid, room),
                fg_color=self.button_color,
                hover_color=self.button_hover_color,
                text_color="white",
                font=("Arial", 12, "bold"),
                corner_radius=10
            ).pack(side="right", padx=10)

            # Force Checkout Button
            ctk.CTkButton(
                row,
                text="Force Checkout",
                command=lambda tid=tenant['tenant_id'], room=tenant['room_number']: self.force_checkout(tid, room),
                fg_color=self.button_color,            # Match regular checkout button color
                hover_color=self.button_hover_color,    # Match regular checkout button hover color
                text_color="white",
                font=("Arial", 12, "bold"),
                corner_radius=10
            ).pack(side="right", padx=10)

    def checkout(self, tenant_id, room_number, change=0):
        """Process tenant checkout, log it in the database, save to checkout2, and generate a PDF receipt."""
        from datetime import datetime
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        import os

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Fetch tenant details
            cursor.execute("SELECT balance, name FROM tenants WHERE tenant_id = %s", (tenant_id,))
            tenant = cursor.fetchone()
            if not tenant:
                messagebox.showerror("Error", "Tenant not found.")
                return

            # Check if the tenant has an outstanding balance
            if tenant["balance"] > 0:
                messagebox.showwarning("Cannot Checkout", f"{tenant['name']} still has a balance of ₱{tenant['balance']:.2f}.")
                return

            # Ask for an optional reason for checkout
            reason = ctk.CTkInputDialog(title="Checkout Reason", text="Enter reason (optional):").get_input()

            # Confirm the checkout action
            confirm = messagebox.askyesno("Confirm Checkout", f"Check out tenant from Room {room_number}?")
            if not confirm:
                return

            # Get the current date and time for the checkout
            checkout_date = datetime.now()

            # Log the checkout in the `checkout2` table
            cursor.execute("""
                INSERT INTO checkout2 (tenant_id, tenant_name, room_number, checkout_date, balance, reason)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (tenant_id, tenant['name'], room_number, checkout_date, tenant['balance'], reason))

            # Remove the tenant from the tenants table
            cursor.execute("DELETE FROM tenants WHERE tenant_id = %s", (tenant_id,))

            # Update the room status to make it available
            cursor.execute("UPDATE rooms SET is_occupied = FALSE WHERE room_number = %s", (room_number,))

            # Commit all changes to the database
            conn.commit()

            # Notify the user of a successful checkout
            msg = f"{tenant['name']} checked out. Room {room_number} is now available."
            if change > 0:
                msg += f"\nChange to return: ₱{change:.2f}"
            messagebox.showinfo("Success", msg)
            
            # Generate a PDF receipt
            receipt_file = f"receipt_{tenant_id}_{checkout_date.strftime('%Y%m%d%H%M%S')}.pdf"
            self.generate_pdf_receipt(receipt_file, tenant, room_number, checkout_date, reason)

            # Refresh the checkout list
            self.load_checkouts()

            # Update the CheckoutHistoryPanel
            if hasattr(self.master, 'checkout_history_panel'):
                self.master.checkout_history_panel.load_history()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to process checkout: {e}")
        finally:
            cursor.close()
            conn.close()

    def force_checkout(self, tenant_id, room_number):
        """Force checkout regardless of balance."""
        from datetime import datetime
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        import os

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        try:
            # Fetch tenant details
            cursor.execute("SELECT balance, name FROM tenants WHERE tenant_id = %s", (tenant_id,))
            tenant = cursor.fetchone()
            if not tenant:
                messagebox.showerror("Error", "Tenant not found.")
                return

            # Ask for an optional reason for checkout
            reason = ctk.CTkInputDialog(title="Force Checkout Reason", text="Enter reason (optional):").get_input()

            # Confirm the force checkout action
            confirm = messagebox.askyesno(
                "Force Checkout",
                f"Force check out tenant from Room {room_number}?\nThis will proceed even if there is an outstanding balance."
            )
            if not confirm:
                return

            # Get the current date and time for the checkout
            checkout_date = datetime.now()

            # Log the checkout in the `checkout2` table
            cursor.execute("""
                INSERT INTO checkout2 (tenant_id, tenant_name, room_number, checkout_date, balance, reason)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (tenant_id, tenant['name'], room_number, checkout_date, tenant['balance'], reason))

            # Remove the tenant from the tenants table
            cursor.execute("DELETE FROM tenants WHERE tenant_id = %s", (tenant_id,))

            # Update the room status to make it available
            cursor.execute("UPDATE rooms SET is_occupied = FALSE WHERE room_number = %s", (room_number,))

            # Commit all changes to the database
            conn.commit()

            # Notify the user of a successful checkout
            messagebox.showinfo("Success", f"{tenant['name']} force checked out. Room {room_number} is now available.")
            
            # Generate a PDF receipt
            receipt_file = f"receipt_{tenant_id}_{checkout_date.strftime('%Y%m%d%H%M%S')}_force.pdf"
            self.generate_pdf_receipt(receipt_file, tenant, room_number, checkout_date, reason)

            # Refresh the checkout list
            self.load_checkouts()

            # Update the CheckoutHistoryPanel
            if hasattr(self.master, 'checkout_history_panel'):
                self.master.checkout_history_panel.load_history()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", f"Failed to process force checkout: {e}")
        finally:
            cursor.close()
            conn.close()

    def generate_pdf_receipt(self, file_name, tenant, room_number, checkout_date, reason):
        """Generate a clean and organized black and white PDF receipt for the tenant checkout."""
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        try:
            c = canvas.Canvas(file_name, pagesize=letter)
            width, height = letter

            # Draw a border with rounded corners (black)
            c.setLineWidth(2)
            c.setStrokeColorRGB(0, 0, 0)
            c.roundRect(30, 30, width - 60, height - 60, 20)

            y = height - 50

            # Draw the logo image at the top center
            logo_path = r"C:/Users/John Andrew/Downloads/tigger-removebg-preview.png"
            logo_width = 60
            logo_height = 60
            try:
                c.drawImage(logo_path, (width - logo_width) / 2, y - logo_height / 2, width=logo_width, height=logo_height, mask='auto')
                y -= (logo_height + 20)
            except Exception as img_e:
                # If image fails to load, skip and continue
                y -= 40

            # Business Info Section
            c.setFont("Helvetica-Bold", 18)
            c.setFillColorRGB(0, 0, 0)
            c.drawCentredString(width / 2, y, "SmartRent")
            y -= 20
            c.setFont("Helvetica", 12)
            c.drawCentredString(width / 2, y, "Our Lady of Fatima University")
            y -= 15
            c.drawCentredString(width / 2, y, "Contact: 69696969")

            # Header Section
            y -= 30
            c.setFont("Helvetica-Bold", 16)
            c.drawCentredString(width / 2, y, "CHECKOUT RECEIPT")

            # Decorative line
            y -= 10
            c.setStrokeColorRGB(0, 0, 0)
            c.setLineWidth(1)
            c.line(80, y, width - 80, y)

            # Thank you message
            y -= 25
            c.setFont("Helvetica-Oblique", 12)
            c.drawCentredString(width / 2, y, "Thank you for staying with us!")

            # Date Section
            y -= 30
            c.setFont("Helvetica-Bold", 11)
            c.drawCentredString(width / 2, y, f"Date: {checkout_date.strftime('%Y-%m-%d %H:%M:%S')}")

            # Tenant Details Section
            y -= 35
            c.setFont("Helvetica-Bold", 12)
            c.drawCentredString(width / 2, y, "Tenant Details")
            y -= 20
            c.setFont("Helvetica", 11)
            c.drawCentredString(width / 2, y, f"Name: {tenant['name']}")
            y -= 16
            c.drawCentredString(width / 2, y, f"Room Number: {room_number}")
            y -= 16
            c.drawCentredString(width / 2, y, f"Balance: ₱{tenant['balance']:.2f}")

            # Reason Section
            y -= 30
            c.setFont("Helvetica-Bold", 12)
            c.drawCentredString(width / 2, y, "Reason for Checkout")
            y -= 20
            c.setFont("Helvetica", 11)
            c.drawCentredString(width / 2, y, reason or "No reason provided")

            # Footer Section
            y = 60
            c.setFont("Helvetica-Oblique", 10)
            c.drawCentredString(width / 2, y, "We hope to see you again soon!")

            # Save the PDF
            c.save()

            # Notify the user
            messagebox.showinfo("Receipt Generated", f"Receipt saved as {file_name}")

            # Automatically open the PDF (optional)
            os.startfile(file_name)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate receipt: {e}")