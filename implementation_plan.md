# INR Currency and Banking Options Implementation

## Goal Description
The user wants to localize the store for the Indian market by changing the currency from USD ($) to INR (₹) and adding multiple banking options (UPI, Cards, Net Banking) to the checkout process.

## Proposed Changes

### Database Models ([core/models.py](file:///d:/REFURB%20STORE/core/models.py))
- **Order:**
  - [MODIFY] Add `payment_method` field to store the user's choice (e.g., 'UPI', 'CARD', 'NET_BANKING', 'COD').

### Currency Localization
- **Data Population ([populate_devices.py](file:///d:/REFURB%20STORE/populate_devices.py)):**
  - [MODIFY] Scale existing price points from USD to INR (e.g., $1000 -> ₹80,000).
  - [MODIFY] Update currency symbols in the script if any.
- **Templates:**
  - [MODIFY] Replace all `$` symbols with `₹` in:
    - [home.html](file:///d:/REFURB%20STORE/templates/home.html)
    - [category.html](file:///d:/REFURB%20STORE/templates/category.html)
    - [product_detail.html](file:///d:/REFURB%20STORE/templates/product_detail.html)
    - [cart.html](file:///d:/REFURB%20STORE/templates/cart.html)
    - [wishlist.html](file:///d:/REFURB%20STORE/templates/wishlist.html)
    - [checkout.html](file:///d:/REFURB%20STORE/templates/checkout.html)

### Checkout Enhancement ([templates/checkout.html](file:///d:/REFURB%20STORE/templates/checkout.html))
- **UI Components:**
  - [MODIFY] Replace the simple COD radio button with a clean, branded selection UI for:
    - **UPI** (Google Pay, PhonePe, Paytm)
    - **Credit/Debit Cards** (Visa, Master, RuPay)
    - **Net Banking**
    - **Cash on Delivery**
  - [MODIFY] Add subtle icons for each payment method to enhance the "Banking Options" feel.

### Views ([core/views.py](file:///d:/REFURB%20STORE/core/views.py))
- **Checkout View:**
  - [MODIFY] Handle the new `payment_method` field during order creation.

## User Account and Document Generation

### Database Models ([core/models.py](file:///d:/REFURB%20STORE/core/models.py))
- **User:**
  - [MODIFY] Add `phone_number` and `address` (default shipping address) fields to the custom User model.

### UI/UX - Account Management
- **Profile Settings ([templates/profile.html](file:///d:/REFURB%20STORE/templates/profile.html)):** [NEW]
  - Form to update personal details (First Name, Last Name, Phone, Address).
  - Clean, professional card-based layout.
- **Order History ([templates/orders.html](file:///d:/REFURB%20STORE/templates/orders.html)):** [NEW]
  - Table or list of all past orders.
  - Status indicators (Paid, Shipped, etc.).
  - Action buttons: "Download Invoice", "Download Warranty".

### Document Generation ([core/utils.py](file:///d:/REFURB%20STORE/core/utils.py))
- [NEW] Create utility functions using `xhtml2pdf` to:
  - Generate an HTML template for Invoice.
  - Generate an HTML template for Warranty.
  - Convert these HTML strings to PDF bytes for browser download.

### Routing ([core/urls.py](file:///d:/REFURB%20STORE/core/urls.py) and [core/views.py](file:///d:/REFURB%20STORE/core/views.py))
- [MODIFY] Add URLs/Views for `/account/profile/`, `/account/orders/`, `/order/<id>/invoice/`, and `/order/<id>/warranty/`.
- [MODIFY] Update [base.html](file:///d:/REFURB%20STORE/templates/base.html) navigation dropdown to link to these new pages.

## Admin Order Management

### Database Models ([core/models.py](file:///d:/REFURB%20STORE/core/models.py))
- **Order:**
  - [MODIFY] Add [status](file:///d:/REFURB%20STORE/core/views.py#272-287) field with choices: `['PENDING', 'ACCEPTED', 'SHIPPED', 'DELIVERED', 'CANCELLED']`. Default to `PENDING`.

### Backend Views ([core/views.py](file:///d:/REFURB%20STORE/core/views.py))
- **Admin Orders Dashboard ([admin_orders](file:///d:/REFURB%20STORE/core/views.py#263-271)):** [NEW]
  - View accessible only to users with the `ADMIN` role.
  - Lists all orders, grouped or sorted by date.
- **Update Order Status ([update_order_status](file:///d:/REFURB%20STORE/core/views.py#272-287)):** [NEW]
  - POST request handler to change an order's status and redirect back to the dashboard.

### Frontend Templates
- **Admin Dashboard ([templates/admin_orders.html](file:///d:/REFURB%20STORE/templates/admin_orders.html)):** [NEW]
  - Responsive table showing Customer name, Item, Date, Current Status, and Action buttons.
  - Visual status badges (e.g., Orange for Pending, Green for Accepted).

### Navigation
- **Header ([templates/base.html](file:///d:/REFURB%20STORE/templates/base.html)):**
  - [MODIFY] Add "Admin Panel" link in the user dropdown, visible only to `ADMIN` users.

## Selling & Repair Services

### Database Models ([core/models.py](file:///d:/REFURB%20STORE/core/models.py))
- **ServiceRequest:** [NEW]
  - `request_type`: Choices `['SELL', 'REPAIR']`.
  - `device_details`: Text field for brand, model, condition.
  - `contact_phone`: String.
  - [status](file:///d:/REFURB%20STORE/core/views.py#272-287): Choices `['PENDING', 'CONTACTED', 'COMPLETED', 'CANCELLED']`.
  - `user`: ForeignKey to User (nullable for guest requests if needed).

### Backend Views ([core/views.py](file:///d:/REFURB%20STORE/core/views.py))
- **Sell Device View (`sell_device`):** [NEW]
  - Renders a form to collect device details for selling.
  - Saves to `ServiceRequest` model.
- **Request Repair View (`request_repair`):** [NEW]
  - Renders a form to collect repair details.
  - Saves to `ServiceRequest` model.

### Frontend Templates
- **Sell Form (`templates/sell_device.html`):** [NEW]
  - Premium form with fields for brand, model, and condition.
- **Repair Form (`templates/request_repair.html`):** [NEW]
  - Form for describing the issue and device details.

## Navigation & Role Access

### Header ([templates/base.html](file:///d:/REFURB%20STORE/templates/base.html))
- **Main Nav**: Add "Sell" and "Repair" links next to categories.
- **User Dropdown**: 
  - If `role == 'ADMIN'`: Show "Admin Dashboard" and "Technician Dashboard".
  - If `role == 'TECHNICIAN'`: Show "Technician Dashboard".

## Verification Plan
1. **Service Requests**: Submit a Sell and a Repair request and verify they appear in the Admin/Database.
2. **Navigation**: Log in with different accounts (Admin, Tech, Customer) and verify the dropdown links only show what they should.
3. **Role Redirection**: Try accessing `/technician/` as a customer and ensure it redirects with an error.

