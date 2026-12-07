import tkinter as tk
from tkinter import ttk, font
import json
import sv_ttk
import os

# --- Improved GUI Section ---
class CareerRoadmapApp:

    # --- REFINED PALETTES ---
    PALETTES = {
        'light': {
            "BG_COLOR": "#F5F7FA",
            "PANEL_COLOR": "#FFFFFF",
            "TEXT_COLOR": "#2E4053",
            "PRIMARY_COLOR": "#3498DB",
            "SECONDARY_COLOR": "#2874A6",
            "INSERT_COLOR": "#2E4053",
        },
        'dark': {
            "BG_COLOR": "#212F3D",
            "PANEL_COLOR": "#2C3E50",
            "TEXT_COLOR": "#ECF0F1",
            "PRIMARY_COLOR": "#5DADE2",
            "SECONDARY_COLOR": "#3498DB",
            "INSERT_COLOR": "#ECF0F1",
        }
    }

    PROGRESS_FILE = "progress.json" # For saving progress

    def __init__(self, root):
        self.root = root
        self.root.title("AI Assistant of Career Roadmap")
        self.root.geometry("1200x750")

        # --- 1. Load Career Data from JSON ---
        try:
            global CAREER_DATA
            # --- MODIFIED: Ensure you use the correct JSON file name ---
            # Make sure this file contains the 'skills' list we created
            with open('careers.json', 'r', encoding='utf-8') as f:
                CAREER_DATA = json.load(f)
        except FileNotFoundError:
            print("ERROR: careers.json not found!")
            CAREER_DATA = {}
        except json.JSONDecodeError as e:
            print(f"ERROR: careers.json is not valid JSON! {e}")
            CAREER_DATA = {}

        self.all_careers = sorted(list(CAREER_DATA.keys()))
        self.current_career = None

        # --- 2. Load Progress Tracking ---
        self.load_progress()

        self.theme_var = tk.BooleanVar(value=True)

        # --- 3. Define Fonts ---
        self.title_font = font.Font(family="Segoe UI", size=24, weight="bold")
        self.header_font = font.Font(family="Segoe UI", size=15, weight="bold")
        self.stage_font = font.Font(family="Segoe UI", size=13, weight="bold")
        self.body_font = font.Font(family="Segoe UI", size=11)

        # --- Main Header Frame ---
        header_frame = ttk.Frame(root)
        header_frame.pack(fill='x', pady=(20, 15), padx=40)

        self.title_label = ttk.Label(header_frame, text="🤖 AI Assistant of Career Roadmap",
                                     font=self.title_font)
        self.title_label.pack(side=tk.LEFT, anchor='w')

        self.theme_toggle = ttk.Checkbutton(header_frame,
                                            variable=self.theme_var,
                                            command=self.toggle_theme)
        self.theme_toggle.pack(side=tk.RIGHT, anchor='e', padx=10)

        header_frame.columnconfigure(0, weight=1)

        # --- Main Layout (Resizable Paned Window) ---
        main_pane = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
        main_pane_wrapper = ttk.Frame(root)
        main_pane_wrapper.pack(fill=tk.BOTH, expand=True, padx=40, pady=(0, 20))
        main_pane.pack(fill=tk.BOTH, expand=True)

        # --- 1. Left Navigation Panel ---
        nav_frame = ttk.Frame(main_pane)

        # --- MODIFIED: Search and Filter Section ---
        search_filter_frame = ttk.Frame(nav_frame)
        search_filter_frame.pack(pady=(15, 5), padx=15, fill='x')

        # Frame for the Entry widget
        search_entry_frame = ttk.Frame(search_filter_frame)
        search_entry_frame.pack(fill='x', expand=True)

        self.search_label = ttk.Label(search_entry_frame, text="🔍", font=self.body_font)
        self.search_label.pack(side=tk.LEFT, padx=(0, 5))

        self.search_var = tk.StringVar()
        self.search_bar = ttk.Entry(search_entry_frame, textvariable=self.search_var, font=self.body_font)
        self.search_bar.pack(fill='x', expand=True, side=tk.LEFT)
        self.search_var.trace_add("write", self.filter_careers)

        # --- ADDED: Frame for the Radio buttons ---
        filter_mode_frame = ttk.Frame(search_filter_frame)
        filter_mode_frame.pack(fill='x', expand=True, pady=(5,0))

        self.filter_mode_var = tk.StringVar(value="Career Name")
        
        filter_by_name = ttk.Radiobutton(filter_mode_frame,
                                         text="By Career Name",
                                         variable=self.filter_mode_var,
                                         value="Career Name",
                                         command=self.filter_careers)
        filter_by_name.pack(side=tk.LEFT, padx=5, expand=True)

        filter_by_skill = ttk.Radiobutton(filter_mode_frame,
                                          text="By Skill",
                                          variable=self.filter_mode_var,
                                          value="Skill",
                                          command=self.filter_careers)
        filter_by_skill.pack(side=tk.LEFT, padx=5, expand=True)
        # --- END OF MODIFIED SECTION ---

        # --- 4. Career List (ttk.Treeview) ---
        list_frame = ttk.Frame(nav_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 15))

        self.career_list = ttk.Treeview(list_frame, show='tree', selectmode='browse')
        self.career_list.heading('#0', text='Careers', anchor='w')
        self.career_list.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        list_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.career_list.yview)
        list_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.career_list.config(yscrollcommand=list_scroll.set)

        main_pane.add(nav_frame, weight=1)

        # --- 2. Right Content Panel ---
        content_pane = ttk.PanedWindow(main_pane, orient=tk.VERTICAL)
        main_pane.add(content_pane, weight=3)

        # --- 2a. Top-Right: Info Panel ---
        info_frame_container = ttk.Frame(content_pane)
        info_frame_container.columnconfigure(0, weight=1)
        info_frame_container.rowconfigure(1, weight=1)

        self.career_title_label = ttk.Label(info_frame_container,
                                            text="No Career Selected",
                                            font=self.title_font,
                                            anchor='w')
        self.career_title_label.grid(row=0, column=0, sticky='ew', padx=20, pady=(15, 10))

        info_text_frame = ttk.Frame(info_frame_container)
        info_text_frame.grid(row=1, column=0, sticky='nsew', padx=0, pady=0)

        self.info_text = tk.Text(info_text_frame, wrap='word', font=self.body_font,
                                 relief='flat', padx=20, pady=20,
                                 bd=0, highlightthickness=0)
        self.info_text.pack(fill='both', expand=True, side=tk.LEFT)

        info_scroll = ttk.Scrollbar(info_text_frame, command=self.info_text.yview)
        info_scroll.pack(side='right', fill='y')
        self.info_text.config(yscrollcommand=info_scroll.set)

        content_pane.add(info_frame_container, weight=2)

        # --- 2b. Bottom-Right: Roadmap Panel ---
        roadmap_frame_container = ttk.Frame(content_pane)
        roadmap_frame_container.columnconfigure(0, weight=1)

        self.roadmap_label = ttk.Label(roadmap_frame_container, text="🎯 Roadmap to Your Dream",
                                     font=self.header_font)
        self.roadmap_label.grid(row=0, column=0, sticky='w', padx=15, pady=(15, 10))

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(roadmap_frame_container,
                                            orient='horizontal',
                                            mode='determinate',
                                            variable=self.progress_var)
        self.progress_bar.grid(row=1, column=0, sticky='ew', padx=15, pady=(0, 10))

        roadmap_frame = ttk.Frame(roadmap_frame_container)
        roadmap_frame.grid(row=2, column=0, sticky='nsew', padx=15, pady=(0, 15))
        roadmap_frame.columnconfigure(0, weight=1)
        roadmap_frame.rowconfigure(0, weight=1)

        roadmap_frame_container.rowconfigure(2, weight=1)

        self.roadmap_tree = ttk.Treeview(roadmap_frame, show='headings')
        self.roadmap_tree.grid(row=0, column=0, sticky='nsew')

        roadmap_scroll = ttk.Scrollbar(roadmap_frame, orient=tk.VERTICAL, command=self.roadmap_tree.yview)
        roadmap_scroll.grid(row=0, column=1, sticky='ns')
        self.roadmap_tree.config(yscrollcommand=roadmap_scroll.set)

        self.roadmap_tree['columns'] = ('stage', 'step', 'status')

        self.roadmap_tree.column('#0', width=0, stretch=tk.NO)
        self.roadmap_tree.column('stage', width=180, anchor='w', stretch=tk.NO)
        self.roadmap_tree.column('step', anchor='w')
        self.roadmap_tree.column('status', width=40, anchor='center', stretch=tk.NO)

        self.roadmap_tree.heading('stage', text='Stage', anchor='w')
        self.roadmap_tree.heading('step', text='Key Tasks', anchor='w')
        self.roadmap_tree.heading('status', text='Done', anchor='center')

        content_pane.add(roadmap_frame_container, weight=3)

        # --- 5. Bindings and Initial Load ---
        self.career_list.bind('<<TreeviewSelect>>', self.on_career_select)
        self.roadmap_tree.bind("<Button-1>", self.toggle_task)

        self.toggle_theme()
        self.filter_careers()

    def toggle_theme(self):
        """
        Applies the selected theme (light or dark) using sv_ttk
        and manually colors the tk.Text widget.
        """
        theme_name = 'dark' if self.theme_var.get() else 'light'
        self.palette = self.PALETTES[theme_name]
        p = self.palette

        sv_ttk.set_theme(theme_name)

        toggle_text = "☀️ Light Mode" if theme_name == 'dark' else "🌙 Dark Mode"
        self.theme_toggle.config(text=toggle_text)

        self.root.configure(bg=p["BG_COLOR"])

        self.info_text.configure(
            bg=p["PANEL_COLOR"],
            fg=p["TEXT_COLOR"],
            insertbackground=p["INSERT_COLOR"]
        )

        self.career_title_label.configure(
            background=p["PANEL_COLOR"],
            foreground=p["SECONDARY_COLOR"]
        )

        self.roadmap_tree.tag_configure('task', foreground=p["TEXT_COLOR"], font=self.body_font)

        self.setup_text_tags(p)
        self.on_career_select(None, force_refresh=True)

    def setup_text_tags(self, p):
        """Configure the text tags for the info panel."""
        self.info_text.tag_configure('header_tag',
                                     font=self.header_font,
                                     foreground=p["PRIMARY_COLOR"], spacing3=3, spacing1=12)
        self.info_text.tag_configure('detail_tag',
                                     font=self.body_font,
                                     foreground=p["TEXT_COLOR"], lmargin1=15, lmargin2=15)

        # This creates a hanging indent for bullet points
        self.info_text.tag_configure('detail_tag_bulleted',
                                     font=self.body_font,
                                     foreground=p["TEXT_COLOR"],
                                     lmargin1=15, lmargin2=30)

    def save_progress(self):
        """Saves the current progress_data dict to PROGRESS_FILE."""
        try:
            with open(self.PROGRESS_FILE, 'w', encoding='utf-8') as f:
                savable_data = {
                    career: list(tasks)
                    for career, tasks in self.progress_data.items()
                }
                json.dump(savable_data, f, indent=4)
        except Exception as e:
            print(f"Error saving progress: {e}")

    def load_progress(self):
        """Loads progress from PROGRESS_FILE on startup."""
        if not os.path.exists(self.PROGRESS_FILE):
            self.progress_data = {}
            return

        try:
            with open(self.PROGRESS_FILE, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
                self.progress_data = {
                    career: set(tasks)
                    for career, tasks in loaded_data.items()
                }
        except Exception as e:
            print(f"Error loading progress: {e}")
            self.progress_data = {}

    # --- MODIFIED: This function now handles both filters ---
    def filter_careers(self, *args):
        """
        Filter the career Treeview based on the search bar text
        and the selected filter mode (Career Name or Skill).
        """
        search_term = self.search_var.get().lower().strip()
        filter_mode = self.filter_mode_var.get()
        
        careers_to_show = []

        # 1. Determine the list of careers to show based on the filter
        if not search_term:
            # If search is empty, show all careers
            careers_to_show = self.all_careers
        elif filter_mode == "Career Name":
            # Filter by name (original logic)
            careers_to_show = [
                career for career in self.all_careers
                if search_term in career.lower()
            ]
        elif filter_mode == "Skill":
            # NEW LOGIC: Filter by skill
            for career_name, details in CAREER_DATA.items():
                # Get the 'skills' list, default to empty list
                skills_list = details.get("skills", [])
                
                # Check if any skill in the list contains the search term
                for skill in skills_list:
                    if search_term in skill.lower():
                        careers_to_show.append(career_name)
                        break # Found a match, move to the next career

        # 2. Preserve current selection if it's still in the filtered list
        selected_career = None
        if self.career_list.selection():
            try:
                selected_career_iid = self.career_list.selection()[0]
                selected_career = self.career_list.item(selected_career_iid, 'text')
            except tk.TclError:
                selected_career = None # Item was already deleted, ignore

        # 3. Repopulate the Treeview with the filtered list
        self.career_list.delete(*self.career_list.get_children())
        
        new_selection_iid = None
        for career in careers_to_show:
            self.career_list.insert(parent='', index=tk.END, text=career, iid=career)
            if career == selected_career:
                new_selection_iid = career
        
        # 4. Restore selection or select the first item
        if new_selection_iid:
            # Restore the previously selected item
            self.career_list.selection_set(new_selection_iid)
            self.career_list.see(new_selection_iid)
        elif self.career_list.get_children():
            # If no selection, select the first item in the new list
            first_item = self.career_list.get_children()[0]
            self.career_list.selection_set(first_item)
            self.on_career_select(None) # Trigger event to update panels
        else:
            # No items match the filter, clear the panels
            self.clear_panels()

    def on_career_select(self, event, force_refresh=False):
        """Handle the Treeview selection event."""
        try:
            selected_iid = self.career_list.selection()[0]
            career_name = self.career_list.item(selected_iid, 'text')
        except IndexError:
            # This can happen if the list is empty
            self.clear_panels()
            self.current_career = None
            return

        if not force_refresh and career_name == self.current_career:
            return

        self.current_career = career_name
        career = CAREER_DATA.get(career_name)
        if not career:
            self.clear_panels()
            return

        self.update_info_panel(career, career_name)
        self.update_roadmap_panel(career)

    def clear_panels(self):
        """Clear the info and roadmap panels if no career is selected."""
        self.career_title_label.config(text="No Career Selected")

        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete('1.0', tk.END)
        self.info_text.insert(tk.END, "Select a career from the list to see the details.\n\nOr try a different filter!")
        self.info_text.config(state=tk.DISABLED)

        for item in self.roadmap_tree.get_children():
            self.roadmap_tree.delete(item)

        self.progress_var.set(0)
        self.roadmap_label.config(text="🎯 Interactive Roadmap")

    def update_info_panel(self, career, career_name):
        """Populate the top-right text panel with career info."""
        self.career_title_label.config(text=career_name)

        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete('1.0', tk.END)

        self.info_text.insert(tk.END, "📘 ABOUT THE CAREER\n", 'header_tag')
        self.info_text.insert(tk.END, f"{career.get('about', 'N/A')}\n\n", 'detail_tag')

        self.info_text.insert(tk.END, "💡 WHY CHOOSE IT\n", 'header_tag')
        self.info_text.insert(tk.END, f"{career.get('why', 'N/A')}\n\n", 'detail_tag')

        self.info_text.insert(tk.END, "📈 FUTURE SCOPE\n", 'header_tag')
        self.info_text.insert(tk.END, f"{career.get('future', 'N/A')}\n\n", 'detail_tag')

        self.info_text.insert(tk.END, "💰 SALARY INFO\n", 'header_tag')
        self.info_text.insert(tk.END, f"{career.get('salary', 'N/A')}\n\n", 'detail_tag')

        # --- MODIFIED: Use the correct 'growth_path' key ---
        if 'growth_path' in career and career['growth_path']:
            self.info_text.insert(tk.END, "🎯 CAREER GROWTH\n", 'header_tag')
            for item in career['growth_path']:
                self.info_text.insert(tk.END, f"•  {item}\n", 'detail_tag_bulleted')
            self.info_text.insert(tk.END, "\n", 'detail_tag')

        self.info_text.insert(tk.END, "🏢 TOP COMPANIES\n", 'header_tag')
        self.info_text.insert(tk.END, f"{career.get('companies', 'N/A')}\n\n", 'detail_tag')

        self.info_text.insert(tk.END, "👔 POSSIBLE ROLES\n", 'header_tag')
        self.info_text.insert(tk.END, f"{career.get('positions', 'N/A')}\n\n", 'detail_tag')

        self.info_text.config(state=tk.DISABLED)
        self.info_text.yview_moveto(0.0)

    def update_roadmap_panel(self, career):
        """Populate the roadmap and update the progress bar."""
        for item in self.roadmap_tree.get_children():
            self.roadmap_tree.delete(item)

        progress_set = self.progress_data.get(self.current_career, set())
        total_tasks = 0

        # --- MODIFIED: Use .get to avoid errors if 'roadmap' is missing ---
        for level in career.get('roadmap', []):
            stage_id = self.roadmap_tree.insert(parent='',
                                                index=tk.END,
                                                values=(level['stage'], '', ''))

            total_tasks += len(level['items'])

            for item in level['items']:
                status_char = '☐'
                item_tags = ('task',)
                if item in progress_set:
                    status_char = '✅'
                    item_tags = ('task', 'checked')

                self.roadmap_tree.insert(parent=stage_id,
                                         index=tk.END,
                                         values=('', item, status_char),
                                         tags=item_tags)
            self.roadmap_tree.item(stage_id, open=True)

        completed_tasks = len(progress_set)

        if total_tasks > 0:
            progress_percentage = (completed_tasks / total_tasks) * 100
            self.progress_var.set(progress_percentage)
            self.roadmap_label.config(text=f"🎯 Roadmap to Your Dream ({completed_tasks}/{total_tasks} Complete)")
        else:
            self.progress_var.set(0)
            self.roadmap_label.config(text="🎯 Roadmap to Your Dream")

    def toggle_task(self, event):
        """Toggles the 'checked' state of a clicked roadmap item."""
        try:
            item_id = self.roadmap_tree.identify_row(event.y)
            if not item_id:
                return

            tags = list(self.roadmap_tree.item(item_id, 'tags'))

            if 'task' in tags:
                values = self.roadmap_tree.item(item_id, 'values')
                item_text = values[1]

                progress_set = self.progress_data.setdefault(self.current_career, set())

                if 'checked' in tags:
                    tags.remove('checked')
                    if item_text in progress_set:
                        progress_set.remove(item_text)
                else:
                    tags.append('checked')
                    progress_set.add(item_text)

                self.save_progress()

                # Refresh progress bar and tree visuals
                self.update_roadmap_panel(CAREER_DATA[self.current_career])

        except Exception as e:
            print(f"Error toggling task: {e}")


# --- Main Run ---
if __name__ == "__main__":
    root = tk.Tk()

    sv_ttk.set_theme("dark")

    app = CareerRoadmapApp(root)
    root.mainloop()