import customtkinter as ctk
import calendar
import os
import json
import tkinter as tk
from PIL import Image
from tkinter import filedialog, messagebox
from tkinter import ttk
from datetime import datetime
from tkcalendar import DateEntry

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CALCULATOR_PROJECTS_FILE = os.path.join(BASE_DIR, "calculator_projects.json")
ctk.ThemeManager.load_theme = lambda x: None

PINK = "#FB6F92"
PINK_HOVER_SOFT = "#FFB3C6"
PINK_HOVER_DEEP = "#FF8FAB"
PINK_PRESS = "#F15F85"
PINK_LIGHT = "#FFE5EC"

border_color = "#E5E5E5" if ctk.get_appearance_mode()=="Light" else "#2A2A2A"
active_sidebar_btn = None
root = ctk.CTk()
style = ttk.Style(master=root)
root.geometry("1000x600")
root.title("Crosheyt")

def show_main_window():
    root.deiconify()
    root.lift()
    try:
        root.focus_force()
    except Exception:
        pass

ALL_IMAGES = []
recipes = []
orders = []
sales_data = {}
generated_receipts = []
sales_categories = ["Frog", "Bunny", "Rose", "Couple Doll"]
fee_library = []  # List of dicts: {name, description, amount}
quoted_price_global = {"value": 0.0}   # Shared between Calculator → New Sale / Receipts
current_page = "home"
dropdown_window = None
recipe_workspace = {"mode": "browse", "selected_index": None}

LIGHT = {
    "bg": "#FFF8FA",
    "card": "#FFFFFF",
    "card_soft": "#FFF0F4",
    "card_pop": "#FFEAF1",
    "text": "#4B2E38",
    "subtext": "#8C6873",
    "border": "#FFD7E1",
    "input": "#FFF9FB",
    "topbar": "#FFB3C6",
    "sidebar": "#FFC2D1",
    "sidebar_hover": "#FFB3C6",
    "sidebar_text": "#6E3E4D",
    "selected_bg": "#FFE5EC",
    "selected_text": "#D94F73",
    "accent_deep": "#A0435F"
}

DARK = {
    "bg": "#22181D",
    "card": "#2E2127",
    "card_soft": "#392930",
    "card_pop": "#46313A",
    "text": "#FFF3F7",
    "subtext": "#D9B7C3",
    "border": "#6E4B58",
    "input": "#312329",
    "topbar": "#9E697D",
    "sidebar": "#281C22",
    "sidebar_hover": "#3A2830",
    "sidebar_text": "#FBE3EA",
    "selected_bg": "#533640",
    "selected_text": "#FFDCE7",
    "accent_deep": "#FFE7EE"
}

def load_image(file, size=(90, 90)):
    try:
        return load_image_path(os.path.join(BASE_DIR, file), size)

    except Exception as e:
        print("IMAGE ERROR:", file, e)
        return None

def load_image_path(file_path, size=(90, 90)):
    try:
        img = Image.open(file_path)

        photo = ctk.CTkImage(
            light_image=img,
            dark_image=img,
            size=size
        )

        ALL_IMAGES.append(photo)
        return photo

    except Exception as e:
        print("IMAGE ERROR:", file_path, e)
        return None
THEME = {}
def apply_theme_values():
    global THEME
    THEME = DARK if ctk.get_appearance_mode().lower() == "dark" else LIGHT
ctk.set_appearance_mode("light")

root.after(150, show_main_window)
apply_theme_values()

def get_theme():
    return THEME

def load_saved_calculator_projects():
    if not os.path.exists(CALCULATOR_PROJECTS_FILE):
        return {}

    try:
        with open(CALCULATOR_PROJECTS_FILE, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}

def write_saved_calculator_projects(projects):
    with open(CALCULATOR_PROJECTS_FILE, "w", encoding="utf-8") as handle:
        json.dump(projects, handle, indent=4)

def next_order_id():
    if not orders:
        return 1
    return max(order.get("id", 0) for order in orders) + 1

def format_php(value):
    try:
        amount = float(value)
    except (TypeError, ValueError):
        amount = 0.0
    return f"PHP {amount:,.2f}"

def next_receipt_id():
    if not generated_receipts:
        return "RCPT-0001"
    return f"RCPT-{len(generated_receipts) + 1:04d}"

def open_recipe_workspace(mode="browse", index=None):
    recipe_workspace["mode"] = mode
    recipe_workspace["selected_index"] = index
    show_page("recipe")
    
def animate_press(btn, normal, press):
    btn.configure(fg_color=press)
    root.after(120, lambda: btn.configure(fg_color=normal))

def toggle_dark():
    ctk.set_appearance_mode(
        "dark" if ctk.get_appearance_mode() == "Light" else "light"
    )
    apply_theme_values()
    show_page(current_page)

def show_page(page):
    global current_page, active_sidebar_btn
    current_page = page

    for w in main_frame.winfo_children():
        w.destroy()

    if page == "home":
        build_home_modern()
    elif page == "recipe":
        build_recipe()
    elif page == "add_recipe":
        build_add_recipe()
    elif page == "new_sale":
        build_new_sale()
    elif page == "orders":
        build_orders()
    elif page == "calculator":
        build_calculator()
    elif page == "receipts":
        build_sales_list()

    if page in nav_buttons:
        active_sidebar_btn = nav_buttons.get(page)

    update_all_widgets()
    if main_frame.winfo_children():
        animate_page_in(main_frame.winfo_children()[0])

top = ctk.CTkFrame(root, height=72, fg_color=(LIGHT["topbar"], DARK["topbar"]))
top.tkraise()
top.pack(fill="x")
top.lift()
top.pack_propagate(False)
def toggle_sidebar():
    global sidebar_expanded

    def animate(start, end, step):
        if (step > 0 and start > end) or (step < 0 and start < end):
            return

        sidebar.configure(width=start)
        sidebar_shell.configure(width=max(start + 20, 0))
        root.after(10, lambda: animate(start + step, end, step))

    if sidebar_expanded:
        animate(212, 0, -24)
        root.after(220, sidebar_shell.pack_forget)
    else:
        sidebar_shell.pack(side="left", fill="y", padx=(0, 10), pady=(0, 10))
        animate(0, 212, 24)

    sidebar_expanded = not sidebar_expanded

toggle_btn = ctk.CTkButton(
    top,
    text="☰",
    width=40,
    height=40,
    fg_color="#D94362",
    hover_color=PINK_HOVER_DEEP,
    command=toggle_sidebar
)
toggle_btn.pack_forget()

brand_wrap = ctk.CTkFrame(top, fg_color="transparent")
brand_wrap.pack(side="left", fill="y", padx=14, pady=10)

brand_chip = ctk.CTkFrame(brand_wrap, fg_color="white", corner_radius=22, border_width=1, border_color=LIGHT["border"])
brand_chip.pack(fill="y")

brand_logo = load_image("logo.png", (34, 34))
if brand_logo:
    brand_logo_label = ctk.CTkLabel(brand_chip, image=brand_logo, text="")
    brand_logo_label.pack(side="left", padx=(16, 10), pady=12)
    brand_logo_label.image = brand_logo

brand_text = ctk.CTkFrame(brand_chip, fg_color="transparent")
brand_text.pack(side="left", pady=12, padx=(0, 18))

brand_title = ctk.CTkLabel(
    brand_text,
    text="Crosheyt",
    font=("Segoe UI Semibold", 20),
    text_color=LIGHT["accent_deep"]
)
brand_title.pack(anchor="w")

def get_theme_icon():
    return "🌙" if ctk.get_appearance_mode() == "Light" else "☀️"

settings_btn = ctk.CTkButton(
    top,
    text=get_theme_icon(),
    font=("Segoe UI", 18),
    width=50,
    height=40,
    corner_radius=25,
    fg_color="#D94362",
    hover_color=PINK_HOVER_DEEP,
    command=lambda: toggle_theme_button()
)
settings_btn.pack(side="right", padx=15, pady=5)
toggle_btn.configure(text="Menu", width=64, height=40, fg_color=PINK, corner_radius=20, font=("Segoe UI Semibold", 12))
settings_btn.configure(text=get_theme_icon(), font=("Segoe UI Semibold", 12), width=70, height=40, corner_radius=20, fg_color=PINK)

def toggle_theme_button():
    overlay = show_overlay()
    overlay.update()

    root.after(10, lambda: apply_theme(overlay))

def show_overlay():
    overlay = ctk.CTkFrame(root, fg_color="black")
    overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

    overlay.lift()

    return overlay

def refresh_current_page():
    c = get_theme()

    main_frame.configure(fg_color=c["bg"])

    for widget in main_frame.winfo_children():
        try:
            widget.configure(fg_color=c["bg"])
        except:
            pass

        for child in widget.winfo_children():
            try:
                child.configure(
                    fg_color=c.get("card", c["bg"]),
                    text_color=c["subtext"]
                )
            except:
                pass
def update_treeviews(c):
    style = ttk.Style(master=root)

    style.configure(
        "Treeview",
        background=c["card"],
        foreground=c["text"],
        fieldbackground=c["card"]
    )

    style.configure(
        "Treeview.Heading",
        background=PINK,
        foreground="white"
    )

def update_all_widgets():
    c = get_theme()

    main_frame.configure(fg_color=c["bg"])
    content.configure(fg_color=c["bg"])
    update_treeviews(c)
    apply_shell_theme()
    settings_btn.configure(text=get_theme_icon())
style.configure("Vertical.TScrollbar", gripcount=0)
def apply_theme(overlay):
    new_mode = "dark" if ctk.get_appearance_mode() == "Light" else "light"
    ctk.set_appearance_mode(new_mode)

    apply_theme_values()
    show_page(current_page)
    overlay.destroy()
def smooth_hover(btn):
    def enter(e):
        c = get_theme()
        if btn != active_sidebar_btn:
            btn.configure(fg_color=c["sidebar_hover"])

    def leave(e):
        if btn != active_sidebar_btn:
            btn.configure(fg_color="transparent")

    btn.bind("<Enter>", enter)
    btn.bind("<Leave>", leave)
def animate_page_in(frame):
    frame.update_idletasks()
def press_effect(btn):
    def on_press(e):
        btn.configure(fg_color=PINK_PRESS)
    def on_release(e):
        btn.configure(fg_color=PINK)

    btn.bind("<ButtonPress-1>", on_press)
    btn.bind("<ButtonRelease-1>", on_release)
def apply_focus_effect(entry):
    def on_focus(e):
        entry.configure(border_color=PINK)
    def on_blur(e):
        entry.configure(border_color=get_theme()["border"])

    entry.bind("<FocusIn>", on_focus)
    entry.bind("<FocusOut>", on_blur)

def is_valid_date_string(value):
    try:
        datetime.strptime(value, "%m/%d/%Y")
        return True
    except ValueError:
        return False

def validate_required_text(value, field_name):
    if not value.strip():
        messagebox.showwarning("Missing", f"Please enter {field_name}.")
        return False
    return True

def string_input_is_valid(proposed_value):
    if proposed_value == "":
        return True
    return not any(char.isdigit() for char in proposed_value)

def apply_string_entry_behavior(entry):
    validate_cmd = (root.register(string_input_is_valid), "%P")
    entry.configure(validate="key", validatecommand=validate_cmd)

def validate_required_string(value, field_name):
    if not validate_required_text(value, field_name):
        return False
    if any(char.isdigit() for char in value):
        messagebox.showwarning("Invalid Input", f"{field_name.capitalize()} should contain text only.")
        return False
    if not any(char.isalpha() for char in value):
        messagebox.showwarning("Invalid Input", f"{field_name.capitalize()} should include letters.")
        return False
    return True

def numeric_input_is_valid(proposed_value):
    if proposed_value == "":
        return True

    if proposed_value.count(".") > 1:
        return False

    if proposed_value == ".":
        return True

    try:
        float(proposed_value)
        return True
    except ValueError:
        return False

def apply_numeric_entry_behavior(entry):
    validate_cmd = (root.register(numeric_input_is_valid), "%P")
    entry.configure(validate="key", validatecommand=validate_cmd)

def parse_required_float(value, field_name):
    if value.strip() == "":
        raise ValueError(f"{field_name} is required.")

    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a number.") from exc

def style_primary_button(button):
    button.configure(
        fg_color=PINK,
        hover_color=PINK_HOVER_DEEP,
        text_color="white",
        border_width=1,
        border_color=PINK_HOVER_SOFT,
        corner_radius=16
    )

def style_soft_button(button):
    button.configure(
        fg_color=PINK_LIGHT,
        hover_color=PINK_HOVER_SOFT,
        text_color=PINK,
        border_width=1,
        border_color=PINK_HOVER_SOFT,
        corner_radius=16
    )

sidebar_buttons = []
content = ctk.CTkFrame(root, fg_color=(LIGHT["bg"], DARK["bg"]))
content.pack(fill="both", expand=True)
sidebar_shell = ctk.CTkFrame(content, width=232, fg_color="transparent")
sidebar_shell.pack(side="left", fill="y", padx=(0, 10), pady=(0, 10))
sidebar_shell.pack_propagate(False)
sidebar = ctk.CTkFrame(sidebar_shell, width=212, fg_color=(LIGHT["sidebar"], DARK["sidebar"]), corner_radius=28)
sidebar.pack(fill="both", expand=True, padx=10, pady=10)
sidebar_expanded = True

nav_buttons = {}
nav_button_meta = {}

def align_sidebar_indicator():
    return

def apply_shell_theme():
    c = get_theme()
    is_dark = ctk.get_appearance_mode().lower() == "dark"

    top.configure(fg_color=c["topbar"])
    content.configure(fg_color=c["bg"])
    sidebar_shell.configure(fg_color="transparent")
    sidebar.configure(fg_color=c["sidebar"])
    sidebar_brand.configure(fg_color="transparent", height=6)
    main_frame.configure(fg_color=c["bg"])
    brand_chip.configure(
        fg_color="white" if not is_dark else c["card_soft"],
        border_color=c["border"]
    )
    brand_title.configure(text_color=c["accent_deep"])
    toggle_btn.configure(
        fg_color=PINK if not is_dark else c["card_pop"],
        hover_color=PINK_HOVER_DEEP if not is_dark else c["selected_bg"],
        text_color="white"
    )
    settings_btn.configure(
        fg_color=PINK if not is_dark else c["card_pop"],
        hover_color=PINK_HOVER_DEEP if not is_dark else c["selected_bg"],
        text_color="white"
    )

    for page_name, btn in nav_buttons.items():
        icon_text, label_text = nav_button_meta.get(page_name, ("", btn.cget("text")))
        if btn == active_sidebar_btn:
            btn.configure(
                fg_color=c["selected_bg"],
                hover_color=c["selected_bg"],
                text_color=c["selected_text"],
                border_width=1,
                border_color=PINK if not is_dark else "#FF8FAB",
                text=f"{icon_text}  {label_text}"
            )
        else:
            btn.configure(
                fg_color="transparent",
                hover_color=c["sidebar_hover"],
                text_color=c["sidebar_text"],
                border_width=0,
                border_color=c["sidebar"],
                text=f"{icon_text}  {label_text}"
            )

def select_page(page):
    global active_sidebar_btn

    show_page(page)

    selected_btn = nav_buttons.get(page)

    if selected_btn:
        selected_btn.configure(corner_radius=14)
        active_sidebar_btn = selected_btn

    apply_shell_theme()
        

def nav_btn(icon_text, text, page):
    btn = ctk.CTkButton(
        sidebar,
        text=f"{icon_text}  {text}",
        fg_color="transparent",
        hover_color=get_theme()["sidebar_hover"],
        text_color=get_theme()["sidebar_text"],
        anchor="w",
        height=48,
        width=180,
        corner_radius=16,
        font=("Segoe UI Semibold", 13),
        command=lambda: select_page(page)
    )
    btn.pack(fill="x", padx=16, pady=7)

    nav_buttons[page] = btn
    nav_button_meta[page] = (icon_text, text)

    smooth_hover(btn)

    return btn

sidebar_brand = ctk.CTkFrame(sidebar, fg_color="transparent", height=6)
sidebar_brand.pack(fill="x", padx=16, pady=(14, 10))

nav_btn("⌂", "Home", "home")
nav_btn("✦", "New Sale", "new_sale")
nav_btn("☰", "Sales Lists", "orders")
nav_btn("◔", "Calculator", "calculator")
nav_btn("▣", "Receipts", "receipts")
nav_btn("✎", "Recipes", "recipe")

main_frame = ctk.CTkFrame(content, fg_color="#F9F5F6")
main_frame.pack(side="right", fill="both", expand=True)

def build_home():
    c = get_theme()
    main_frame.configure(fg_color=c["bg"])

    frame = ctk.CTkFrame(main_frame, fg_color=c["bg"])
    frame.pack(fill="both", expand=True, padx=40, pady=30)

    ctk.CTkLabel(
        frame,
        text="Welcome, Ica 💖",
        font=("Segoe UI", 26, "bold"),
        text_color=PINK
    ).pack(anchor="w")

    ctk.CTkLabel(
        frame,
        text="What would you like to do today?",
        text_color=c["text"]
    ).pack(anchor="w")

    grid = ctk.CTkFrame(frame, fg_color="transparent")
    grid.pack(expand=True, pady=40)

    def card(img_file, text, parent_grid, command=None):
        f = ctk.CTkFrame(
            parent_grid,
            fg_color=get_theme()["card"],
            corner_radius=20,
            width=170,
            height=180,
            border_width=0,
            border_color="#E0E0E0"
        )
        f.grid_propagate(False)
    
        photo = load_image(img_file, (90, 90))

        if photo:
            lbl = ctk.CTkLabel(f, image=photo, text="")
            lbl.image = photo
        else:
            lbl = ctk.CTkLabel(f, text="No Image")

        lbl.pack(pady=(15, 5))

        open_btn = ctk.CTkButton(
            f,
            text="Open",
            fg_color=PINK,
            text_color="white",
            command=command
        )
        open_btn.pack(pady=8)

        smooth_hover(open_btn)
        press_effect(open_btn)

        def lift(e):
            f.configure(border_width=3)

        def drop(e):
            f.configure(border_width=1)

        f.configure(border_width=1, border_color="#E5E5E5")
        f.bind("<Enter>", lift)
        f.bind("<Leave>", drop)
        print("Loading:", os.path.join(BASE_DIR, img_file))
        return f
        
    items = [
        ("icon_new_sales.png", "NEW SALES", lambda: show_page("new_sale")),
        ("icon_sales_list.png", "SALES LIST", lambda: show_page("orders")),
        ("icon_calculator.png", "CALCULATOR", lambda: show_page("calculator")),
        ("icon_receipts.png", "RECEIPTS", lambda: show_page("receipts")),
    ]

    for i, (img, txt, cmd) in enumerate(items):
        c = card(img, txt, grid, command=cmd)
        c.grid(row=0, column=i, padx=12)

