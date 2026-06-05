import customtkinter as ctk
from PIL import Image  # Add this import for image handling
from tenant_panel import TenantsPanel
from room_status import RoomStatus
from payment_panel import PaymentsPanel
from report_panel import ReportPanel
from add_tenant import AddTenantPanel
from checkout_panel import CheckoutPanel
from checkout_history_panel import CheckoutHistoryPanel
from addroom import AddRoomPanel
from logout import logout


class Dashboard(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill="both", expand=True)

        # Set the color palette
        self.bg_color = "#F8F4E1"
        self.sidebar_color = "#FEBA17"
        self.sidebar_text_color = "#4E1F00"
        self.content_bg_color = "#F8F4E1"
        self.button_hover_color = "#74512D"

        # Set the background color for the main frame
        self.configure(fg_color=self.bg_color)  # Use fg_color instead of bg

        # Sidebar
        sidebar = ctk.CTkFrame(self, width=200, fg_color=self.sidebar_color)
        sidebar.pack(side="left", fill="y")

        # --- Add Logo at the Top of Sidebar ---
        logo_path = r"C:/Users/John Andrew/Downloads/tigger-removebg-preview.png"  # Use the full path
        logo_image = ctk.CTkImage(light_image=Image.open(logo_path), size=(80, 80))
        logo_label = ctk.CTkLabel(sidebar, image=logo_image, text="")
        logo_label.pack(pady=(20, 10))

        # Content area
        self.content = ctk.CTkFrame(self, fg_color=self.content_bg_color)
        self.content.pack(side="right", fill="both", expand=True)

        # Sidebar buttons
        buttons = [
            ("Room Status", self.show_room_status),
            ("Tenant Info", self.show_tenant_panel),
            ("Payments", self.show_payment_panel),
            ("Reports", self.show_report_panel),
            ("Add Tenant", self.show_add_tenant),
            ("Tenant Checkout", self.show_checkout),
            ("Checkout History", self.show_checkout_history),
            ("Add Room", self.show_add_room),
            ("Logout", lambda: logout(self)),  # <-- Logout button
        ]

        for text, command in buttons:
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                fg_color=self.sidebar_text_color,
                hover_color=self.button_hover_color,
                text_color="white",
                font=("Arial", 14, "bold"),
                corner_radius=10,
            )
            btn.pack(pady=10, padx=20, fill="x")

        # Show the default panel
        self.show_room_status()

    def clear_content(self):
        """Clear the content area."""
        for widget in self.content.winfo_children():
            widget.destroy()

    def show_room_status(self):
        """Show the Room Status panel."""
        self.clear_content()
        RoomStatus(self.content)

    def show_tenant_panel(self):
        """Show the Tenant Info panel."""
        self.clear_content()
        TenantsPanel(self.content)

    def show_payment_panel(self):
        """Show the Payments panel."""
        self.clear_content()
        PaymentsPanel(self.content)

    def show_report_panel(self):
        """Show the Reports panel."""
        self.clear_content()
        ReportPanel(self.content)

    def show_add_tenant(self):
        """Show the Add Tenant panel."""
        self.clear_content()
        AddTenantPanel(self.content)

    def show_checkout(self):
        """Show the Tenant Checkout panel."""
        self.clear_content()
        CheckoutPanel(self.content)

    def show_checkout_history(self):
        """Show the Checkout History panel."""
        self.clear_content()
        CheckoutHistoryPanel(self.content)

    def show_add_room(self):
        """Show the Add Room panel."""
        self.clear_content()
        AddRoomPanel(self.content)