def build_home_modern():
    c = get_theme()
    main_frame.configure(fg_color=c["bg"])
    is_dark = ctk.get_appearance_mode().lower() == "dark"

    home_border = c["border"] if not is_dark else c["border"]
    hero_fg = c["card"] if not is_dark else c["card_soft"]
    quote_fg = c["card_pop"] if not is_dark else c["selected_bg"]
    quick_card_fg = c["card"] if not is_dark else c["card_soft"]
    quick_hover_fg = c["card_pop"] if not is_dark else "#4A333D"

    frame = ctk.CTkScrollableFrame(
        main_frame,
        fg_color=c["bg"],
        bg_color=c["bg"],
        corner_radius=0,
        scrollbar_fg_color=c["bg"],
        scrollbar_button_color=c["card_soft"],
        scrollbar_button_hover_color=PINK_HOVER_SOFT if not is_dark else c["card_pop"]
    )
    frame.pack(fill="both", expand=True, padx=24, pady=18)

    hero = ctk.CTkFrame(
        frame,
        fg_color=hero_fg,
        corner_radius=32,
        border_width=1,
        border_color=home_border
    )
    hero.pack(fill="x", padx=6, pady=(8, 22))

    hero_left = ctk.CTkFrame(hero, fg_color="transparent")
    hero_left.pack(side="left", fill="both", expand=True, padx=30, pady=30)

    ctk.CTkLabel(
        hero_left,
        text="Welcome back,\nIca",
        font=("Georgia", 34, "bold"),
        text_color=c["text"],
        justify="left"
    ).pack(anchor="w")

    ctk.CTkLabel(
        hero_left,
        text="What would you like to do today?",
        font=("Segoe UI", 13),
        text_color=c["subtext"],
        justify="left"
    ).pack(anchor="w", pady=(12, 20))

    hero_button_row = ctk.CTkFrame(hero_left, fg_color="transparent")
    hero_button_row.pack(anchor="w")

    hero_button = ctk.CTkButton(
        hero_button_row,
        text="Create New Sale",
        width=170,
        height=42,
        font=("Segoe UI Semibold", 13),
        command=lambda: show_page("new_sale")
    )
    style_primary_button(hero_button)
    hero_button.pack(side="left")

    quote_panel = ctk.CTkFrame(hero, fg_color=quote_fg, corner_radius=28, border_width=1, border_color=home_border)
    quote_panel.pack(side="right", padx=26, pady=26)

    ctk.CTkLabel(
        quote_panel,
        text="“Beautiful craft deserves\nbeautiful planning.”",
        font=("Georgia", 20, "italic"),
        text_color=PINK,
        justify="left"
    ).pack(anchor="w", padx=28, pady=(28, 12))

    ctk.CTkLabel(
        quote_panel,
        text="Keep your flow soft, minimal, and clear.",
        font=("Segoe UI", 11),
        text_color=c["subtext"]
    ).pack(anchor="w", padx=28, pady=(0, 28))

    story_row = ctk.CTkFrame(frame, fg_color="transparent")
    story_row.pack(fill="x", padx=6, pady=(0, 18))

    muse_panel = ctk.CTkFrame(story_row, fg_color=c["card"], corner_radius=28, border_width=1, border_color=home_border)
    muse_panel.pack(fill="both", expand=True)

    ctk.CTkLabel(muse_panel, text="Daily Muse", font=("Segoe UI Semibold", 18), text_color=c["text"]).pack(anchor="w", padx=22, pady=(18, 6))
    ctk.CTkLabel(
        muse_panel,
        text="Small systems make handmade work feel lighter. Let the app hold the details while you stay with the making.",
        font=("Segoe UI", 12),
        text_color=c["subtext"],
        wraplength=760,
        justify="left"
    ).pack(anchor="w", padx=22, pady=(0, 18))

    muse_quote = ctk.CTkFrame(muse_panel, fg_color=c["card_pop"], corner_radius=20)
    muse_quote.pack(fill="x", padx=22, pady=(0, 18))
    ctk.CTkLabel(
        muse_quote,
        text="“Beautiful craft deserves beautiful planning.”",
        font=("Georgia", 16, "italic"),
        text_color=PINK
    ).pack(anchor="w", padx=18, pady=16)

    section = ctk.CTkFrame(frame, fg_color="transparent")
    section.pack(fill="both", expand=True, padx=4, pady=(8, 0))

    heading_row = ctk.CTkFrame(section, fg_color="transparent")
    heading_row.pack(fill="x")

    ctk.CTkLabel(
        heading_row,
        text="Quick Actions",
        font=("Segoe UI Semibold", 18),
        text_color=c["text"]
    ).pack(side="left")

    ctk.CTkLabel(
        heading_row,
        text="Choose a space to open.",
        font=("Segoe UI", 12),
        text_color=c["subtext"]
    ).pack(side="right")

    grid = ctk.CTkFrame(section, fg_color="transparent")
    grid.pack(fill="both", expand=True, pady=(18, 0))

    def card(img_file, title, subtitle, parent_grid, command=None):
        card_frame = ctk.CTkFrame(
            parent_grid,
            fg_color=quick_card_fg,
            corner_radius=24,
            width=210,
            height=220,
            border_width=1,
            border_color=home_border
        )
        card_frame.grid_propagate(False)

        inner = ctk.CTkFrame(card_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=18)

        photo = load_image(img_file, (78, 78))
        if photo:
            lbl = ctk.CTkLabel(inner, image=photo, text="")
            lbl.image = photo
        else:
            lbl = ctk.CTkLabel(inner, text=title[:1], font=("Segoe UI Semibold", 26), text_color=PINK)
        lbl.pack(anchor="w", pady=(0, 14))

        ctk.CTkLabel(
            inner,
            text=title,
            font=("Segoe UI Semibold", 18),
            text_color=c["text"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            inner,
            text=subtitle,
            font=("Segoe UI", 12),
            text_color=c["subtext"],
            wraplength=160,
            justify="left"
        ).pack(anchor="w", pady=(6, 14))

        open_btn = ctk.CTkButton(
            inner,
            text="Open",
            height=34,
            font=("Segoe UI Semibold", 12),
            command=command
        )
        style_soft_button(open_btn)
        open_btn.pack(anchor="w", side="bottom")

        def lift(e):
            card_frame.configure(fg_color=quick_hover_fg, border_color=PINK if not is_dark else "#FF8FAB")
            style_primary_button(open_btn)

        def drop(e):
            card_frame.configure(fg_color=quick_card_fg, border_color=home_border)
            style_soft_button(open_btn)

        for widget in (card_frame, inner, lbl):
            widget.bind("<Enter>", lift)
            widget.bind("<Leave>", drop)
            if command:
                widget.bind("<Button-1>", lambda e: command())

        return card_frame

    items = [
        ("icon_new_sales.png", "New Sale", "Capture a fresh order and record customer details.", lambda: show_page("new_sale")),
        ("icon_sales_list.png", "Orders", "View deadlines, statuses, and delivery priorities.", lambda: show_page("orders")),
        ("icon_calculator.png", "Calculator", "Estimate pricing with labor, fees, and profit margin.", lambda: show_page("calculator")),
        ("icon_receipts.png", "Receipts", "Review category totals and daily sales snapshots.", lambda: show_page("receipts")),
    ]

    for i, (img, title, subtitle, cmd) in enumerate(items):
        card_widget = card(img, title, subtitle, grid, command=cmd)
        card_widget.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
        grid.grid_columnconfigure(i, weight=1)

def build_new_sale():
    c = get_theme()
    frame = ctk.CTkFrame(main_frame, fg_color=c["bg"])
    frame.pack(fill="both", expand=True, padx=26, pady=24)

    shell = ctk.CTkFrame(frame, fg_color=c["card_soft"], corner_radius=30)
    shell.pack(fill="both", expand=True, padx=18, pady=10)

    container = ctk.CTkScrollableFrame(
        shell,
        fg_color=c["card"],
        corner_radius=28,
        border_width=1,
        border_color=c["border"]
    )
    container.pack(fill="both", expand=True, padx=18, pady=18)

    hero = ctk.CTkFrame(container, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
    hero.pack(fill="x", padx=12, pady=(12, 18))

    hero_left = ctk.CTkFrame(hero, fg_color="transparent")
    hero_left.pack(side="left", fill="both", expand=True, padx=24, pady=24)

    ctk.CTkLabel(
        hero_left,
        text="Create New Sale",
        font=("Segoe UI Semibold", 28),
        text_color=c["text"]
    ).pack(anchor="w")

    ctk.CTkLabel(
        hero_left,
        text="Capture customer details, attach inspiration files, and lock in timelines before production starts.",
        font=("Segoe UI", 12),
        text_color=c["subtext"],
        wraplength=520,
        justify="left"
    ).pack(anchor="w", pady=(8, 0))

    hero_right = ctk.CTkFrame(hero, fg_color=c["selected_bg"], corner_radius=22, border_width=1, border_color=c["border"])
    hero_right.pack(side="right", padx=22, pady=22)

    ctk.CTkLabel(hero_right, text="Status", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=18, pady=(14, 2))
    ctk.CTkLabel(hero_right, text="Draft Order", font=("Segoe UI Semibold", 18), text_color=PINK).pack(anchor="w", padx=18)
    ctk.CTkLabel(hero_right, text="Ready to save once details are complete.", font=("Segoe UI", 11), text_color=c["subtext"], wraplength=180, justify="left").pack(anchor="w", padx=18, pady=(4, 14))

    form = ctk.CTkFrame(container, fg_color="transparent")
    form.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def section_title(parent, title, subtitle):
        block = ctk.CTkFrame(parent, fg_color="transparent")
        block.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(block, text=title, font=("Segoe UI Semibold", 18), text_color=c["text"]).pack(anchor="w")
        ctk.CTkLabel(block, text=subtitle, font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", pady=(2, 0))

    def field_card(parent):
        panel = ctk.CTkFrame(parent, fg_color=c["card_soft"], corner_radius=22, border_width=1, border_color=c["border"])
        panel.pack(fill="x", pady=(0, 16))
        return panel

    def field_label(parent, text):
        ctk.CTkLabel(parent, text=text, font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", padx=18, pady=(16, 6))

    section_title(form, "Customer & Product", "Start with the buyer and the item details.")
    product_panel = field_card(form)

    field_label(product_panel, "Customer Name")
    name = ctk.CTkEntry(
        product_panel,
        height=46,
        corner_radius=14,
        fg_color=c["input"],
        text_color=c["text"],
        border_color=c["border"],
        placeholder_text="Type customer name here"
    )
    name.pack(fill="x", padx=18, pady=(0, 16))
    apply_focus_effect(name)
    apply_string_entry_behavior(name)

    field_label(product_panel, "Type of Item")
    row_item = ctk.CTkFrame(product_panel, fg_color="transparent")
    row_item.pack(fill="x", padx=18, pady=(0, 12))

    item1 = ctk.CTkEntry(
        row_item,
        height=46,
        corner_radius=14,
        fg_color=c["input"],
        border_color=c["border"],
        placeholder_text="Ex. Bouquet, Keychain, Doll"
    )
    item1.pack(side="left", expand=True, fill="x", padx=(0, 10))
    apply_focus_effect(item1)
    apply_string_entry_behavior(item1)

    # Quantity field
    qty_wrap = ctk.CTkFrame(row_item, fg_color="transparent")
    qty_wrap.pack(side="left", padx=(0, 10))
    ctk.CTkLabel(qty_wrap, text="Qty", font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w")
    qty_entry = ctk.CTkEntry(
        qty_wrap,
        width=72,
        height=46,
        corner_radius=14,
        fg_color=c["input"],
        border_color=c["border"],
        placeholder_text="1"
    )
    qty_entry.pack()
    apply_focus_effect(qty_entry)
    apply_numeric_entry_behavior(qty_entry)

    # Unit of Measurement field
    unit_wrap = ctk.CTkFrame(row_item, fg_color="transparent")
    unit_wrap.pack(side="left", padx=(0, 10))
    ctk.CTkLabel(unit_wrap, text="Unit", font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w")
    unit_entry = ctk.CTkComboBox(
        unit_wrap,
        values=["pcs", "kg", "g", "meters", "cm", "sets", "pairs", "sheets"],
        width=96,
        height=46,
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14
    )
    unit_entry.set("pcs")
    unit_entry.pack()

    # Image Attach section — clearly labeled
    field_label(product_panel, "Attach Inspiration Image or File")
    attach_hint = ctk.CTkFrame(product_panel, fg_color=c["card_pop"], corner_radius=14, border_width=1, border_color=c["border"])
    attach_hint.pack(fill="x", padx=18, pady=(0, 6))
    ctk.CTkLabel(
        attach_hint,
        text="📁  Upload or drag-and-drop an image/file here as a reference for this order.",
        font=("Segoe UI", 11),
        text_color=c["subtext"],
        justify="left"
    ).pack(anchor="w", padx=14, pady=8)

    row_attach = ctk.CTkFrame(product_panel, fg_color="transparent")
    row_attach.pack(fill="x", padx=18, pady=(0, 18))

    file_var = ctk.StringVar()
    attached_file = {"path": ""}
    item2 = ctk.CTkEntry(
        row_attach,
        textvariable=file_var,
        height=46,
        corner_radius=14,
        fg_color=c["input"],
        border_color=c["border"],
        placeholder_text="Attach image link/path — click '📎 Attach' to browse"
    )
    item2.pack(side="left", expand=True, fill="x", padx=(0, 10))
    apply_focus_effect(item2)
    item2.configure(state="readonly")

    def upload_file():
        selected_path = filedialog.askopenfilename(
            filetypes=[("Image/Document files", "*.png *.jpg *.jpeg *.gif *.pdf *.docx *.txt"), ("All files", "*.*")]
        )
        if selected_path:
            attached_file["path"] = selected_path
            file_var.set(os.path.basename(selected_path))

    file_btn = ctk.CTkButton(
        row_attach,
        text="📎 Attach",
        width=104,
        height=46,
        font=("Segoe UI Semibold", 12),
        command=upload_file
    )
    style_primary_button(file_btn)
    file_btn.pack(side="left")



    section_title(form, "Dates", "Set the order date and expected deadline.")
    dates_panel = field_card(form)

    row_dates = ctk.CTkFrame(dates_panel, fg_color="transparent")
    row_dates.pack(fill="x", padx=18, pady=18)

    left_date = ctk.CTkFrame(row_dates, fg_color="transparent")
    left_date.pack(side="left", expand=True, fill="x", padx=(0, 10))
    field_label(left_date, "Date Ordered")
    date_ordered = DateEntry(left_date, background=PINK, foreground="white", date_pattern="mm/dd/yyyy")
    date_ordered.pack(fill="x", pady=(0, 4))

    right_date = ctk.CTkFrame(row_dates, fg_color="transparent")
    right_date.pack(side="left", expand=True, fill="x")
    field_label(right_date, "Deadline")
    deadline = DateEntry(right_date, background=PINK, foreground="white", date_pattern="mm/dd/yyyy")
    deadline.pack(fill="x", pady=(0, 4))

    section_title(form, "Sales Channel & Payment", "Keep your order source and payment method organized.")
    payment_panel = field_card(form)

    row_payment = ctk.CTkFrame(payment_panel, fg_color="transparent")
    row_payment.pack(fill="x", padx=18, pady=18)

    left_pay = ctk.CTkFrame(row_payment, fg_color="transparent")
    left_pay.pack(side="left", expand=True, fill="x", padx=(0, 10))
    field_label(left_pay, "Ordered Via")

    ordered_via = ctk.CTkComboBox(
        left_pay,
        values=["Facebook", "Instagram", "Walk-in", "Other"],
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14
    )
    ordered_via.pack(fill="x")

    other_ordered = ctk.CTkEntry(
        left_pay,
        placeholder_text="Enter custom channel...",
        height=44,
        corner_radius=14,
        fg_color=c["input"],
        text_color=c["text"],
        border_color=c["border"]
    )

    def check_ordered(choice):
        if choice == "Other":
            other_ordered.pack(fill="x", pady=(10, 0))
            apply_focus_effect(other_ordered)
            apply_string_entry_behavior(other_ordered)
        else:
            other_ordered.pack_forget()

    ordered_via.configure(command=check_ordered)

    right_pay = ctk.CTkFrame(row_payment, fg_color="transparent")
    right_pay.pack(side="left", expand=True, fill="x")
    field_label(right_pay, "Mode of Payment")

    payment = ctk.CTkComboBox(
        right_pay,
        values=["Cash", "GCash", "Bank", "Other"],
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14
    )
    payment.pack(fill="x")

    other_payment = ctk.CTkEntry(
        right_pay,
        placeholder_text="Enter custom payment method...",
        height=44,
        corner_radius=14,
        fg_color=c["input"],
        text_color=c["text"],
        border_color=c["border"]
    )

    def check_payment(choice):
        if choice == "Other":
            other_payment.pack(fill="x", pady=(10, 0))
            apply_focus_effect(other_payment)
            apply_string_entry_behavior(other_payment)
        else:
            other_payment.pack_forget()

    payment.configure(command=check_payment)

    quote_row = ctk.CTkFrame(payment_panel, fg_color="transparent")
    quote_row.pack(fill="x", padx=18, pady=(0, 18))

    quote_wrap = ctk.CTkFrame(quote_row, fg_color="transparent")
    quote_wrap.pack(side="left", fill="x", expand=True)
    field_label(quote_wrap, "Quoted Price")
    quoted_price = ctk.CTkEntry(
        quote_wrap,
        placeholder_text="Enter quoted price (e.g., 250.00)",
        height=44,
        corner_radius=14,
        fg_color=c["input"],
        text_color=c["text"],
        border_color=c["border"]
    )
    quoted_price.pack(fill="x")
    apply_focus_effect(quoted_price)
    apply_numeric_entry_behavior(quoted_price)

    # Auto-fill from Calculator if a price was applied
    if quoted_price_global["value"] > 0:
        quoted_price.insert(0, f"{quoted_price_global['value']:.2f}")

    def apply_calc_price_to_new_sale():
        val = quoted_price_global["value"]
        if val <= 0:
            messagebox.showinfo("No Price", "Calculate a quote in the Calculator tab first, then click 'Apply to Quote'.")
            return
        quoted_price.delete(0, "end")
        quoted_price.insert(0, f"{val:.2f}")

    apply_calc_btn = ctk.CTkButton(
        quote_row,
        text="From Calculator",
        width=138,
        height=44,
        font=("Segoe UI Semibold", 12),
        command=apply_calc_price_to_new_sale
    )
    style_soft_button(apply_calc_btn)
    apply_calc_btn.pack(side="right", padx=(10, 0))

    def save():
        if not validate_required_string(name.get(), "customer name"):
            return

        if not validate_required_string(item1.get(), "type of item"):
            return

        if ordered_via.get() == "Other" and not validate_required_string(other_ordered.get(), "sales channel"):
            return

        if payment.get() == "Other" and not validate_required_string(other_payment.get(), "payment method"):
            return

        if not is_valid_date_string(date_ordered.get()) or not is_valid_date_string(deadline.get()):
            messagebox.showwarning("Invalid Date", "Please select valid order and deadline dates.")
            return

        order = {
            "id": next_order_id(),
            "name": name.get().strip(),
            "item": item1.get().strip(),
            "quantity": qty_entry.get().strip() or "1",
            "unit": unit_entry.get().strip() or "pcs",
            "attachment_name": file_var.get().strip(),
            "attachment_path": attached_file["path"],
            "date_ordered": date_ordered.get(),
            "deadline": deadline.get(),
            "ordered_via": other_ordered.get() if ordered_via.get() == "Other" else ordered_via.get(),
            "payment": other_payment.get() if payment.get() == "Other" else payment.get(),
            "quoted_price": float(quoted_price.get()) if quoted_price.get().strip() else 0.0,
            "date_started": "N/A",
            "status": "Pending"
        }

        orders.append(order)
        messagebox.showinfo("Success", "Order saved successfully!")
        show_page("orders")

    action_wrap = ctk.CTkFrame(container, fg_color="transparent")
    action_wrap.pack(fill="x", padx=12, pady=(6, 12))

    action_bar = ctk.CTkFrame(action_wrap, fg_color=c["selected_bg"], corner_radius=22, border_width=1, border_color=c["border"])
    action_bar.pack(fill="x")

    ctk.CTkLabel(
        action_bar,
        text="Review the details, then save the order to your dashboard.",
        font=("Segoe UI", 11),
        text_color=c["subtext"]
    ).pack(side="left", padx=18, pady=16)

    save_btn = ctk.CTkButton(
        action_bar,
        text="Save Order",
        width=150,
        height=44,
        font=("Segoe UI Semibold", 14),
        command=save
    )
    style_primary_button(save_btn)
    save_btn.pack(side="right", padx=16, pady=12)

    smooth_hover(save_btn)
    press_effect(save_btn)

def build_orders():
    c = get_theme()

    frame = ctk.CTkFrame(main_frame, fg_color=c["bg"])
    frame.pack(fill="both", expand=True)

    container = ctk.CTkFrame(frame, fg_color=c["card"], corner_radius=24, border_width=1, border_color=c["border"])
    container.pack(fill="both", expand=True, padx=20, pady=15)

    header = ctk.CTkFrame(container, fg_color="transparent")
    header.pack(fill="x", padx=15, pady=(10,5))

    title_wrap = ctk.CTkFrame(header, fg_color="transparent")
    title_wrap.pack(side="left")

    ctk.CTkLabel(
        title_wrap,
        text="Sales List",
        font=("Segoe UI Semibold", 22),
        text_color=PINK
    ).pack(anchor="w")

    ctk.CTkLabel(
        title_wrap,
        text="Browse orders and monitor project deadlines on the calendar.",
        font=("Segoe UI", 11),
        text_color=c["subtext"]
    ).pack(anchor="w", pady=(2, 0))

    search_var = ctk.StringVar()
    selected_date = {"value": None}
    selected_order_id = {"value": None}
    highlighted_buttons = {}
    calendar_zoom = {"value": 0}
    order_detail_vars = {
        "name": ctk.StringVar(value="No order selected"),
        "item": ctk.StringVar(value="Choose an order from the list to review details."),
        "dates": ctk.StringVar(value="Ordered: -    Deadline: -"),
        "status": ctk.StringVar(value="Status: -"),
        "quote": ctk.StringVar(value="Quoted Price: -"),
        "attachment": ctk.StringVar(value="Attachment: None")
    }

    ctk.CTkEntry(
        header,
        textvariable=search_var,
        placeholder_text="Search by customer or project name...",
        width=260,
        fg_color=c["input"],
        border_color=c["border"],
        corner_radius=14
    ).pack(side="right")

    main = ctk.CTkFrame(container, fg_color="transparent")
    main.pack(fill="both", expand=True, padx=10, pady=10)

    main.grid_columnconfigure(0, weight=1)
    main.grid_columnconfigure(1, weight=0)
    main.grid_rowconfigure(0, weight=1)

    table_frame = ctk.CTkFrame(main, fg_color="transparent")
    table_frame.grid(row=0, column=0, sticky="nsew", padx=(10,0))
    table_frame.update_idletasks()
    table_frame.configure(width=700)
    table_frame.pack_propagate(False)

    columns = ("ID", "Name", "Item", "Ordered", "Deadline", "Quoted", "Status")

    style = ttk.Style(master=root)
    style.theme_use("default")

    style.configure(
        "Treeview",
        background=c["card"],
        foreground=c["text"],
        rowheight=38,
        fieldbackground=c["card"]
    )

    style.configure(
        "Treeview.Heading",
        background=PINK,
        foreground="white",
        font=("Segoe UI", 10, "bold")
    )

    tree = ttk.Treeview(table_frame, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col, anchor="center")
        if col == "ID":
            tree.column(col, width=56, minwidth=56, stretch=False, anchor="center")
        elif col == "Name":
            tree.column(col, width=170, minwidth=160, stretch=False, anchor="w")
        elif col == "Item":
            tree.column(col, width=190, minwidth=180, stretch=False, anchor="w")
        elif col == "Ordered":
            tree.column(col, width=110, minwidth=105, stretch=False, anchor="center")
        elif col == "Deadline":
            tree.column(col, width=110, minwidth=105, stretch=False, anchor="center")
        elif col == "Quoted":
            tree.column(col, width=120, minwidth=115, stretch=False, anchor="e")
        else:
            tree.column(col, width=110, minwidth=105, stretch=False, anchor="center")

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    style.map(
        "Treeview",
        background=[("selected", "#FADADD")],
        foreground=[("selected", "black")]
    )

    def sync_calendar_selection(ds):
        selected_date["value"] = ds

        for b in highlighted_buttons.values():
            b.configure(border_width=1, border_color=c["border"])

        if ds in highlighted_buttons:
            highlighted_buttons[ds].configure(
                border_width=2,
                border_color=PINK
            )

    def select_date(ds):
        selected_date["value"] = ds
        sync_calendar_selection(ds)

        refresh()

    def on_row_select(event=None):
        selection = tree.selection()
        sel = selection[0] if selection else ""
        if not sel:
            selected_order_id["value"] = None
            update_order_details()
            return

        values = tree.item(sel, "values")
        selected_order_id["value"] = sel
        deadline = values[4]
        update_order_details(get_selected())

        if deadline:
            sync_calendar_selection(deadline)

    tree.bind("<<TreeviewSelect>>", on_row_select)
    tree.bind("<ButtonRelease-1>", on_row_select)

    def handle_row_toggle(event):
        clicked = tree.identify_row(event.y)
        if clicked and tree.selection() == (clicked,):
            root.after_idle(clear_selection)

    tree.bind("<Double-Button-1>", handle_row_toggle)

    def refresh():
        tree.delete(*tree.get_children())
        query = search_var.get().lower()
        item_to_select = None

        for order in orders:
            searchable_attachment = order.get("attachment_name", "").lower()
            if query not in order["name"].lower() and query not in order["item"].lower() and query not in searchable_attachment:
                continue

            if selected_date["value"]:
                if order["deadline"] != selected_date["value"]:
                    continue

            item_id = tree.insert("", "end", iid=str(order["id"]), values=(
                order["id"],
                order["name"],
                order["item"],
                order["date_ordered"],
                order["deadline"],
                format_php(order.get("quoted_price", 0)),
                order["status"]
            ))

            if str(order["id"]) == str(selected_order_id["value"]):
                item_to_select = item_id

        if item_to_select:
            tree.selection_set(item_to_select)
            tree.focus(item_to_select)
            tree.see(item_to_select)
        else:
            selected_order_id["value"] = None

        update_order_details(get_selected())

    search_var.trace_add("write", lambda *args: refresh())

    def get_selected():
        selection = tree.selection()
        sel = selection[0] if selection else ""
        if not sel:
            return None
        selected_id = sel

        for o in orders:
            if str(o["id"]) == str(selected_id):
                return o
        return None

    def update_order_details(order=None):
        if not order:
            order_detail_vars["name"].set("No order selected")
            order_detail_vars["item"].set("Choose an order from the list to review details.")
            order_detail_vars["dates"].set("Ordered: -    Deadline: -")
            order_detail_vars["status"].set("Status: -")
            order_detail_vars["quote"].set("Quoted Price: -")
            order_detail_vars["attachment"].set("Attachment: None")
            return

        order_detail_vars["name"].set(order["name"])
        order_detail_vars["item"].set(order["item"])
        order_detail_vars["dates"].set(
            f"Ordered: {order['date_ordered']}    Deadline: {order['deadline']}"
        )
        order_detail_vars["status"].set(f"Status: {order['status']}")
        order_detail_vars["quote"].set(f"Quoted Price: {format_php(order.get('quoted_price', 0))}")
        order_detail_vars["attachment"].set(f"Attachment: {order.get('attachment_name') or 'None'}")

    def clear_selection():
        tree.selection_remove(tree.selection())
        selected_order_id["value"] = None
        update_order_details()

    def delete_order():
        o = get_selected()
        if not o:
            messagebox.showinfo("Select Order", "Please select an order first.")
            return
        if messagebox.askyesno("Confirm", "Delete order?"):
            orders.remove(o)
            refresh()
            render_calendar()
            update_order_details()

    def mark_done():
        o = get_selected()
        if not o:
            messagebox.showinfo("Select Order", "Please select an order first.")
            return
        o["status"] = "Pending" if o["status"] == "Completed" else "Completed"
        refresh()
        render_calendar()
        update_order_details(o)

    def edit_order():
        order = get_selected()
        if not order:
            messagebox.showinfo("Select Order", "Please select an order first.")
            return

        editor = ctk.CTkToplevel(root)
        editor.title("Edit Order")
        editor.geometry("520x760")
        editor.transient(root)
        editor.grab_set()

        panel = ctk.CTkScrollableFrame(editor, fg_color=c["card"], corner_radius=20, border_width=1, border_color=c["border"])
        panel.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(panel, text="Edit Order", font=("Segoe UI Semibold", 22), text_color=PINK).pack(anchor="w", padx=18, pady=(18, 10))

        name_var = ctk.StringVar(value=order["name"])
        item_var = ctk.StringVar(value=order["item"])
        ordered_var = ctk.StringVar(value=order["date_ordered"])
        deadline_var = ctk.StringVar(value=order["deadline"])
        status_var = ctk.StringVar(value=order["status"])
        quoted_var = ctk.StringVar(value=str(order.get("quoted_price", 0) or ""))
        attachment_var = ctk.StringVar(value=order.get("attachment_name", ""))
        attachment_path = {"value": order.get("attachment_path", "")}

        def modal_field(label_text, var):
            ctk.CTkLabel(panel, text=label_text, font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", padx=18, pady=(10, 6))
            entry = ctk.CTkEntry(panel, textvariable=var, fg_color=c["input"], border_color=c["border"], height=42, corner_radius=14)
            entry.pack(fill="x", padx=18)
            apply_focus_effect(entry)
            return entry

        name_entry = modal_field("Customer Name", name_var)
        apply_string_entry_behavior(name_entry)
        item_entry = modal_field("Item", item_var)
        apply_string_entry_behavior(item_entry)
        modal_field("Date Ordered (MM/DD/YYYY)", ordered_var)
        modal_field("Deadline (MM/DD/YYYY)", deadline_var)
        quoted_entry = modal_field("Quoted Price", quoted_var)
        apply_numeric_entry_behavior(quoted_entry)
        attachment_entry = modal_field("Attachment", attachment_var)
        attachment_entry.configure(state="readonly")

        def change_attachment():
            selected_path = filedialog.askopenfilename()
            if selected_path:
                attachment_path["value"] = selected_path
                attachment_var.set(os.path.basename(selected_path))

        attach_btn = ctk.CTkButton(panel, text="Change Attachment", height=40, command=change_attachment)
        style_soft_button(attach_btn)
        attach_btn.pack(anchor="w", padx=18, pady=(10, 0))

        ctk.CTkLabel(panel, text="Status", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", padx=18, pady=(10, 6))
        status_box = ctk.CTkComboBox(
            panel,
            variable=status_var,
            values=["Pending", "Completed"],
            fg_color=c["input"],
            button_color=PINK,
            dropdown_fg_color=c["card"],
            dropdown_text_color=c["text"],
            border_color=c["border"],
            text_color=c["text"],
            corner_radius=14,
            height=42
        )
        status_box.pack(fill="x", padx=18)

        button_row = ctk.CTkFrame(panel, fg_color="transparent")
        button_row.pack(fill="x", padx=18, pady=20)

        def save_edit():
            if not validate_required_string(name_var.get(), "customer name"):
                return
            if not validate_required_string(item_var.get(), "item"):
                return
            if not is_valid_date_string(ordered_var.get()) or not is_valid_date_string(deadline_var.get()):
                messagebox.showwarning("Invalid Date", "Dates must use MM/DD/YYYY.")
                return
            if quoted_var.get().strip():
                try:
                    quoted_value = parse_required_float(quoted_var.get(), "Quoted price")
                except ValueError as exc:
                    messagebox.showerror("Invalid Input", str(exc))
                    return
            else:
                quoted_value = 0.0

            order["name"] = name_var.get().strip()
            order["item"] = item_var.get().strip()
            order["date_ordered"] = ordered_var.get().strip()
            order["deadline"] = deadline_var.get().strip()
            order["status"] = status_var.get()
            order["quoted_price"] = quoted_value
            order["attachment_name"] = attachment_var.get().strip()
            order["attachment_path"] = attachment_path["value"]

            refresh()
            render_calendar()
            update_order_details(order)
            messagebox.showinfo("Updated", "Order updated successfully.")
            editor.destroy()

        cancel_btn = ctk.CTkButton(button_row, text="Cancel", command=editor.destroy)
        style_soft_button(cancel_btn)
        cancel_btn.pack(side="left")

        save_edit_btn = ctk.CTkButton(button_row, text="Save Changes", command=save_edit)
        style_primary_button(save_edit_btn)
        save_edit_btn.pack(side="right")

    action = ctk.CTkFrame(table_frame, fg_color="transparent")
    action.pack(fill="x", pady=5)

    edit_btn = ctk.CTkButton(action, text="✎", width=42, command=edit_order)
    style_soft_button(edit_btn)
    edit_btn.pack(side="left", padx=5)

    done_btn = ctk.CTkButton(action, text="✓", width=42, command=mark_done)
    style_soft_button(done_btn)
    done_btn.pack(side="left", padx=5)

    delete_btn = ctk.CTkButton(action, text="🗑", width=42, command=delete_order)
    style_primary_button(delete_btn)
    delete_btn.pack(side="left", padx=5)

    clear_btn = ctk.CTkButton(action, text="Clear", width=72, command=clear_selection)
    style_soft_button(clear_btn)
    clear_btn.pack(side="left", padx=5)

    def export_order_pdf():
        order = get_selected()
        if not order:
            messagebox.showinfo("Select Order", "Please select an order to export.")
            return
        file_name = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF File", "*.pdf")],
            initialfile=f"Order_{order['name'].replace(' ', '_')}.pdf"
        )
        if not file_name:
            return
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

            doc = SimpleDocTemplate(
                file_name, pagesize=A4,
                leftMargin=20*mm, rightMargin=20*mm,
                topMargin=18*mm, bottomMargin=18*mm
            )
            PINK_HEX = colors.HexColor("#FB6F92")
            PINK_LIGHT_HEX = colors.HexColor("#FFE5EC")
            DARK_TEXT = colors.HexColor("#4B2E38")
            SUBTEXT = colors.HexColor("#8C6873")
            WHITE = colors.white

            brand_style = ParagraphStyle("brand", fontSize=22, textColor=PINK_HEX, fontName="Helvetica-Bold", spaceAfter=2)
            meta_style = ParagraphStyle("meta", fontSize=9, textColor=SUBTEXT, fontName="Helvetica", spaceAfter=2)
            section_style = ParagraphStyle("section", fontSize=13, textColor=DARK_TEXT, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=4)
            label_style = ParagraphStyle("label", fontSize=9, textColor=SUBTEXT, fontName="Helvetica")
            value_style = ParagraphStyle("value", fontSize=11, textColor=DARK_TEXT, fontName="Helvetica-Bold")
            final_style = ParagraphStyle("final", fontSize=15, textColor=WHITE, fontName="Helvetica-Bold")

            story = []
            story.append(Paragraph("CROSHEYT", brand_style))
            story.append(Paragraph("Handmade Order Invoice", meta_style))
            story.append(HRFlowable(width="100%", thickness=1.5, color=PINK_HEX, spaceAfter=8))

            info_data = [
                [Paragraph("<b>Customer</b>", label_style), Paragraph(order.get("name", "-"), value_style),
                 Paragraph("<b>Date Ordered</b>", label_style), Paragraph(order.get("date_ordered", "-"), value_style)],
                [Paragraph("<b>Item</b>", label_style), Paragraph(order.get("item", "-"), value_style),
                 Paragraph("<b>Deadline</b>", label_style), Paragraph(order.get("deadline", "-"), value_style)],
                [Paragraph("<b>Qty</b>", label_style), Paragraph(f"{order.get('quantity', '1')} {order.get('unit', 'pcs')}", value_style),
                 Paragraph("<b>Status</b>", label_style), Paragraph(order.get("status", "-"), value_style)],
                [Paragraph("<b>Payment</b>", label_style), Paragraph(order.get("payment", "-"), value_style),
                 Paragraph("<b>Channel</b>", label_style), Paragraph(order.get("ordered_via", "-"), value_style)],
            ]
            info_table = Table(info_data, colWidths=[30*mm, 60*mm, 30*mm, 58*mm])
            info_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PINK_LIGHT_HEX),
                ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            story.append(info_table)
            story.append(Spacer(1, 8*mm))

            final_data = [[
                Paragraph("GRAND TOTAL", ParagraphStyle("fp_l", fontSize=13, textColor=WHITE, fontName="Helvetica-Bold")),
                Paragraph(f"PHP {float(order.get('quoted_price', 0)):,.2f}",
                          ParagraphStyle("fp_r", fontSize=15, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_RIGHT)),
            ]]
            final_table = Table(final_data, colWidths=[120*mm, 58*mm])
            final_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PINK_HEX),
                ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]))
            story.append(final_table)
            story.append(Spacer(1, 8*mm))
            story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#FFD7E1")))
            story.append(Paragraph("Generated by Crosheyt · Handmade Order Management", meta_style))

            doc.build(story)
            messagebox.showinfo("Exported", f"PDF invoice saved to:\n{file_name}")
        except ImportError:
            messagebox.showerror("Missing Library", "reportlab is required.\n\nInstall with:\n  pip install reportlab")
        except Exception as exc:
            messagebox.showerror("Export Error", str(exc))

    export_pdf_btn = ctk.CTkButton(action, text="⬇ Export PDF", width=120, command=export_order_pdf)
    style_primary_button(export_pdf_btn)
    export_pdf_btn.pack(side="right", padx=5)

    detail_card = ctk.CTkFrame(table_frame, fg_color=c["card_soft"], corner_radius=18, border_width=1, border_color=c["border"])
    detail_card.pack(fill="x", pady=(10, 0))

    ctk.CTkLabel(detail_card, text="Selected Order", font=("Segoe UI Semibold", 15), text_color=c["text"]).pack(anchor="w", padx=16, pady=(14, 4))
    ctk.CTkLabel(detail_card, textvariable=order_detail_vars["name"], font=("Segoe UI Semibold", 18), text_color=PINK).pack(anchor="w", padx=16)
    ctk.CTkLabel(detail_card, textvariable=order_detail_vars["item"], font=("Segoe UI", 11), text_color=c["text"], wraplength=520, justify="left").pack(anchor="w", padx=16, pady=(4, 2))
    ctk.CTkLabel(detail_card, textvariable=order_detail_vars["dates"], font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(0, 2))
    ctk.CTkLabel(detail_card, textvariable=order_detail_vars["status"], font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(0, 14))
    ctk.CTkLabel(detail_card, textvariable=order_detail_vars["quote"], font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(0, 2))
    ctk.CTkLabel(detail_card, textvariable=order_detail_vars["attachment"], font=("Segoe UI", 10), text_color=c["subtext"], wraplength=520, justify="left").pack(anchor="w", padx=16, pady=(0, 14))

    cal_frame = ctk.CTkFrame(main, fg_color=c["card_soft"], corner_radius=18, border_width=1, border_color=c["border"])
    cal_frame.grid(row=0, column=1, sticky="n", padx=(10,10))
    cal_frame.grid_propagate(False)
    cal_frame.update_idletasks()
    cal_frame.configure(width=260, height=320)

    today = datetime.now().date()
    year = today.year
    month = today.month

    def deadline_style(deadline_str):
        try:
            due_date = datetime.strptime(deadline_str, "%m/%d/%Y").date()
        except ValueError:
            return (c["selected_bg"], c["subtext"], "No deadline")

        days_left = (due_date - today).days
        if days_left <= 3:
            return ("#FF7A8F", "white", "Near deadline")
        if days_left <= 7:
            return ("#FFD978", c["text"], "Upcoming")
        return ("#99D8B0", c["text"], "On track")

    def render_calendar(target_frame=None, expanded=False):
        host = target_frame or cal_frame

        for w in host.winfo_children():
            w.destroy()

        if not expanded:
            highlighted_buttons.clear()

        top = ctk.CTkFrame(host, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(12, 8))

        def prev():
            nonlocal month, year
            month -= 1
            if month < 1:
                month = 12
                year -= 1
            render_calendar(target_frame=host, expanded=expanded)

        def next_m():
            nonlocal month, year
            month += 1
            if month > 12:
                month = 1
                year += 1
            render_calendar(target_frame=host, expanded=expanded)

        def open_large_calendar():
            viewer = ctk.CTkToplevel(root)
            viewer.title("Deadline Calendar")
            viewer.geometry("980x720")
            viewer.transient(root)

            viewer_frame = ctk.CTkFrame(viewer, fg_color=c["card"], corner_radius=20, border_width=1, border_color=c["border"])
            viewer_frame.pack(fill="both", expand=True, padx=18, pady=18)

            previous_zoom = calendar_zoom["value"]
            calendar_zoom["value"] = 2
            render_calendar(target_frame=viewer_frame, expanded=True)
            calendar_zoom["value"] = previous_zoom

        prev_btn = ctk.CTkButton(top, text="<", width=32, command=prev)
        style_soft_button(prev_btn)
        prev_btn.pack(side="left")

        ctk.CTkLabel(
            top,
            text=f"{calendar.month_name[month]} {year}",
            font=("Segoe UI Semibold", 16),
            text_color=c["text"]
        ).pack(side="left", expand=True)

        expand_btn = ctk.CTkButton(top, text="⤢", width=32, command=open_large_calendar)
        style_soft_button(expand_btn)
        expand_btn.pack(side="right", padx=(6, 0))

        next_btn = ctk.CTkButton(top, text=">", width=32, command=next_m)
        style_soft_button(next_btn)
        next_btn.pack(side="right")

        if expanded:
            legend = ctk.CTkFrame(host, fg_color="transparent")
            legend.pack(fill="x", padx=12, pady=(0, 8))

            for ribbon_color, label in [("#FF7A8F", "Near"), ("#FFD978", "Upcoming"), ("#99D8B0", "On track")]:
                badge = ctk.CTkFrame(legend, fg_color="transparent")
                badge.pack(side="left", padx=(0, 10))
                ctk.CTkFrame(badge, fg_color=ribbon_color, width=16, height=8, corner_radius=4).pack(side="left", padx=(0, 4))
                ctk.CTkLabel(badge, text=label, font=("Segoe UI", 10), text_color=c["subtext"]).pack(side="left")

        grid = ctk.CTkFrame(host, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        for i in range(7):
            grid.grid_columnconfigure(i, weight=1, uniform="calendar")

        days = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]
        for i, d in enumerate(days):
            ctk.CTkLabel(
                grid,
                text=d if expanded else d[0],
                font=("Segoe UI Semibold", 11 if expanded else 9),
                text_color=c["subtext"]
            ).grid(row=0, column=i, pady=(0, 6))

        month_days = calendar.monthcalendar(year, month)
        dims = {"width": 54, "height": 96, "show_names": True} if expanded else {"width": 28, "height": 28, "show_names": False}

        for r, week in enumerate(month_days):
            for c_i, day in enumerate(week):
                if day == 0:
                    continue

                date_obj = datetime(year, month, day)
                date_str = date_obj.strftime("%m/%d/%Y")
                day_orders = [order for order in orders if order["deadline"] == date_str]
                ribbon_color = c["border"]
                ribbon_label = "No project"
                text_color = c["subtext"]

                if day_orders:
                    ribbon_color, text_color, ribbon_label = deadline_style(date_str)

                if expanded:
                    cell = ctk.CTkFrame(
                        grid,
                        fg_color=c["card"],
                        corner_radius=16,
                        border_width=1,
                        border_color=c["border"],
                        width=dims["width"],
                        height=dims["height"]
                    )
                    cell.grid(row=r+1, column=c_i, padx=4, pady=4, sticky="nsew")
                    cell.grid_propagate(False)

                    ribbon = ctk.CTkFrame(cell, fg_color=ribbon_color, height=8, corner_radius=8)
                    ribbon.pack(fill="x", padx=8, pady=(8, 6))

                    body = ctk.CTkFrame(cell, fg_color="transparent")
                    body.pack(fill="both", expand=True, padx=8, pady=(0, 8))

                    ctk.CTkLabel(
                        body,
                        text=str(day),
                        font=("Segoe UI Semibold", 16),
                        text_color=c["text"]
                    ).pack(anchor="w")

                    if day_orders:
                        ctk.CTkLabel(
                            body,
                            text=f"{len(day_orders)} project" + ("" if len(day_orders) == 1 else "s"),
                            font=("Segoe UI", 10),
                            text_color=text_color
                        ).pack(anchor="w", pady=(2, 0))
                        ctk.CTkLabel(
                            body,
                            text=day_orders[0]["name"][:14],
                            font=("Segoe UI", 10),
                            text_color=c["subtext"]
                        ).pack(anchor="w", pady=(2, 0))
                    else:
                        ctk.CTkLabel(
                            body,
                            text="Free day",
                            font=("Segoe UI", 10),
                            text_color=c["subtext"]
                        ).pack(anchor="w", pady=(2, 0))

                    for widget in (cell, ribbon, body):
                        widget.bind("<Button-1>", lambda e, ds=date_str: select_date(ds))
                else:
                    mini_day = ctk.CTkButton(
                        grid,
                        text=str(day),
                        width=28,
                        height=28,
                        corner_radius=14,
                        fg_color=c["card"],
                        hover_color=c["selected_bg"],
                        text_color=c["text"],
                        border_width=1,
                        border_color=c["border"],
                        font=("Segoe UI Semibold", 10),
                        command=lambda ds=date_str: select_date(ds)
                    )
                    mini_day.grid(row=r+1, column=c_i, padx=2, pady=2)

                    if day_orders:
                        dot = ctk.CTkFrame(grid, fg_color=ribbon_color, width=8, height=8, corner_radius=6)
                        dot.place(in_=mini_day, relx=0.82, rely=0.18, anchor="center")

                    highlighted_buttons[date_str] = mini_day

        footer = ctk.CTkFrame(host, fg_color="transparent")
        footer.pack(fill="x", padx=12, pady=(0, 12))

        if expanded:
            ctk.CTkLabel(
                footer,
                text="Ribbon colors: red = near, yellow = upcoming, green = on track.",
                font=("Segoe UI", 10),
                text_color=c["subtext"]
            ).pack(side="left")
        else:
            ctk.CTkLabel(
                footer,
                text="Tap ⤢ to expand calendar",
                font=("Segoe UI", 10),
                text_color=c["subtext"]
            ).pack(side="left")

        reset_btn = ctk.CTkButton(footer, text="Reset Filter", command=clear_filter)
        style_primary_button(reset_btn)
        reset_btn.pack(side="right")

    def clear_filter():
        selected_date["value"] = None

        for b in highlighted_buttons.values():
            b.configure(border_width=1, border_color=c["border"])

        refresh()

    refresh()
    render_calendar()

def build_sales_list():
    c = get_theme()

    frame = ctk.CTkFrame(main_frame, fg_color=c["bg"])
    frame.pack(fill="both", expand=True)

    container = ctk.CTkFrame(frame, fg_color=c["card"], corner_radius=24, border_width=1, border_color=c["border"])
    container.pack(fill="both", expand=True, padx=20, pady=20)

    today = datetime.now()
    month = today.month
    year = today.year

    selected_date = {"value": None}
    highlighted = {}

    receipt_frame = ctk.CTkFrame(container, fg_color="transparent")
    receipt_frame.pack(fill="x", pady=10)

    def show_receipts(date_clicked):
        selected_date["value"] = date_clicked

        for b in highlighted.values():
            b.configure(border_width=0)

        if date_clicked in highlighted:
            highlighted[date_clicked].configure(border_width=2, border_color=PINK)

        for w in receipt_frame.winfo_children():
            w.destroy()

        date_sales = sales_data.get(date_clicked, {})
        grand_total = 0

        for i, cat in enumerate(sales_categories):
            sales_list = date_sales.get(cat, [])
            total = sum(q * p for q, p in sales_list)
            grand_total += total

            card = ctk.CTkFrame(receipt_frame, fg_color=c["card_soft"], width=140, height=120, corner_radius=18, border_width=1, border_color=c["border"])
            card.grid(row=0, column=i, padx=10)
            card.pack_propagate(False)

            ctk.CTkLabel(card, text=cat).pack(pady=5)
            ctk.CTkLabel(card, text=f"₱ {total:.2f}").pack()

    cal = ctk.CTkFrame(container, fg_color=c["card_soft"], corner_radius=18, border_width=1, border_color=c["border"])
    cal.pack(pady=10)

    def render_calendar():
        for w in cal.winfo_children():
            w.destroy()

        top = ctk.CTkFrame(cal)
        top.pack(fill="x")

        def prev():
            nonlocal month, year
            month -= 1
            if month < 1:
                month = 12
                year -= 1
            render_calendar()

        def next_m():
            nonlocal month, year
            month += 1
            if month > 12:
                month = 1
                year += 1
            render_calendar()

        ctk.CTkButton(top, text="<", width=30, command=prev).pack(side="left")
        ctk.CTkLabel(top, text=f"{calendar.month_name[month]} {year}").pack(side="left", expand=True)
        ctk.CTkButton(top, text=">", width=30, command=next_m).pack(side="right")

        grid = ctk.CTkFrame(cal)
        grid.pack()

        days = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]
        for i, d in enumerate(days):
            ctk.CTkLabel(grid, text=d).grid(row=0, column=i)

        for r, week in enumerate(calendar.monthcalendar(year, month)):
            for c_i, day in enumerate(week):
                if day == 0:
                    continue

                date_str = f"{month}/{day}/{year}"

                btn = ctk.CTkButton(
                    grid,
                    text=str(day),
                    width=32,
                    height=28,
                    command=lambda ds=date_str: show_receipts(ds)
                )
                btn.grid(row=r+1, column=c_i, padx=2, pady=2)
                highlighted[date_str] = btn

    render_calendar()
def build_calculator():
    c = get_theme()
    for w in main_frame.winfo_children():
        w.destroy()

    container = ctk.CTkFrame(main_frame, fg_color=c["card"], corner_radius=24, border_width=1, border_color=c["border"])
    container.pack(fill="both", expand=True, padx=30, pady=20)

    title = ctk.CTkLabel(container, text="Costing Calculator", font=("Segoe UI", 22, "bold"), text_color=PINK)
    title.pack(anchor="w", padx=20, pady=10)

    project_name = tk.StringVar()
    project_type = tk.StringVar(value="Amigurumi")

    labor_rate = tk.DoubleVar(value=60.0)
    labor_hours = tk.DoubleVar(value=2.0)
    profit_margin = tk.DoubleVar(value=30.0)
    platform_fee = tk.DoubleVar(value=5.0)

    packaging_cost = tk.DoubleVar(value=20.0)

    info = ctk.CTkFrame(container, fg_color="transparent")
    info.pack(fill="x", padx=20, pady=10)

    ctk.CTkLabel(info, text="Project Name", text_color=c["subtext"]).grid(row=0, column=0, sticky="w")
    ctk.CTkEntry(info, textvariable=project_name, fg_color=c["input"], border_color=c["border"]).grid(row=0, column=1, padx=10)

    ctk.CTkLabel(info, text="Type", text_color=c["subtext"]).grid(row=0, column=2, sticky="w")
    ttk.Combobox(info, textvariable=project_type, values=["Amigurumi","Bouquet","Wearable"]).grid(row=0, column=3)

    mat_frame = ctk.CTkFrame(container, fg_color=c["card_soft"], corner_radius=18, border_width=1, border_color=c["border"])
    mat_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = ("Item","Qty","Cost","Total")
    tree = ttk.Treeview(mat_frame, columns=columns, show="headings", height=8)

    for col in columns:
        tree.heading(col, text=col)

    tree.pack(fill="both", expand=True)

    input_row = ctk.CTkFrame(container, fg_color="transparent")
    input_row.pack(fill="x", padx=20, pady=5)

    name = ctk.CTkEntry(input_row, placeholder_text="Item", fg_color=c["input"], border_color=c["border"])
    name.pack(side="left", padx=5)

    qty = ctk.CTkEntry(input_row, width=60, fg_color=c["input"], border_color=c["border"])
    qty.pack(side="left", padx=5)
    apply_numeric_entry_behavior(qty)

    cost = ctk.CTkEntry(input_row, width=80, fg_color=c["input"], border_color=c["border"])
    cost.pack(side="left", padx=5)
    apply_numeric_entry_behavior(cost)

    def add_item():
        try:
            n = name.get().strip()
            if not n:
                raise ValueError("Item name is required.")
            quantity = parse_required_float(qty.get(), "Quantity")
            unit_cost = parse_required_float(cost.get(), "Cost")
            if quantity <= 0 or unit_cost < 0:
                raise ValueError("Quantity must be greater than 0 and cost cannot be negative.")
            t = quantity * unit_cost
            tree.insert("", "end", values=(n, quantity, unit_cost, f"{t:.2f}"))
            name.delete(0, "end")
            qty.delete(0, "end")
            cost.delete(0, "end")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    add_btn = ctk.CTkButton(input_row, text="Add", command=add_item)
    style_soft_button(add_btn)
    add_btn.pack(side="left", padx=10)

    result = ctk.CTkLabel(container, text="₱ 0.00", font=("Segoe UI", 24, "bold"), text_color=PINK)
    result.pack(pady=20)

    def calculate():
        total = 0
        for child in tree.get_children():
            total += float(tree.item(child)["values"][3])

        labor = labor_rate.get() * labor_hours.get()
        base = total + labor + packaging_cost.get()

        margin = profit_margin.get() / 100
        if margin >= 1:
            messagebox.showerror("Error", "Profit margin must be less than 100%.")
            return
        price = base / (1 - margin)

        fee = platform_fee.get() / 100
        final = price * (1 + fee)

        result.configure(text=f"₱ {final:.2f}")

    calculate_btn = ctk.CTkButton(container, text="Calculate", height=40, command=calculate)
    style_primary_button(calculate_btn)
    calculate_btn.pack()

def build_recipe():
    c = get_theme()
    mode = recipe_workspace.get("mode", "browse")
    selected_index = recipe_workspace.get("selected_index")
    selected_recipe = recipes[selected_index] if selected_index is not None and 0 <= selected_index < len(recipes) else None

    frame = ctk.CTkFrame(main_frame, fg_color=c["bg"])
    frame.pack(fill="both", expand=True)

    container = ctk.CTkFrame(frame, fg_color=c["card"], corner_radius=28, border_width=1, border_color=c["border"])
    container.pack(fill="both", expand=True, padx=20, pady=18)

    header = ctk.CTkFrame(container, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
    header.pack(fill="x", padx=18, pady=(18, 12))

    title_wrap = ctk.CTkFrame(header, fg_color="transparent")
    title_wrap.pack(side="left", fill="x", expand=True, padx=22, pady=18)

    ctk.CTkLabel(title_wrap, text="Recipe Studio", font=("Georgia", 28, "bold"), text_color=c["text"]).pack(anchor="w")
    ctk.CTkLabel(
        title_wrap,
        text="Browse, create, edit, and review recipes without leaving the main workspace.",
        font=("Segoe UI", 11),
        text_color=c["subtext"]
    ).pack(anchor="w", pady=(6, 0))

    action_wrap = ctk.CTkFrame(header, fg_color="transparent")
    action_wrap.pack(side="right", padx=20, pady=18)

    add_btn = ctk.CTkButton(action_wrap, text="+ Add Recipe", width=124, command=lambda: open_recipe_workspace("add"))
    style_primary_button(add_btn)
    add_btn.pack(side="left", padx=(0, 8))

    browse_btn = ctk.CTkButton(action_wrap, text="Browse", width=98, command=lambda: open_recipe_workspace("browse", selected_index))
    style_soft_button(browse_btn)
    browse_btn.pack(side="left")

    body = ctk.CTkFrame(container, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=18, pady=(0, 18))
    body.grid_columnconfigure(0, weight=9, uniform="recipe")
    body.grid_columnconfigure(1, weight=11, uniform="recipe")
    body.grid_rowconfigure(0, weight=1)

    library = ctk.CTkFrame(body, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
    library.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

    detail = ctk.CTkScrollableFrame(
        body,
        fg_color=c["bg"],
        corner_radius=0,
        scrollbar_button_color=c["card_pop"],
        scrollbar_button_hover_color=PINK_HOVER_SOFT
    )
    detail.grid(row=0, column=1, sticky="nsew")

    ctk.CTkLabel(library, text="Recipe Library", font=("Segoe UI Semibold", 18), text_color=c["text"]).pack(anchor="w", padx=18, pady=(18, 4))
    ctk.CTkLabel(library, text=f"{len(recipes)} saved recipe(s)", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=18, pady=(0, 12))

    library_scroll = ctk.CTkScrollableFrame(
        library,
        fg_color="transparent",
        corner_radius=0,
        scrollbar_button_color=c["card_pop"],
        scrollbar_button_hover_color=PINK_HOVER_SOFT
    )
    library_scroll.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def recipe_card(parent, recipe, index):
        is_selected = selected_index == index and mode in {"view", "edit"}
        card = ctk.CTkFrame(
            parent,
            fg_color=c["card"] if not is_selected else c["selected_bg"],
            corner_radius=20,
            border_width=1,
            border_color=PINK if is_selected else c["border"]
        )
        card.pack(fill="x", pady=8, padx=6)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=14, pady=14)

        photo = load_image_path(recipe.get("image"), (82, 82)) if recipe.get("image") else None
        if photo:
            img = ctk.CTkLabel(inner, image=photo, text="")
            img.image = photo
            img.pack(side="left", padx=(0, 12))
        else:
            fallback = ctk.CTkFrame(inner, width=82, height=82, fg_color=c["card_pop"], corner_radius=18)
            fallback.pack(side="left", padx=(0, 12))
            fallback.pack_propagate(False)
            ctk.CTkLabel(fallback, text=recipe.get("name", "R")[:1].upper(), font=("Georgia", 24, "bold"), text_color=PINK).pack(expand=True)

        text_wrap = ctk.CTkFrame(inner, fg_color="transparent")
        text_wrap.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(text_wrap, text=recipe.get("name", "Untitled"), font=("Segoe UI Semibold", 16), text_color=c["text"]).pack(anchor="w")
        materials_preview = recipe.get("materials", "").strip().splitlines()[0] if recipe.get("materials", "").strip() else "No materials yet"
        ctk.CTkLabel(text_wrap, text=materials_preview[:48], font=("Segoe UI", 10), text_color=c["subtext"], wraplength=180, justify="left").pack(anchor="w", pady=(6, 0))

        def open_view(_event=None):
            open_recipe_workspace("view", index)

        for widget in (card, inner, text_wrap):
            widget.bind("<Button-1>", open_view)

    if recipes:
        for idx, recipe in enumerate(recipes):
            recipe_card(library_scroll, recipe, idx)
    else:
        empty = ctk.CTkFrame(library_scroll, fg_color=c["card"], corner_radius=20, border_width=1, border_color=c["border"])
        empty.pack(fill="x", padx=6, pady=8)
        ctk.CTkLabel(empty, text="No recipes yet", font=("Segoe UI Semibold", 18), text_color=c["text"]).pack(anchor="w", padx=18, pady=(18, 4))
        ctk.CTkLabel(empty, text="Create your first recipe from the button above.", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=18, pady=(0, 18))

    notice = ctk.StringVar(value="Choose a recipe from the library or create a new one.")

    def form_title_and_subtitle():
        if mode == "add":
            return "Create Recipe", "Build a new recipe directly in the workspace."
        if mode == "edit" and selected_recipe:
            return "Edit Recipe", "Update the selected recipe without leaving this page."
        if selected_recipe:
            return selected_recipe.get("name", "Recipe"), "Review the full recipe details here."
        return "Recipe Details", "Select a recipe from the library to review or edit it."

    title_text, subtitle_text = form_title_and_subtitle()
    hero = ctk.CTkFrame(detail, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
    hero.pack(fill="x", pady=(0, 12))
    ctk.CTkLabel(hero, text=title_text, font=("Georgia", 28, "bold"), text_color=c["text"]).pack(anchor="w", padx=22, pady=(18, 4))
    ctk.CTkLabel(hero, text=subtitle_text, font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=22, pady=(0, 10))
    ctk.CTkLabel(hero, textvariable=notice, font=("Segoe UI", 10), text_color=PINK).pack(anchor="w", padx=22, pady=(0, 18))

    editable = mode in {"add", "edit"}
    recipe_data = selected_recipe if selected_recipe else {"name": "", "materials": "• ", "procedure": "1. ", "image": None}
    path = {"img": recipe_data.get("image")}

    def section(parent, title, subtitle=None):
        card = ctk.CTkFrame(parent, fg_color=c["card_soft"], corner_radius=22, border_width=1, border_color=c["border"])
        card.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(card, text=title, font=("Segoe UI Semibold", 17), text_color=c["text"]).pack(anchor="w", padx=20, pady=(16, 4))
        if subtitle:
            ctk.CTkLabel(card, text=subtitle, font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w", padx=20, pady=(0, 12))
        return card

    overview = section(detail, "Recipe Overview", "Images and core details stay here while you work.")
    preview_row = ctk.CTkFrame(overview, fg_color="transparent")
    preview_row.pack(fill="x", padx=20, pady=(0, 18))

    image_frame = ctk.CTkFrame(preview_row, fg_color=c["card"], corner_radius=20, border_width=1, border_color=c["border"], width=210, height=210)
    image_frame.pack(side="left", padx=(0, 16))
    image_frame.pack_propagate(False)
    image_label = ctk.CTkLabel(image_frame, text="")
    image_label.pack(expand=True)

    def refresh_recipe_image():
        photo = load_image_path(path["img"], (180, 180)) if path["img"] else None
        if photo:
            image_label.configure(image=photo, text="")
            image_label.image = photo
        else:
            image_label.configure(image=None, text="No image selected", font=("Segoe UI", 12), text_color=c["subtext"])
            image_label.image = None

    refresh_recipe_image()

    info_col = ctk.CTkFrame(preview_row, fg_color="transparent")
    info_col.pack(side="left", fill="both", expand=True)

    ctk.CTkLabel(info_col, text="Recipe Name", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", pady=(0, 6))
    name_entry = ctk.CTkEntry(info_col, height=44, fg_color=c["input"], border_color=c["border"], corner_radius=14)
    name_entry.insert(0, recipe_data.get("name", ""))
    name_entry.pack(fill="x", pady=(0, 12))
    apply_focus_effect(name_entry)

    image_button_row = ctk.CTkFrame(info_col, fg_color="transparent")
    image_button_row.pack(fill="x")

    def upload_recipe_image():
        selected = filedialog.askopenfilename()
        if selected:
            path["img"] = selected
            refresh_recipe_image()
            notice.set("Recipe image updated.")

    upload_btn = ctk.CTkButton(image_button_row, text="Upload Image", width=118, command=upload_recipe_image)
    style_soft_button(upload_btn)
    upload_btn.pack(side="left", padx=(0, 8))

    if selected_recipe:
        edit_btn = ctk.CTkButton(image_button_row, text="Edit", width=88, command=lambda: open_recipe_workspace("edit", selected_index))
        if not editable:
            style_primary_button(edit_btn)
            edit_btn.pack(side="left", padx=(0, 8))

        delete_btn = ctk.CTkButton(image_button_row, text="Delete", width=88, command=lambda: delete_recipe(selected_recipe, None))
        style_soft_button(delete_btn)
        delete_btn.pack(side="left")

    materials_card = section(detail, "Materials", "Keep this list clear and scannable for repeat work.")
    materials_box = ctk.CTkTextbox(materials_card, height=170, border_width=1, border_color=c["border"], corner_radius=16, fg_color=c["input"], text_color=c["text"])
    materials_box.pack(fill="x", padx=20, pady=(0, 18))
    materials_box.insert("0.0", recipe_data.get("materials", "• "))

    procedure_card = section(detail, "Procedure", "Document the making process step by step.")
    procedure_box = ctk.CTkTextbox(procedure_card, height=220, border_width=1, border_color=c["border"], corner_radius=16, fg_color=c["input"], text_color=c["text"])
    procedure_box.pack(fill="x", padx=20, pady=(0, 18))
    procedure_box.insert("0.0", recipe_data.get("procedure", "1. "))

    if not editable:
        name_entry.configure(state="disabled")
        materials_box.configure(state="disabled")
        procedure_box.configure(state="disabled")
        upload_btn.configure(state="disabled")

    action_bar = ctk.CTkFrame(detail, fg_color=c["card_soft"], corner_radius=22, border_width=1, border_color=c["border"])
    action_bar.pack(fill="x")

    def save_recipe_changes():
        recipe_name = name_entry.get().strip()
        materials_value = materials_box.get("0.0", "end").strip()
        procedure_value = procedure_box.get("0.0", "end").strip()

        if not recipe_name:
            notice.set("Recipe name is required.")
            return
        if not materials_value:
            notice.set("Materials cannot be empty.")
            return
        if not procedure_value:
            notice.set("Procedure cannot be empty.")
            return

        payload = {
            "name": recipe_name,
            "materials": materials_box.get("0.0", "end").strip(),
            "procedure": procedure_box.get("0.0", "end").strip(),
            "image": path["img"]
        }

        if mode == "add":
            recipes.append(payload)
            notice.set("Recipe created successfully.")
            open_recipe_workspace("view", len(recipes) - 1)
            return

        if selected_recipe:
            selected_recipe.update(payload)
            notice.set("Recipe updated successfully.")
            open_recipe_workspace("view", selected_index)

    ctk.CTkLabel(action_bar, text="Changes stay in the main workspace while you manage recipes.", font=("Segoe UI", 11), text_color=c["subtext"]).pack(side="left", padx=18, pady=16)

    if editable:
        save_btn = ctk.CTkButton(action_bar, text="Save Recipe", width=126, height=42, command=save_recipe_changes)
        style_primary_button(save_btn)
        save_btn.pack(side="right", padx=16, pady=12)

        cancel_btn = ctk.CTkButton(action_bar, text="Cancel", width=98, height=42, command=lambda: open_recipe_workspace("browse" if selected_index is None else "view", selected_index))
        style_soft_button(cancel_btn)
        cancel_btn.pack(side="right", padx=(0, 8), pady=12)
    elif selected_recipe:
        open_edit_btn = ctk.CTkButton(action_bar, text="Edit Recipe", width=126, height=42, command=lambda: open_recipe_workspace("edit", selected_index))
        style_primary_button(open_edit_btn)
        open_edit_btn.pack(side="right", padx=16, pady=12)

def show_recipe_popup(recipe):
    if recipe in recipes:
        open_recipe_workspace("view", recipes.index(recipe))

def delete_recipe(recipe, window):
    if recipe in recipes:
        idx = recipes.index(recipe)
        recipes.remove(recipe)
        next_index = None if not recipes else min(idx, len(recipes) - 1)
        open_recipe_workspace("browse" if next_index is None else "view", next_index)

def edit_recipe(recipe):
    if recipe in recipes:
        open_recipe_workspace("edit", recipes.index(recipe))

def build_add_recipe():
    open_recipe_workspace("add")

def build_home_modern():
    c = get_theme()
    main_frame.configure(fg_color=c["bg"])

    home_border = c["border"] if ctk.get_appearance_mode().lower() == "light" else c["card_soft"]

    frame = ctk.CTkScrollableFrame(
        main_frame,
        fg_color=c["bg"],
        bg_color=c["bg"],
        corner_radius=0,
        scrollbar_fg_color=c["bg"],
        scrollbar_button_color=c["card_soft"],
        scrollbar_button_hover_color=PINK_HOVER_SOFT
    )
    frame.pack(fill="both", expand=True, padx=24, pady=18)

    hero = ctk.CTkFrame(
        frame,
        fg_color=c["card"],
        corner_radius=32,
        border_width=1,
        border_color=home_border
    )
    hero.pack(fill="x", padx=6, pady=(8, 20))

    hero_left = ctk.CTkFrame(hero, fg_color="transparent")
    hero_left.pack(side="left", fill="both", expand=True, padx=30, pady=30)

    ctk.CTkLabel(
        hero_left,
        text="Welcome back,\nIca",
        font=("Georgia", 34, "bold"),
        text_color=c["text"],
        justify="left"
    ).pack(anchor="w")

    ctk.CTkLabel(
        hero_left,
        text="What would you like to do today?",
        font=("Segoe UI", 13),
        text_color=c["subtext"],
        justify="left"
    ).pack(anchor="w", pady=(12, 18))

    hero_button = ctk.CTkButton(
        hero_left,
        text="Create New Sale",
        width=170,
        height=42,
        font=("Segoe UI Semibold", 13),
        command=lambda: show_page("new_sale")
    )
    style_primary_button(hero_button)
    hero_button.pack(anchor="w")

    quote_panel = ctk.CTkFrame(hero, fg_color=c["card_pop"], corner_radius=28, border_width=1, border_color=home_border)
    quote_panel.pack(side="right", padx=26, pady=26)

    ctk.CTkLabel(
        quote_panel,
        text='"Beautiful craft deserves\nbeautiful planning."',
        font=("Georgia", 20, "italic"),
        text_color=PINK,
        justify="left"
    ).pack(anchor="w", padx=28, pady=(28, 12))

    ctk.CTkLabel(
        quote_panel,
        text="Keep your flow soft, minimal, and clear.",
        font=("Segoe UI", 11),
        text_color=c["subtext"]
    ).pack(anchor="w", padx=28, pady=(0, 28))

    section = ctk.CTkFrame(frame, fg_color="transparent")
    section.pack(fill="both", expand=True, padx=4, pady=(4, 0))

    heading_row = ctk.CTkFrame(section, fg_color="transparent")
    heading_row.pack(fill="x")

    ctk.CTkLabel(
        heading_row,
        text="Quick Actions",
        font=("Segoe UI Semibold", 18),
        text_color=c["text"]
    ).pack(side="left")

    ctk.CTkLabel(
        heading_row,
        text="Choose a space to open.",
        font=("Segoe UI", 12),
        text_color=c["subtext"]
    ).pack(side="right")

    grid = ctk.CTkFrame(section, fg_color="transparent")
    grid.pack(fill="both", expand=True, pady=(18, 0))

    def card(img_file, title, subtitle, parent_grid, command=None):
        card_frame = ctk.CTkFrame(
            parent_grid,
            fg_color=c["card"],
            corner_radius=24,
            width=210,
            height=220,
            border_width=1,
            border_color=home_border
        )
        card_frame.grid_propagate(False)

        inner = ctk.CTkFrame(card_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=18, pady=18)

        photo = load_image(img_file, (78, 78))
        if photo:
            lbl = ctk.CTkLabel(inner, image=photo, text="")
            lbl.image = photo
        else:
            lbl = ctk.CTkLabel(inner, text=title[:1], font=("Segoe UI Semibold", 26), text_color=PINK)
        lbl.pack(anchor="w", pady=(0, 14))

        ctk.CTkLabel(
            inner,
            text=title,
            font=("Segoe UI Semibold", 18),
            text_color=c["text"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            inner,
            text=subtitle,
            font=("Segoe UI", 12),
            text_color=c["subtext"],
            wraplength=160,
            justify="left"
        ).pack(anchor="w", pady=(6, 14))

        open_btn = ctk.CTkButton(
            inner,
            text="Open",
            height=34,
            font=("Segoe UI Semibold", 12),
            command=command
        )
        style_soft_button(open_btn)
        open_btn.pack(anchor="w", side="bottom")

        def lift(e):
            card_frame.configure(fg_color=c["card_pop"], border_color=PINK)
            style_primary_button(open_btn)

        def drop(e):
            card_frame.configure(fg_color=c["card"], border_color=home_border)
            style_soft_button(open_btn)

        for widget in (card_frame, inner, lbl):
            widget.bind("<Enter>", lift)
            widget.bind("<Leave>", drop)
            if command:
                widget.bind("<Button-1>", lambda e: command())

        return card_frame

    items = [
        ("icon_new_sales.png", "New Sale", "Capture a fresh order and record customer details.", lambda: show_page("new_sale")),
        ("icon_sales_list.png", "Orders", "View deadlines, statuses, and delivery priorities.", lambda: show_page("orders")),
        ("icon_calculator.png", "Calculator", "Estimate pricing with labor, fees, and profit margin.", lambda: show_page("calculator")),
        ("icon_receipts.png", "Receipts", "Review category totals and daily sales snapshots.", lambda: show_page("receipts")),
    ]

    for i, (img, title, subtitle, cmd) in enumerate(items):
        card_widget = card(img, title, subtitle, grid, command=cmd)
        card_widget.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
        grid.grid_columnconfigure(i, weight=1)

def build_sales_list():
    c = get_theme()
    is_dark = ctk.get_appearance_mode().lower() == "dark"

    frame = ctk.CTkFrame(main_frame, fg_color=c["bg"])
    frame.pack(fill="both", expand=True)

    container = ctk.CTkFrame(
        frame,
        fg_color=c["card"],
        corner_radius=28,
        border_width=1,
        border_color=c["border"]
    )
    container.pack(fill="both", expand=True, padx=22, pady=18)

    def get_order_total(order):
        value = order.get("quoted_price", order.get("price", 0))
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    def get_order_category(order):
        raw = order.get("item", "Untitled").strip()
        if not raw:
            return "Untitled"
        return raw.split()[0][:18].title()

    header = ctk.CTkFrame(container, fg_color=c["card_soft"], corner_radius=26, border_width=1, border_color=c["border"])
    header.pack(fill="x", padx=20, pady=(20, 12))

    title_wrap = ctk.CTkFrame(header, fg_color="transparent")
    title_wrap.pack(side="left", fill="x", expand=True, padx=22, pady=20)

    ctk.CTkLabel(
        title_wrap,
        text="Receipts",
        font=("Georgia", 28, "bold"),
        text_color=c["text"]
    ).pack(anchor="w")

    ctk.CTkLabel(
        title_wrap,
        text="Search orders, generate receipts, and review every generated receipt in one place.",
        font=("Segoe UI", 11),
        text_color=c["subtext"]
    ).pack(anchor="w", pady=(4, 0))

    action_row = ctk.CTkFrame(header, fg_color="transparent")
    action_row.pack(side="right", padx=20, pady=20)

    orders_btn = ctk.CTkButton(action_row, text="Open Sales List", width=128, command=lambda: show_page("orders"))
    style_soft_button(orders_btn)
    orders_btn.pack(side="left", padx=(0, 8))

    new_sale_btn = ctk.CTkButton(action_row, text="+ New Sale", width=108, command=lambda: show_page("new_sale"))
    style_primary_button(new_sale_btn)
    new_sale_btn.pack(side="left")

    search_var = ctk.StringVar()
    selected_order_id = {"value": None}
    selected_receipt_id = {"value": None}

    search_row = ctk.CTkFrame(container, fg_color="transparent")
    search_row.pack(fill="x", padx=20, pady=(0, 14))

    search_shell = ctk.CTkFrame(search_row, fg_color=c["card_soft"], corner_radius=20, border_width=1, border_color=c["border"])
    search_shell.pack(fill="x")

    ctk.CTkLabel(
        search_shell,
        text="Find Orders Or Receipts",
        font=("Segoe UI Semibold", 12),
        text_color=c["subtext"]
    ).pack(side="left", padx=(18, 10), pady=14)

    search_entry = ctk.CTkEntry(
        search_shell,
        textvariable=search_var,
        placeholder_text="Find receipt number...",
        height=42,
        fg_color=c["input"],
        border_color=c["border"],
        corner_radius=14
    )
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 16), pady=10)

    summary_row = ctk.CTkFrame(container, fg_color="transparent")
    summary_row.pack(fill="x", padx=20, pady=(0, 14))

    total_orders = len(orders)
    total_receipts = len(generated_receipts)
    completed_orders = sum(1 for order in orders if order.get("status") == "Completed")
    pending_orders = max(total_orders - completed_orders, 0)
    total_value = sum(get_order_total(order) for order in orders)

    summary_cards = [
        ("Tracked Orders", str(total_orders), "All saved orders in your workspace."),
        ("Generated Receipts", str(total_receipts), "Every receipt created from an order."),
        ("Completed Orders", str(completed_orders), "Finished and marked as done."),
        ("Quoted Total", f"PHP {total_value:,.2f}", "Uses saved quote amounts when available.")
    ]

    for idx, (label, value, note) in enumerate(summary_cards):
        card = ctk.CTkFrame(
            summary_row,
            fg_color=c["card_soft"] if idx != 3 else c["card_pop"],
            corner_radius=20,
            border_width=1,
            border_color=c["border"]
        )
        card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
        summary_row.grid_columnconfigure(idx, weight=1)

        ctk.CTkLabel(card, text=label, font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(card, text=value, font=("Segoe UI Semibold", 20), text_color=PINK if idx == 3 else c["text"]).pack(anchor="w", padx=16)
        ctk.CTkLabel(card, text=note, font=("Segoe UI", 10), text_color=c["subtext"], wraplength=180, justify="left").pack(anchor="w", padx=16, pady=(4, 14))

    body = ctk.CTkFrame(container, fg_color="transparent")
    body.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    body.grid_columnconfigure(0, weight=10, uniform="receipt-cols")
    body.grid_columnconfigure(1, weight=9, uniform="receipt-cols")
    body.grid_rowconfigure(0, weight=1)
    body.grid_rowconfigure(1, weight=1)

    orders_panel = ctk.CTkFrame(body, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
    orders_panel.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 12))
    body.grid_columnconfigure(0, minsize=340)

    history_panel = ctk.CTkFrame(body, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
    history_panel.grid(row=0, column=1, sticky="nsew")

    preview_panel = ctk.CTkScrollableFrame(
        body,
        fg_color=c["bg"],
        corner_radius=0,
        scrollbar_button_color=c["card_pop"],
        scrollbar_button_hover_color=PINK_HOVER_SOFT
    )
    preview_panel.grid(row=1, column=1, sticky="nsew", pady=(12, 0))

    table_style = ttk.Style(master=root)
    table_style.configure("Receipt.Treeview", background=c["card"], foreground=c["text"], fieldbackground=c["card"], rowheight=34, borderwidth=0)
    table_style.configure("Receipt.Treeview.Heading", background=PINK, foreground="white", font=("Segoe UI", 10, "bold"))
    table_style.map("Receipt.Treeview", background=[("selected", c["selected_bg"])], foreground=[("selected", c["text"])])

    orders_header = ctk.CTkFrame(orders_panel, fg_color="transparent")
    orders_header.pack(fill="x", padx=18, pady=(18, 8))
    ctk.CTkLabel(orders_header, text="Orders Ready For Receipts", font=("Segoe UI Semibold", 18), text_color=c["text"]).pack(anchor="w")
    ctk.CTkLabel(orders_header, text="Select an order, then generate a polished receipt.", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", pady=(4, 0))

    order_columns = ("ID", "Customer", "Item", "Quoted")
    order_table_wrap = ctk.CTkFrame(orders_panel, fg_color=c["card"], corner_radius=18, border_width=1, border_color=c["border"])
    order_table_wrap.pack(fill="both", expand=True, padx=18, pady=(0, 12))
    order_tree = ttk.Treeview(order_table_wrap, columns=order_columns, show="headings", height=15, style="Receipt.Treeview")
    for col, width, anchor in [
        ("ID", 58, "center"),
        ("Customer", 138, "w"),
        ("Item", 148, "w"),
        ("Quoted", 110, "e"),
    ]:
        order_tree.heading(col, text=col, anchor="center")
        order_tree.column(col, width=width, minwidth=width, stretch=False, anchor=anchor)
    order_tree.pack(fill="both", expand=True, padx=10, pady=10)

    order_button_row = ctk.CTkFrame(orders_panel, fg_color="transparent")
    order_button_row.pack(fill="x", padx=18, pady=(0, 18))

    preview_hero = ctk.CTkFrame(preview_panel, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
    preview_hero.pack(fill="x", pady=(0, 14))
    ctk.CTkLabel(preview_hero, text="Receipt Preview", font=("Georgia", 26, "bold"), text_color=c["text"]).pack(anchor="w", padx=20, pady=(18, 4))
    preview_meta = ctk.StringVar(value="Choose an order or a receipt from the list.")
    ctk.CTkLabel(preview_hero, textvariable=preview_meta, font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=20, pady=(0, 16))

    preview_card = ctk.CTkFrame(preview_panel, fg_color=c["card_soft"], corner_radius=28, border_width=1, border_color=c["border"])
    preview_card.pack(fill="x")

    receipt_badge = ctk.StringVar(value="RECEIPT PREVIEW")
    ctk.CTkLabel(preview_card, textvariable=receipt_badge, font=("Segoe UI Semibold", 11), text_color=PINK).pack(anchor="w", padx=22, pady=(18, 4))
    preview_title = ctk.StringVar(value="No receipt selected")
    ctk.CTkLabel(preview_card, textvariable=preview_title, font=("Segoe UI Semibold", 24), text_color=c["text"]).pack(anchor="w", padx=22)

    top_meta_row = ctk.CTkFrame(preview_card, fg_color="transparent")
    top_meta_row.pack(fill="x", padx=22, pady=(14, 12))
    preview_status = ctk.StringVar(value="Pending")
    preview_generated = ctk.StringVar(value="Not generated yet")
    status_chip = ctk.CTkLabel(top_meta_row, textvariable=preview_status, fg_color=c["selected_bg"], corner_radius=14, text_color=PINK if not is_dark else c["selected_text"], font=("Segoe UI Semibold", 11), padx=12, pady=6)
    status_chip.pack(side="left")
    ctk.CTkLabel(top_meta_row, textvariable=preview_generated, font=("Segoe UI", 10), text_color=c["subtext"]).pack(side="right")

    details_grid = ctk.CTkFrame(preview_card, fg_color="transparent")
    details_grid.pack(fill="x", padx=22, pady=(0, 10))
    details_grid.grid_columnconfigure(0, weight=1)
    details_grid.grid_columnconfigure(1, weight=1)
    details_grid.grid_columnconfigure(2, weight=1)

    detail_vars = {
        "customer": ctk.StringVar(value="-"),
        "order_id": ctk.StringVar(value="-"),
        "item": ctk.StringVar(value="-"),
        "ordered": ctk.StringVar(value="-"),
        "deadline": ctk.StringVar(value="-"),
        "payment": ctk.StringVar(value="-"),
    }

    for idx, (label_text, key) in enumerate([
        ("Customer", "customer"),
        ("Order ID", "order_id"),
        ("Item", "item"),
        ("Date Ordered", "ordered"),
        ("Deadline", "deadline"),
        ("Payment", "payment"),
    ]):
        cell = ctk.CTkFrame(details_grid, fg_color=c["card"], corner_radius=18, border_width=1, border_color=c["border"])
        cell.grid(row=idx // 3, column=idx % 3, sticky="ew", padx=4, pady=4)
        ctk.CTkLabel(cell, text=label_text, font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w", padx=12, pady=(10, 2))
        ctk.CTkLabel(cell, textvariable=detail_vars[key], font=("Segoe UI Semibold", 12), text_color=c["text"]).pack(anchor="w", padx=12, pady=(0, 10))

    amount_card = ctk.CTkFrame(preview_card, fg_color=c["card_pop"], corner_radius=20, border_width=1, border_color=c["border"])
    amount_card.pack(fill="x", padx=22, pady=(6, 12))
    ctk.CTkLabel(amount_card, text="Quoted Total", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(14, 4))
    preview_amount = ctk.StringVar(value="PHP 0.00")
    ctk.CTkLabel(amount_card, textvariable=preview_amount, font=("Georgia", 24, "bold"), text_color=PINK).pack(anchor="w", padx=16, pady=(0, 14))

    notes_card = ctk.CTkFrame(preview_card, fg_color=c["card"], corner_radius=20, border_width=1, border_color=c["border"])
    notes_card.pack(fill="x", padx=22, pady=(0, 22))
    ctk.CTkLabel(notes_card, text="Receipt Notes", font=("Segoe UI Semibold", 12), text_color=c["text"]).pack(anchor="w", padx=16, pady=(14, 4))
    preview_notes = ctk.StringVar(value="Select an order on the left to generate a receipt.")
    ctk.CTkLabel(notes_card, textvariable=preview_notes, font=("Segoe UI", 11), wraplength=520, justify="left", text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(0, 14))

    history_header = ctk.CTkFrame(history_panel, fg_color="transparent")
    history_header.pack(fill="x", padx=18, pady=(18, 8))
    ctk.CTkLabel(history_header, text="Generated Receipts", font=("Segoe UI Semibold", 18), text_color=c["text"]).pack(anchor="w")
    ctk.CTkLabel(history_header, text="Every generated receipt stays here for quick lookup.", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", pady=(4, 0))

    receipt_columns = ("Receipt", "Order ID", "Customer", "Generated")
    history_table_wrap = ctk.CTkFrame(history_panel, fg_color=c["card"], corner_radius=18, border_width=1, border_color=c["border"])
    history_table_wrap.pack(fill="both", expand=True, padx=18, pady=(0, 18))
    receipt_tree = ttk.Treeview(history_table_wrap, columns=receipt_columns, show="headings", height=15, style="Receipt.Treeview")
    for col, width, anchor in [
        ("Receipt", 92, "center"),
        ("Order ID", 72, "center"),
        ("Customer", 120, "w"),
        ("Generated", 130, "center"),
    ]:
        receipt_tree.heading(col, text=col, anchor="center")
        receipt_tree.column(col, width=width, minwidth=width, stretch=False, anchor=anchor)
    receipt_tree.pack(fill="both", expand=True, padx=10, pady=10)

    def clear_order_selection():
        order_tree.selection_remove(order_tree.selection())
        selected_order_id["value"] = None

    def clear_receipt_selection():
        receipt_tree.selection_remove(receipt_tree.selection())
        selected_receipt_id["value"] = None

    def fill_preview(order, receipt_id=None, generated_at=None):
        receipt_badge.set(receipt_id or "RECEIPT PREVIEW")
        preview_title.set(order.get("name", "Customer"))
        preview_status.set(order.get("status", "Pending"))
        preview_generated.set(f"Generated on {generated_at}" if generated_at else "Not generated yet")
        detail_vars["customer"].set(order.get("name", "-"))
        detail_vars["order_id"].set(str(order.get("id", "-")))
        detail_vars["item"].set(order.get("item", "-"))
        detail_vars["ordered"].set(order.get("date_ordered", "-"))
        detail_vars["deadline"].set(order.get("deadline", "-"))
        detail_vars["payment"].set(order.get("payment", "-"))
        preview_amount.set(format_php(order.get("quoted_price", 0)))
        note_lines = [
            f"Sales channel: {order.get('ordered_via', '-')}",
            f"Payment method: {order.get('payment', '-')}",
        ]
        attachment_name = order.get("attachment_name", "").strip()
        if attachment_name:
            note_lines.append(f"Attachment: {attachment_name}")
        preview_notes.set("\n".join(note_lines))

    def show_order_preview(order):
        preview_meta.set("Ready to generate a receipt from this order.")
        fill_preview(order)

    def show_receipt_preview(receipt):
        preview_meta.set(f"Generated on {receipt['generated_at']}")
        fill_preview(receipt["order_snapshot"], receipt["receipt_id"], receipt["generated_at"])

    def get_selected_order():
        selected = order_tree.selection()
        if not selected:
            return None
        selected_id = selected[0]
        for order in orders:
            if str(order.get("id")) == str(selected_id):
                return order
        return None

    def get_selected_receipt():
        selected = receipt_tree.selection()
        if not selected:
            return None
        receipt_id = selected[0]
        for receipt in generated_receipts:
            if receipt["receipt_id"] == receipt_id:
                return receipt
        return None

    def render_orders():
        order_tree.delete(*order_tree.get_children())
        query = search_var.get().strip().lower()
        for order in orders:
            haystack = " ".join([
                str(order.get("id", "")),
                order.get("name", ""),
                order.get("item", ""),
                get_order_category(order),
            ]).lower()
            if query and query not in haystack:
                continue
            order_tree.insert(
                "",
                "end",
                iid=str(order["id"]),
                values=(
                    order["id"],
                    order.get("name", ""),
                    order.get("item", ""),
                    format_php(order.get("quoted_price", 0)),
                )
            )

    def render_receipt_history():
        receipt_tree.delete(*receipt_tree.get_children())
        query = search_var.get().strip().lower()
        for receipt in generated_receipts:
            order = receipt["order_snapshot"]
            haystack = " ".join([
                receipt["receipt_id"],
                str(order.get("id", "")),
                order.get("name", ""),
                order.get("item", ""),
            ]).lower()
            if query and query not in haystack:
                continue
            receipt_tree.insert(
                "",
                "end",
                iid=receipt["receipt_id"],
                values=(
                    receipt["receipt_id"],
                    order.get("id", ""),
                    order.get("name", ""),
                    receipt["generated_at"],
                )
            )

    def generate_receipt():
        order = get_selected_order()
        if not order:
            messagebox.showinfo("Select Order", "Choose an order first to generate a receipt.")
            return

        timestamp = datetime.now().strftime("%m/%d/%Y %I:%M %p")
        receipt = {
            "receipt_id": next_receipt_id(),
            "order_id": order.get("id"),
            "generated_at": timestamp,
            "order_snapshot": dict(order),
        }
        generated_receipts.append(receipt)
        render_receipt_history()
        clear_order_selection()
        receipt_tree.selection_set(receipt["receipt_id"])
        selected_receipt_id["value"] = receipt["receipt_id"]
        show_receipt_preview(receipt)
        messagebox.showinfo("Receipt Generated", f"{receipt['receipt_id']} has been created.")

    def handle_order_select(event=None):
        order = get_selected_order()
        if not order:
            return
        clear_receipt_selection()
        selected_order_id["value"] = order.get("id")
        show_order_preview(order)

    def handle_receipt_select(event=None):
        receipt = get_selected_receipt()
        if not receipt:
            return
        clear_order_selection()
        selected_receipt_id["value"] = receipt["receipt_id"]
        show_receipt_preview(receipt)

    def clear_all_selection():
        clear_order_selection()
        clear_receipt_selection()
        receipt_badge.set("RECEIPT PREVIEW")
        preview_title.set("No receipt selected")
        preview_meta.set("Choose an order or a receipt from the list.")
        preview_status.set("Pending")
        preview_generated.set("Not generated yet")
        for var in detail_vars.values():
            var.set("-")
        preview_amount.set("PHP 0.00")
        preview_notes.set("Select an order on the left to generate a receipt.")

    generate_btn = ctk.CTkButton(order_button_row, text="Generate Receipt", height=42, command=generate_receipt)
    style_primary_button(generate_btn)
    generate_btn.pack(side="left", padx=(0, 8))

    clear_btn = ctk.CTkButton(order_button_row, text="Clear Selection", height=42, command=clear_all_selection)
    style_soft_button(clear_btn)
    clear_btn.pack(side="left")

    order_tree.bind("<<TreeviewSelect>>", handle_order_select)
    receipt_tree.bind("<<TreeviewSelect>>", handle_receipt_select)
    search_var.trace_add("write", lambda *args: (render_orders(), render_receipt_history()))

    render_orders()
    render_receipt_history()

def build_calculator():
    c = get_theme()
    for w in main_frame.winfo_children():
        w.destroy()

    shell = ctk.CTkFrame(main_frame, fg_color=c["bg"])
    shell.pack(fill="both", expand=True, padx=16, pady=12)

    container = ctk.CTkScrollableFrame(
        shell,
        fg_color=c["card"],
        corner_radius=28,
        border_width=1,
        border_color=c["border"],
        scrollbar_button_color=c["card_pop"],
        scrollbar_button_hover_color=PINK_HOVER_SOFT
    )
    container.pack(fill="both", expand=True)

    project_name = tk.StringVar()
    selected_order_name = tk.StringVar(value="Select order")
    saved_project_name = tk.StringVar(value="Select saved project")
    project_type = tk.StringVar(value="Amigurumi")
    labor_rate = tk.StringVar(value="60")
    labor_hours = tk.StringVar(value="2")
    profit_margin = tk.StringVar(value="30")
    platform_fee = tk.StringVar(value="5")
    packaging_cost = tk.StringVar(value="20")
    current_data = {}
    saved_projects = load_saved_calculator_projects()

    presets_by_type = {
        "Amigurumi": ["MC 5 Ply Yarn", "Safety Eyes (Pair)", "Polyfil Stuffing", "Keyring Chain", "Felt Cloth"],
        "Bouquet": ["MC 5 Ply Yarn", "Floral Wire", "Wrapping Paper", "Satin Ribbon", "Glue Stick"],
        "Wearable": ["MC 4 Ply Yarn", "Buttons", "Zipper", "Elastic Band", "Label"],
        "Others": ["MC 5 Ply Yarn", "Glue Stick"]
    }

    header = ctk.CTkFrame(container, fg_color=c["card_soft"], corner_radius=26, border_width=1, border_color=c["border"])
    header.pack(fill="x", padx=12, pady=(12, 12))

    header_left = ctk.CTkFrame(header, fg_color="transparent")
    header_left.pack(side="left", fill="x", expand=True, padx=22, pady=18)

    ctk.CTkLabel(header_left, text="Costing Calculator", font=("Georgia", 28, "bold"), text_color=c["text"]).pack(anchor="w")
    ctk.CTkLabel(
        header_left,
        text="Build a clean quote with materials, labor, packaging, platform fees, and profit margin all in one place.",
        font=("Segoe UI", 12),
        text_color=c["subtext"],
        wraplength=560,
        justify="left"
    ).pack(anchor="w", pady=(8, 0))

    header_actions = ctk.CTkFrame(header, fg_color="transparent")
    header_actions.pack(side="right", padx=18, pady=18)

    open_orders_btn = ctk.CTkButton(header_actions, text="Orders", width=110, command=lambda: show_page("orders"))
    style_soft_button(open_orders_btn)
    open_orders_btn.pack(pady=(0, 8))

    start_sale_btn = ctk.CTkButton(header_actions, text="+ New Sale", width=110, command=lambda: show_page("new_sale"))
    style_primary_button(start_sale_btn)
    start_sale_btn.pack()

    def section(parent, title, subtitle=None):
        wrap = ctk.CTkFrame(parent, fg_color="transparent")
        wrap.pack(fill="x", padx=12, pady=(0, 10))
        card = ctk.CTkFrame(wrap, fg_color=c["card_soft"], corner_radius=24, border_width=1, border_color=c["border"])
        card.pack(fill="x")
        ctk.CTkLabel(card, text=title, font=("Segoe UI Semibold", 18), text_color=c["text"]).pack(anchor="w", padx=20, pady=(16, 4))
        if subtitle:
            ctk.CTkLabel(card, text=subtitle, font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=20, pady=(0, 12))
        return card

    def labeled_entry(parent, label_text, variable, width=None, placeholder=""):
        block = ctk.CTkFrame(parent, fg_color="transparent")
        if width:
            block.configure(width=width)
            block.pack_propagate(False)
        ctk.CTkLabel(block, text=label_text, font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", pady=(0, 6))
        entry = ctk.CTkEntry(block, textvariable=variable, height=42, fg_color=c["input"], border_color=c["border"], corner_radius=14, placeholder_text=placeholder)
        entry.pack(fill="x")
        apply_focus_effect(entry)
        return block, entry

    project_card = section(container, "Project Details", "Name the project, choose the type, and keep notes for the quote.")
    project_grid = ctk.CTkFrame(project_card, fg_color="transparent")
    project_grid.pack(fill="x", padx=20, pady=(0, 18))
    project_grid.grid_columnconfigure(0, weight=1)
    project_grid.grid_columnconfigure(1, weight=1)
    project_grid.grid_columnconfigure(2, weight=1)
    project_grid.grid_columnconfigure(3, weight=1)

    order_block = ctk.CTkFrame(project_grid, fg_color="transparent")
    order_block.grid(row=0, column=0, sticky="ew", padx=(0, 10))
    ctk.CTkLabel(order_block, text="Order", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", pady=(0, 6))
    order_box = ctk.CTkComboBox(
        order_block,
        variable=selected_order_name,
        values=["Select order"],
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14,
        height=42
    )
    order_box.pack(fill="x")

    saved_block = ctk.CTkFrame(project_grid, fg_color="transparent")
    saved_block.grid(row=0, column=1, sticky="ew", padx=(0, 10))
    ctk.CTkLabel(saved_block, text="Saved Project", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", pady=(0, 6))
    saved_project_box = ctk.CTkComboBox(
        saved_block,
        variable=saved_project_name,
        values=["Select saved project"],
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14,
        height=42
    )
    saved_project_box.pack(fill="x")

    name_block, _ = labeled_entry(project_grid, "Project Name", project_name, placeholder="e.g. Frog Amigurumi, Rose Bouquet")
    name_block.grid(row=0, column=2, sticky="ew", padx=(0, 10))

    type_block = ctk.CTkFrame(project_grid, fg_color="transparent")
    type_block.grid(row=0, column=3, sticky="ew")
    ctk.CTkLabel(type_block, text="Project Type", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", pady=(0, 6))
    type_box = ctk.CTkComboBox(
        type_block,
        variable=project_type,
        values=list(presets_by_type.keys()),
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14,
        height=42
    )
    type_box.pack(fill="x")

    notes_wrap = ctk.CTkFrame(project_card, fg_color="transparent")
    notes_wrap.pack(fill="x", padx=20, pady=(0, 14))
    ctk.CTkLabel(notes_wrap, text="Notes", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(anchor="w", pady=(0, 6))
    notes_box = ctk.CTkTextbox(notes_wrap, height=72, border_width=1, border_color=c["border"], corner_radius=16, fg_color=c["input"], text_color=c["text"])
    notes_box.pack(fill="x")
    ctk.CTkLabel(notes_wrap, text="Optional — add customer details, special instructions, or reminders for this quote.", font=("Segoe UI", 10), text_color=c["subtext"]).pack(anchor="w", pady=(4, 0))

    project_actions = ctk.CTkFrame(project_card, fg_color="transparent")
    project_actions.pack(fill="x", padx=20, pady=(0, 14))

    settings_card = section(container, "Labor & Fees", "Use number-only fields so the quote stays clean and accurate.")
    settings_row = ctk.CTkFrame(settings_card, fg_color="transparent")
    settings_row.pack(fill="x", padx=20, pady=(0, 20))

    for idx, (label_text, variable, ph) in enumerate([
        ("Labor Rate (PHP/hr)", labor_rate, "e.g. 60.00"),
        ("Hours Worked", labor_hours, "e.g. 2.5"),
        ("Profit Margin %", profit_margin, "e.g. 30"),
        ("Platform Fee %", platform_fee, "e.g. 5"),
        ("Packaging Cost", packaging_cost, "e.g. 20.00")
    ]):
        block, entry = labeled_entry(settings_row, label_text, variable, width=150, placeholder=ph)
        block.grid(row=0, column=idx, sticky="ew", padx=(0 if idx == 0 else 8, 0))
        settings_row.grid_columnconfigure(idx, weight=1)
        apply_numeric_entry_behavior(entry)

    settings_actions = ctk.CTkFrame(settings_card, fg_color="transparent")
    settings_actions.pack(fill="x", padx=20, pady=(0, 14))

    # ── Fee Library embedded in Calculator ───────────────────────────────
    calc_fee_var = ctk.StringVar(value="Select saved fee...")

    def open_calc_fee_library():
        lib_win = ctk.CTkToplevel(root)
        lib_win.title("Fee Library")
        lib_win.geometry("520x500")
        lib_win.transient(root)
        lib_win.grab_set()

        panel = ctk.CTkScrollableFrame(lib_win, fg_color=c["card"], corner_radius=20, border_width=1, border_color=c["border"])
        panel.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(panel, text="Fee Library", font=("Segoe UI Semibold", 20), text_color=PINK).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(panel, text="Save standard labor rates and fees. Apply one to auto-fill the calculator fields.", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(0, 12))

        list_frame = ctk.CTkFrame(panel, fg_color="transparent")
        list_frame.pack(fill="x", padx=4)

        def render_lib():
            for w in list_frame.winfo_children():
                w.destroy()
            if not fee_library:
                ctk.CTkLabel(list_frame, text="No saved fees yet. Add one below.", font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=12, pady=12)
                return
            for i, fee in enumerate(fee_library):
                row = ctk.CTkFrame(list_frame, fg_color=c["card_soft"], corner_radius=14, border_width=1, border_color=c["border"])
                row.pack(fill="x", pady=4)
                inner = ctk.CTkFrame(row, fg_color="transparent")
                inner.pack(fill="x", padx=14, pady=10)
                ctk.CTkLabel(inner, text=fee["name"], font=("Segoe UI Semibold", 13), text_color=c["text"]).pack(side="left")
                ctk.CTkLabel(inner, text=f"PHP {float(fee['amount']):,.2f}", font=("Segoe UI Semibold", 13), text_color=PINK).pack(side="left", padx=10)
                ctk.CTkLabel(inner, text=fee.get("description", ""), font=("Segoe UI", 10), text_color=c["subtext"]).pack(side="left", expand=True, fill="x")

                def apply_to_calc(f=fee):
                    labor_rate.set(str(f["amount"]))
                    calc_fee_var.set(f["name"])
                    refresh_calc_fee_dropdown()
                    lib_win.destroy()

                def del_lib_fee(idx=i):
                    if messagebox.askyesno("Delete", "Remove this fee from the library?", parent=lib_win):
                        fee_library.pop(idx)
                        render_lib()
                        refresh_calc_fee_dropdown()

                apply_btn = ctk.CTkButton(inner, text="Apply", width=72, height=32, command=apply_to_calc)
                style_soft_button(apply_btn)
                apply_btn.pack(side="right", padx=(6, 0))
                del_btn = ctk.CTkButton(inner, text="🗑", width=38, height=32, command=del_lib_fee)
                style_primary_button(del_btn)
                del_btn.pack(side="right")

        render_lib()

        add_row = ctk.CTkFrame(panel, fg_color=c["card_pop"], corner_radius=16, border_width=1, border_color=c["border"])
        add_row.pack(fill="x", padx=4, pady=(14, 0))
        ctk.CTkLabel(add_row, text="Add New Fee Template", font=("Segoe UI Semibold", 12), text_color=c["text"]).pack(anchor="w", padx=14, pady=(12, 6))

        new_fee_name = ctk.CTkEntry(add_row, placeholder_text="Fee name (e.g., Standard Labor, Rush Fee)", height=40, fg_color=c["input"], border_color=c["border"], corner_radius=12)
        new_fee_name.pack(fill="x", padx=14, pady=(0, 6))
        new_fee_amt = ctk.CTkEntry(add_row, placeholder_text="Labor rate / amount (e.g., 150.00)", height=40, fg_color=c["input"], border_color=c["border"], corner_radius=12)
        apply_numeric_entry_behavior(new_fee_amt)
        new_fee_amt.pack(fill="x", padx=14, pady=(0, 6))
        new_fee_desc = ctk.CTkEntry(add_row, placeholder_text="Description (optional, e.g., per hour rate)", height=40, fg_color=c["input"], border_color=c["border"], corner_radius=12)
        new_fee_desc.pack(fill="x", padx=14, pady=(0, 6))

        def save_fee_to_library():
            n = new_fee_name.get().strip()
            a = new_fee_amt.get().strip()
            if not n or not a:
                messagebox.showwarning("Missing Info", "Fee name and amount are required.", parent=lib_win)
                return
            try:
                float(a)
            except ValueError:
                messagebox.showerror("Invalid Amount", "Amount must be a number.", parent=lib_win)
                return
            fee_library.append({"name": n, "amount": a, "description": new_fee_desc.get().strip()})
            new_fee_name.delete(0, "end")
            new_fee_amt.delete(0, "end")
            new_fee_desc.delete(0, "end")
            render_lib()
            refresh_calc_fee_dropdown()

        save_lib_btn = ctk.CTkButton(add_row, text="Save to Library", height=38, command=save_fee_to_library)
        style_primary_button(save_lib_btn)
        save_lib_btn.pack(anchor="w", padx=14, pady=(0, 12))

    def refresh_calc_fee_dropdown():
        names = ["Select saved fee..."] + [f["name"] for f in fee_library]
        calc_fee_dropdown.configure(values=names)
        if calc_fee_var.get() not in names:
            calc_fee_var.set("Select saved fee...")

    def on_calc_fee_selected(choice):
        if choice == "Select saved fee...":
            return
        for fee in fee_library:
            if fee["name"] == choice:
                labor_rate.set(str(fee["amount"]))
                break

    fee_lib_row = ctk.CTkFrame(settings_card, fg_color=c["card_pop"], corner_radius=18, border_width=1, border_color=c["border"])
    fee_lib_row.pack(fill="x", padx=20, pady=(0, 16))

    fee_lib_inner = ctk.CTkFrame(fee_lib_row, fg_color="transparent")
    fee_lib_inner.pack(fill="x", padx=16, pady=12)

    ctk.CTkLabel(fee_lib_inner, text="Saved Fee Template", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(side="left", padx=(0, 10))

    calc_fee_dropdown = ctk.CTkComboBox(
        fee_lib_inner,
        variable=calc_fee_var,
        values=["Select saved fee..."],
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14,
        height=40,
        width=240,
        command=on_calc_fee_selected
    )
    calc_fee_dropdown.pack(side="left", padx=(0, 10))

    fee_lib_open_btn = ctk.CTkButton(fee_lib_inner, text="📋 Fee Library", width=130, height=40, command=open_calc_fee_library)
    style_soft_button(fee_lib_open_btn)
    fee_lib_open_btn.pack(side="left")

    ctk.CTkLabel(
        fee_lib_inner,
        text="Applying a fee auto-fills the Labor Rate above.",
        font=("Segoe UI", 10),
        text_color=c["subtext"]
    ).pack(side="left", padx=(12, 0))
    # ── End Fee Library ───────────────────────────────────────────────────

    materials_card = section(container, "Materials & Supplies", "Add presets quickly, then mix in custom materials when needed.")

    quick_row = ctk.CTkFrame(materials_card, fg_color="transparent")
    quick_row.pack(fill="x", padx=20, pady=(0, 12))

    preset_var = tk.StringVar()
    preset_qty = tk.StringVar(value="1")
    preset_cost = tk.StringVar()

    def make_compact_entry(parent, width, text_var, placeholder, numeric=False):
        entry = ctk.CTkEntry(parent, width=width, textvariable=text_var, placeholder_text=placeholder, height=40, fg_color=c["input"], border_color=c["border"], corner_radius=14)
        apply_focus_effect(entry)
        if numeric:
            apply_numeric_entry_behavior(entry)
        return entry

    ctk.CTkLabel(quick_row, text="Quick Add", font=("Segoe UI Semibold", 12), text_color=c["subtext"]).pack(side="left", padx=(0, 8))
    preset_box = ctk.CTkComboBox(
        quick_row,
        variable=preset_var,
        values=presets_by_type[project_type.get()],
        width=220,
        fg_color=c["input"],
        button_color=PINK,
        dropdown_fg_color=c["card"],
        dropdown_text_color=c["text"],
        border_color=c["border"],
        text_color=c["text"],
        corner_radius=14,
        height=40
    )
    preset_box.pack(side="left", padx=(0, 8))
    preset_box.set(presets_by_type[project_type.get()][0])

    preset_qty_entry = make_compact_entry(quick_row, 86, preset_qty, "Qty (e.g. 3)", numeric=True)
    preset_qty_entry.pack(side="left", padx=(0, 8))
    preset_cost_entry = make_compact_entry(quick_row, 112, preset_cost, "Cost (e.g. 50.00)", numeric=True)
    preset_cost_entry.pack(side="left", padx=(0, 8))

    columns = ("Item", "Qty", "Unit Cost", "Total")
    style = ttk.Style(master=root)
    style.configure("Calc.Treeview", background=c["card"], foreground=c["text"], fieldbackground=c["card"], rowheight=32)
    style.configure("Calc.Treeview.Heading", background=PINK, foreground="white", font=("Segoe UI", 10, "bold"))
    style.map("Calc.Treeview", background=[("selected", PINK_LIGHT)], foreground=[("selected", c["text"])])

    table_wrap = ctk.CTkFrame(materials_card, fg_color=c["card"], corner_radius=22, border_width=1, border_color=c["border"])
    table_wrap.pack(fill="x", padx=20, pady=(0, 12))

    tree = ttk.Treeview(table_wrap, columns=columns, show="headings", height=8, style="Calc.Treeview")
    for col, width in [("Item", 260), ("Qty", 80), ("Unit Cost", 120), ("Total", 120)]:
        tree.heading(col, text=col)
        tree.column(col, width=width, anchor="center" if col != "Item" else "w")

    tree.pack(fill="both", expand=True, padx=10, pady=10)

    custom_row = ctk.CTkFrame(materials_card, fg_color="transparent")
    custom_row.pack(fill="x", padx=20, pady=(0, 12))

    custom_name = tk.StringVar()
    custom_qty = tk.StringVar()
    custom_cost = tk.StringVar()

    name_entry = ctk.CTkEntry(custom_row, textvariable=custom_name, placeholder_text="e.g. Bouquet, Keychain, Doll, Yarn", height=40, fg_color=c["input"], border_color=c["border"], corner_radius=14)
    name_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
    apply_focus_effect(name_entry)

    custom_qty_entry = make_compact_entry(custom_row, 92, custom_qty, "Qty (e.g. 2)", numeric=True)
    custom_qty_entry.pack(side="left", padx=(0, 8))
    custom_cost_entry = make_compact_entry(custom_row, 120, custom_cost, "Unit Cost (e.g. 45.00)", numeric=True)
    custom_cost_entry.pack(side="left", padx=(0, 8))

    summary_card = section(container, "Quote Summary", "Preview the final price and invoice before saving or moving to another page.")
    summary_grid = ctk.CTkFrame(summary_card, fg_color="transparent")
    summary_grid.pack(fill="x", padx=20, pady=(0, 18))

    summary_vars = {
        "materials": ctk.StringVar(value="PHP 0.00"),
        "labor": ctk.StringVar(value="PHP 0.00"),
        "base": ctk.StringVar(value="PHP 0.00"),
        "profit": ctk.StringVar(value="PHP 0.00"),
        "fees": ctk.StringVar(value="PHP 0.00"),
        "final": ctk.StringVar(value="PHP 0.00")
    }

    for idx, (label_text, key) in enumerate([
        ("Materials", "materials"),
        ("Labor", "labor"),
        ("Base Cost", "base"),
        ("Profit", "profit"),
        ("Platform Fees", "fees"),
        ("Final Price", "final")
    ]):
        card = ctk.CTkFrame(summary_grid, fg_color=c["card"], corner_radius=18, border_width=1, border_color=c["border"])
        card.grid(row=idx // 3, column=idx % 3, sticky="nsew", padx=6, pady=6)
        summary_grid.grid_columnconfigure(idx % 3, weight=1)
        ctk.CTkLabel(card, text=label_text, font=("Segoe UI", 11), text_color=c["subtext"]).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(card, textvariable=summary_vars[key], font=("Segoe UI Semibold", 20 if key == "final" else 16), text_color=PINK if key == "final" else c["text"]).pack(anchor="w", padx=16, pady=(0, 14))

    def update_presets(choice=None):
        values = presets_by_type.get(project_type.get(), presets_by_type["Others"])
        preset_box.configure(values=values)
        preset_box.set(values[0] if values else "")

    def refresh_saved_project_choices(selected_name=None):
        project_names = ["Select saved project"] + sorted(saved_projects.keys(), key=str.lower)
        saved_project_box.configure(values=project_names)
        saved_project_name.set(selected_name if selected_name in saved_projects else "Select saved project")

    def refresh_order_choices(selected_name=None):
        order_names = ["Select order"] + [
            f"{order['name']} - {order['item']}"
            for order in orders
        ]
        order_box.configure(values=order_names)
        selected_order_name.set(selected_name if selected_name in order_names else "Select order")

    def insert_material(item_name, quantity, unit_cost):
        total = quantity * unit_cost
        tree.insert("", "end", values=(item_name, f"{quantity:g}", f"{unit_cost:.2f}", f"{total:.2f}"))

    def add_preset():
        try:
            item_name = preset_var.get().strip()
            if not item_name:
                raise ValueError("Choose a preset item first.")
            quantity = parse_required_float(preset_qty.get(), "Preset quantity")
            unit_cost = parse_required_float(preset_cost.get(), "Preset cost")
            if quantity <= 0 or unit_cost < 0:
                raise ValueError("Preset quantity must be greater than 0 and cost cannot be negative.")
            insert_material(item_name, quantity, unit_cost)
            preset_qty.set("1")
            preset_cost.set("")
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))

    quick_add_btn = ctk.CTkButton(quick_row, text="Add Item", width=104, command=add_preset)
    style_soft_button(quick_add_btn)
    quick_add_btn.pack(side="left", padx=(0, 8))

    def add_packaging():
        try:
            cost_value = parse_required_float(packaging_cost.get(), "Packaging cost")
            if cost_value < 0:
                raise ValueError("Packaging cost cannot be negative.")
            insert_material("Packaging", 1, cost_value)
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))

    packaging_btn = ctk.CTkButton(quick_row, text="Add Packaging", width=118, command=add_packaging)
    style_soft_button(packaging_btn)
    packaging_btn.pack(side="left")

    def add_custom():
        try:
            item_name = custom_name.get().strip()
            if not item_name:
                raise ValueError("Custom material name is required.")
            quantity = parse_required_float(custom_qty.get(), "Custom quantity")
            unit_cost = parse_required_float(custom_cost.get(), "Custom cost")
            if quantity <= 0 or unit_cost < 0:
                raise ValueError("Custom quantity must be greater than 0 and cost cannot be negative.")
            insert_material(item_name, quantity, unit_cost)
            custom_name.set("")
            custom_qty.set("")
            custom_cost.set("")
        except ValueError as exc:
            messagebox.showerror("Invalid Input", str(exc))

    add_custom_btn = ctk.CTkButton(custom_row, text="Add Custom", width=108, command=add_custom)
    style_soft_button(add_custom_btn)
    add_custom_btn.pack(side="left", padx=(0, 8))

    def remove_selected():
        selected = tree.selection()
        if not selected:
            messagebox.showinfo("Select Material", "Please choose a material row to remove.")
            return
        for item in selected:
            tree.delete(item)

    remove_btn = ctk.CTkButton(custom_row, text="Remove Selected", width=132, command=remove_selected)
    style_primary_button(remove_btn)
    remove_btn.pack(side="left")

    load_project_btn = ctk.CTkButton(project_actions, text="Load Project", width=118, height=40, command=lambda: load_selected_project())
    style_soft_button(load_project_btn)
    load_project_btn.pack(side="left", padx=(0, 8))

    save_project_card_btn = ctk.CTkButton(project_actions, text="Save Project", width=118, height=40, command=lambda: save_current_project())
    style_primary_button(save_project_card_btn)
    save_project_card_btn.pack(side="left")



    def calculate_totals(show_popup_errors=True):
        try:
            materials_total = 0.0
            material_items = []
            for child in tree.get_children():
                values = tree.item(child, "values")
                line_total = float(values[3])
                materials_total += line_total
                material_items.append(values)

            labor_value = parse_required_float(labor_rate.get(), "Labor rate")
            hours_value = parse_required_float(labor_hours.get(), "Hours worked")
            margin_value = parse_required_float(profit_margin.get(), "Profit margin")
            fee_value = parse_required_float(platform_fee.get(), "Platform fee")

            if labor_value < 0 or hours_value < 0:
                raise ValueError("Labor rate and hours worked cannot be negative.")
            if margin_value < 0 or margin_value >= 100:
                raise ValueError("Profit margin must be between 0 and 99.99.")
            if fee_value < 0:
                raise ValueError("Platform fee cannot be negative.")

            labor_cost = labor_value * hours_value
            base_cost = materials_total + labor_cost
            price_with_profit = base_cost / (1 - (margin_value / 100))
            profit_amount = price_with_profit - base_cost
            fee_amount = price_with_profit * (fee_value / 100)
            final_price = price_with_profit + fee_amount

            # Quantity × price logic for Pcs unit
            qty_raw = preset_qty.get().strip()
            try:
                qty_mult = float(qty_raw)
            except (ValueError, AttributeError):
                qty_mult = 1.0

            summary_vars["materials"].set(f"PHP {materials_total:,.2f}")
            summary_vars["labor"].set(f"PHP {labor_cost:,.2f}")
            summary_vars["base"].set(f"PHP {base_cost:,.2f}")
            summary_vars["profit"].set(f"PHP {profit_amount:,.2f}")
            summary_vars["fees"].set(f"PHP {fee_amount:,.2f}")
            summary_vars["final"].set(f"PHP {final_price:,.2f}")

            # Store in global for Apply to Quote sync
            quoted_price_global["value"] = final_price

            current_data.clear()
            current_data.update({
                "project_name": project_name.get().strip() or "Untitled",
                "type": project_type.get(),
                "date": datetime.now().strftime("%Y-%m-%d"),
                "materials": material_items,
                "labor_rate": labor_value,
                "labor_hours": hours_value,
                "profit_margin": margin_value,
                "platform_fee": fee_value,
                "packaging_cost": parse_required_float(packaging_cost.get(), "Packaging cost"),
                "materials_total": materials_total,
                "labor_cost": labor_cost,
                "base_cost": base_cost,
                "profit_amount": profit_amount,
                "fee_amount": fee_amount,
                "final_price": final_price,
                "notes": notes_box.get("0.0", "end").strip()
            })
            return current_data
        except ValueError as exc:
            if show_popup_errors:
                messagebox.showerror("Invalid Input", str(exc))
            return None

    def load_project_into_form(project_data):
        project_name.set(project_data.get("project_name", ""))
        project_type.set(project_data.get("type", "Amigurumi"))
        labor_rate.set(str(project_data.get("labor_rate", "60")))
        labor_hours.set(str(project_data.get("labor_hours", "2")))
        profit_margin.set(str(project_data.get("profit_margin", "30")))
        platform_fee.set(str(project_data.get("platform_fee", "5")))
        packaging_cost.set(str(project_data.get("packaging_cost", "20")))
        notes_box.delete("0.0", "end")
        notes_box.insert("0.0", project_data.get("notes", ""))
        tree.delete(*tree.get_children())

        for item_name, qty_value, unit_cost_value, total_value in project_data.get("materials", []):
            tree.insert("", "end", values=(item_name, qty_value, unit_cost_value, total_value))

        update_presets()
        calculate_totals(show_popup_errors=False)

    def load_selected_order(choice=None):
        selected_name = selected_order_name.get().strip()
        if not selected_name or selected_name == "Select order":
            return

        selected_order = None
        for order in orders:
            order_label = f"{order['name']} - {order['item']}"
            if order_label == selected_name:
                selected_order = order
                break

        if not selected_order:
            messagebox.showerror("Missing Order", "That order could not be found.")
            refresh_order_choices()
            return

        project_name.set(selected_order.get("item", ""))
        notes_box.delete("0.0", "end")
        notes_lines = [
            f"Customer: {selected_order.get('name', '')}",
            f"Ordered Via: {selected_order.get('ordered_via', '')}",
            f"Payment: {selected_order.get('payment', '')}",
            f"Deadline: {selected_order.get('deadline', '')}",
        ]
        attachment_name = selected_order.get("attachment_name", "").strip()
        if attachment_name:
            notes_lines.append(f"Attachment: {attachment_name}")
        notes_box.insert("0.0", "\n".join(line for line in notes_lines if line.strip()))

    def load_selected_project(choice=None):
        selected_name = saved_project_name.get().strip()
        if not selected_name or selected_name == "Select saved project":
            messagebox.showinfo("Select Project", "Choose a saved project from the dropdown first.")
            return

        project_data = saved_projects.get(selected_name)
        if not project_data:
            messagebox.showerror("Missing Project", "That saved project could not be found.")
            refresh_saved_project_choices()
            return

        load_project_into_form(project_data)
        saved_project_name.set(selected_name)

    def save_current_project():
        name_value = project_name.get().strip()
        if not name_value:
            messagebox.showinfo("Project Name Needed", "Enter a project name before saving.")
            return

        data = calculate_totals()
        if not data:
            return

        saved_projects[name_value] = dict(data)
        try:
            write_saved_calculator_projects(saved_projects)
        except OSError as exc:
            messagebox.showerror("Save Error", str(exc))
            return

        refresh_saved_project_choices(name_value)
        messagebox.showinfo("Saved", "Calculator project saved for editing.")

    def build_invoice_text(data):
        lines = [
            "CROSHEYT QUOTE",
            "----------------------------------------",
            f"Project: {data['project_name']}",
            f"Type:    {data['type']}",
            f"Date:    {data['date']}",
            "----------------------------------------",
            "MATERIALS:"
        ]
        for item_name, qty_value, unit_cost_value, total_value in data["materials"]:
            lines.append(f"{item_name:<18} x{qty_value:<5} PHP {total_value}")
        lines.extend([
            "----------------------------------------",
            f"Materials Total: PHP {data['materials_total']:.2f}",
            f"Labor Cost:      PHP {data['labor_cost']:.2f}",
            f"Base Cost:       PHP {data['base_cost']:.2f}",
            f"Profit Added:    PHP {data['profit_amount']:.2f}",
            f"Platform Fees:   PHP {data['fee_amount']:.2f}",
            "========================================",
            f"FINAL PRICE:     PHP {data['final_price']:.2f}",
            "========================================"
        ])
        if data["notes"]:
            lines.extend(["", "NOTES:", data["notes"]])
        return "\n".join(lines)

    def preview_invoice():
        data = calculate_totals()
        if not data:
            return

        preview = ctk.CTkToplevel(root)
        preview.title("Quote Preview")
        preview.geometry("520x620")
        preview.transient(root)
        preview.grab_set()

        panel = ctk.CTkFrame(preview, fg_color=c["card"], corner_radius=22, border_width=1, border_color=c["border"])
        panel.pack(fill="both", expand=True, padx=18, pady=18)

        ctk.CTkLabel(panel, text="Quote Preview", font=("Segoe UI Semibold", 22), text_color=PINK).pack(anchor="w", padx=18, pady=(18, 10))

        text = ctk.CTkTextbox(panel, fg_color=c["card_soft"], border_width=1, border_color=c["border"], corner_radius=16, text_color=c["text"])
        text.pack(fill="both", expand=True, padx=18, pady=(0, 18))
        text.insert("0.0", build_invoice_text(data))
        text.configure(state="disabled")

        button_row = ctk.CTkFrame(panel, fg_color="transparent")
        button_row.pack(fill="x", padx=18, pady=(0, 18))

        def export_text():
            file_name = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text File", "*.txt")], initialfile=f"{data['project_name']}_quote.txt")
            if not file_name:
                return
            try:
                with open(file_name, "w", encoding="utf-8") as handle:
                    handle.write(build_invoice_text(data))
                messagebox.showinfo("Saved", "Quote preview exported successfully.")
            except OSError as exc:
                messagebox.showerror("Save Error", str(exc))

        export_btn = ctk.CTkButton(button_row, text="Export Text", command=export_text)
        style_soft_button(export_btn)
        export_btn.pack(side="left")

        close_btn = ctk.CTkButton(button_row, text="Close", command=preview.destroy)
        style_primary_button(close_btn)
        close_btn.pack(side="right")

    def save_project_pdf():
        data = calculate_totals()
        if not data:
            return

        file_name = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF File", "*.pdf")],
            initialfile=f"{data['project_name']}_quote.pdf"
        )
        if not file_name:
            return

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

            doc = SimpleDocTemplate(
                file_name,
                pagesize=A4,
                leftMargin=20*mm, rightMargin=20*mm,
                topMargin=18*mm, bottomMargin=18*mm
            )

            PINK_HEX = colors.HexColor("#FB6F92")
            PINK_LIGHT_HEX = colors.HexColor("#FFE5EC")
            DARK_TEXT = colors.HexColor("#4B2E38")
            SUBTEXT = colors.HexColor("#8C6873")
            WHITE = colors.white

            styles = getSampleStyleSheet()

            brand_style = ParagraphStyle("brand", fontSize=22, textColor=PINK_HEX, fontName="Helvetica-Bold", spaceAfter=2)
            meta_style = ParagraphStyle("meta", fontSize=9, textColor=SUBTEXT, fontName="Helvetica", spaceAfter=2)
            section_style = ParagraphStyle("section", fontSize=13, textColor=DARK_TEXT, fontName="Helvetica-Bold", spaceBefore=10, spaceAfter=4)
            label_style = ParagraphStyle("label", fontSize=9, textColor=SUBTEXT, fontName="Helvetica")
            value_style = ParagraphStyle("value", fontSize=11, textColor=DARK_TEXT, fontName="Helvetica-Bold")
            final_style = ParagraphStyle("final", fontSize=16, textColor=PINK_HEX, fontName="Helvetica-Bold")
            note_style = ParagraphStyle("note", fontSize=9, textColor=SUBTEXT, fontName="Helvetica", leading=14)

            story = []

            # Header
            story.append(Paragraph("CROSHEYT", brand_style))
            story.append(Paragraph("Handmade Order Quote", meta_style))
            story.append(HRFlowable(width="100%", thickness=1.5, color=PINK_HEX, spaceAfter=8))

            # Resolve linked order info for richer PDF
            linked_order = None
            selected_order_label = selected_order_name.get().strip()
            for _ord in orders:
                if f"{_ord['name']} - {_ord['item']}" == selected_order_label:
                    linked_order = _ord
                    break

            customer_name = linked_order.get("name", "-") if linked_order else "-"
            order_qty = linked_order.get("quantity", "1") if linked_order else "1"
            order_unit = linked_order.get("unit", "pcs") if linked_order else "pcs"
            order_deadline = linked_order.get("deadline", "-") if linked_order else "-"

            # Project Info block
            info_data = [
                [Paragraph("<b>Project</b>", label_style), Paragraph(data["project_name"], value_style),
                 Paragraph("<b>Type</b>", label_style), Paragraph(data["type"], value_style)],
                [Paragraph("<b>Date</b>", label_style), Paragraph(data["date"], value_style),
                 Paragraph("<b>Customer</b>", label_style), Paragraph(customer_name, value_style)],
                [Paragraph("<b>Qty / Unit</b>", label_style), Paragraph(f"{order_qty} {order_unit}", value_style),
                 Paragraph("<b>Deadline</b>", label_style), Paragraph(order_deadline, value_style)],
            ]
            info_table = Table(info_data, colWidths=[28*mm, 60*mm, 28*mm, 60*mm])
            info_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PINK_LIGHT_HEX),
                ("ROUNDEDCORNERS", [6]),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            story.append(info_table)
            story.append(Spacer(1, 8*mm))

            # Materials table
            story.append(Paragraph("Materials & Supplies", section_style))
            mat_header = [
                Paragraph("<b>Item</b>", ParagraphStyle("th", fontSize=10, textColor=WHITE, fontName="Helvetica-Bold")),
                Paragraph("<b>Qty</b>", ParagraphStyle("th", fontSize=10, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_CENTER)),
                Paragraph("<b>Unit Cost</b>", ParagraphStyle("th", fontSize=10, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_RIGHT)),
                Paragraph("<b>Total</b>", ParagraphStyle("th", fontSize=10, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_RIGHT)),
            ]
            mat_rows = [mat_header]
            row_cell = ParagraphStyle("rc", fontSize=10, textColor=DARK_TEXT, fontName="Helvetica")
            row_cell_r = ParagraphStyle("rcr", fontSize=10, textColor=DARK_TEXT, fontName="Helvetica", alignment=TA_RIGHT)
            row_cell_c = ParagraphStyle("rcc", fontSize=10, textColor=DARK_TEXT, fontName="Helvetica", alignment=TA_CENTER)

            for item_name, qty_value, unit_cost_value, total_value in data["materials"]:
                mat_rows.append([
                    Paragraph(str(item_name), row_cell),
                    Paragraph(str(qty_value), row_cell_c),
                    Paragraph(f"PHP {float(unit_cost_value):,.2f}", row_cell_r),
                    Paragraph(f"PHP {float(total_value):,.2f}", row_cell_r),
                ])

            mat_table = Table(mat_rows, colWidths=[80*mm, 22*mm, 38*mm, 38*mm])
            mat_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), PINK_HEX),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PINK_LIGHT_HEX]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#FFD7E1")),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]))
            story.append(mat_table)
            story.append(Spacer(1, 6*mm))

            # Summary block
            story.append(Paragraph("Quote Summary", section_style))
            summary_rows = [
                ["Materials Total", f"PHP {data['materials_total']:,.2f}"],
                ["Labor Cost", f"PHP {data['labor_cost']:,.2f}"],
                ["Base Cost", f"PHP {data['base_cost']:,.2f}"],
                ["Profit Added", f"PHP {data['profit_amount']:,.2f}"],
                ["Platform Fees", f"PHP {data['fee_amount']:,.2f}"],
            ]
            sum_cell = ParagraphStyle("sc", fontSize=10, textColor=DARK_TEXT, fontName="Helvetica")
            sum_cell_r = ParagraphStyle("scr", fontSize=10, textColor=DARK_TEXT, fontName="Helvetica", alignment=TA_RIGHT)
            sum_data = [[Paragraph(r[0], sum_cell), Paragraph(r[1], sum_cell_r)] for r in summary_rows]
            sum_table = Table(sum_data, colWidths=[120*mm, 58*mm])
            sum_table.setStyle(TableStyle([
                ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, PINK_LIGHT_HEX]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#FFD7E1")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(sum_table)
            story.append(Spacer(1, 4*mm))

            # Final price row
            final_data = [[
                Paragraph("FINAL PRICE", ParagraphStyle("fp_l", fontSize=13, textColor=WHITE, fontName="Helvetica-Bold")),
                Paragraph(f"PHP {data['final_price']:,.2f}", ParagraphStyle("fp_r", fontSize=15, textColor=WHITE, fontName="Helvetica-Bold", alignment=TA_RIGHT)),
            ]]
            final_table = Table(final_data, colWidths=[120*mm, 58*mm])
            final_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PINK_HEX),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("ROUNDEDCORNERS", [6]),
            ]))
            story.append(final_table)

            # Notes
            if data.get("notes"):
                story.append(Spacer(1, 6*mm))
                story.append(Paragraph("Notes", section_style))
                story.append(Paragraph(data["notes"].replace("\n", "<br/>"), note_style))

            # Footer
            story.append(Spacer(1, 8*mm))
            story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#FFD7E1")))
            story.append(Paragraph("Generated by Crosheyt · Handmade Order Management", meta_style))

            doc.build(story)
            messagebox.showinfo("Exported", f"PDF quote saved to:\n{file_name}")

        except ImportError:
            messagebox.showerror(
                "Missing Library",
                "reportlab is required for PDF export.\n\nInstall it with:\n  pip install reportlab"
            )
        except Exception as exc:
            messagebox.showerror("Export Error", str(exc))

    def reset_all():
        project_name.set("")
        selected_order_name.set("Select order")
        saved_project_name.set("Select saved project")
        project_type.set("Amigurumi")
        labor_rate.set("60")
        labor_hours.set("2")
        profit_margin.set("30")
        platform_fee.set("5")
        packaging_cost.set("20")
        preset_qty.set("1")
        preset_cost.set("")
        custom_name.set("")
        custom_qty.set("")
        custom_cost.set("")
        notes_box.delete("0.0", "end")
        tree.delete(*tree.get_children())
        for key in summary_vars:
            summary_vars[key].set("PHP 0.00")
        update_presets()

    action_shell = ctk.CTkFrame(container, fg_color="transparent")
    action_shell.pack(fill="x", padx=12, pady=(0, 16))

    action_row = ctk.CTkFrame(action_shell, fg_color=c["card_soft"], corner_radius=22, border_width=1, border_color=c["border"])
    action_row.pack(fill="x")

    ctk.CTkLabel(
        action_row,
        text="Calculate your quote, then export a polished PDF invoice to save or share.",
        font=("Segoe UI", 11),
        text_color=c["subtext"]
    ).pack(side="left", padx=18, pady=14)

    action_buttons = ctk.CTkFrame(action_row, fg_color="transparent")
    action_buttons.pack(side="right", padx=14, pady=10)

    calc_btn = ctk.CTkButton(action_buttons, text="Calculate Quote", width=148, height=42, command=calculate_totals)
    style_primary_button(calc_btn)
    calc_btn.pack(side="left", padx=(0, 8))

    def apply_to_quote():
        data = calculate_totals()
        if not data:
            return
        final = data["final_price"]
        quoted_price_global["value"] = final
        # Sync into the most recently selected order's quoted_price in memory
        count = 0
        selected_order_label = selected_order_name.get().strip()
        for order in orders:
            order_label = f"{order['name']} - {order['item']}"
            if order_label == selected_order_label:
                order["quoted_price"] = final
                count += 1
                break
        msg = f"PHP {final:,.2f} saved to Calculator.\n\nThis price will auto-fill the Quoted Price field when you open New Sale."
        if count:
            msg += f"\n\nAlso synced to order: {selected_order_label}"
        messagebox.showinfo("Applied to Quote", msg)

    apply_quote_btn = ctk.CTkButton(action_buttons, text="✔ Apply to Quote", width=144, height=42, command=apply_to_quote)
    style_soft_button(apply_quote_btn)
    apply_quote_btn.pack(side="left", padx=(0, 8))

    preview_btn = ctk.CTkButton(action_buttons, text="Preview Invoice", width=138, height=42, command=preview_invoice)
    style_soft_button(preview_btn)
    preview_btn.pack(side="left", padx=(0, 8))

    save_btn = ctk.CTkButton(action_buttons, text="Save Project", width=130, height=42, command=save_current_project)
    style_primary_button(save_btn)
    save_btn.pack(side="left", padx=(0, 8))

    export_pdf_btn = ctk.CTkButton(action_buttons, text="⬇ Export PDF", width=134, height=42, command=save_project_pdf)
    style_primary_button(export_pdf_btn)
    export_pdf_btn.pack(side="left", padx=(0, 8))

    reset_btn = ctk.CTkButton(action_buttons, text="New Quote", width=110, height=42, command=reset_all)
    style_soft_button(reset_btn)
    reset_btn.pack(side="left")

    type_box.configure(command=update_presets)
    order_box.configure(command=lambda _: load_selected_order())
    saved_project_box.configure(command=lambda _: load_selected_project())
    update_presets()
    refresh_order_choices()
    refresh_saved_project_choices()
    refresh_calc_fee_dropdown() 

select_page("home")
root.mainloop()