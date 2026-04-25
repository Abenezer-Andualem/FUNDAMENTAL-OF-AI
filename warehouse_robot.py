"""
GOAL-BASED AGENT SIMULATION - Fully Working Version
Warehouse Robot: Move Boxes to Shipping Area
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import time

class Robot:
    def __init__(self, name):
        self.name = name
        self.location = "storage"  # storage, moving_to_storage, moving_to_shipping, shipping
        self.boxes_carried = 0
        self.status = "idle"
        self.goal = None
        self.steps_to_goal = 0
        self.current_action = ""
    
    def perceive(self, warehouse):
        """Check what needs to be done"""
        return {
            'boxes_needed': warehouse.target_boxes - warehouse.boxes_in_shipping,
            'boxes_available': warehouse.boxes_in_storage,
            'my_location': self.location,
            'has_box': self.boxes_carried > 0
        }
    
    def decide_goal(self, perception):
        """Decide what to do: get box or deliver box"""
        # If just delivered, return to storage
        if self.location == "shipping" and self.boxes_carried == 0:
            self.goal = "return_to_storage"
            self.steps_to_goal = 2
            self.status = "returning"
            self.current_action = "Returning to storage for next box..."
            self.location = "moving_to_storage"
            return
        
        # If carrying a box, deliver it
        if self.boxes_carried > 0:
            self.goal = "deliver_box"
            if self.location != "moving_to_shipping":
                self.steps_to_goal = 3
                self.status = "moving_to_deliver"
                self.current_action = "Moving to shipping area..."
                self.location = "moving_to_shipping"
            return
        
        # If at storage and boxes available, pick up a box
        if self.location == "storage" and perception['boxes_available'] > 0:
            self.goal = "get_box"
            self.steps_to_goal = 2
            self.status = "moving_to_pickup"
            self.current_action = "Moving to pick up box..."
            self.location = "moving_to_storage"
            return
        
        # If moving to storage but not carrying, continue moving
        if self.location == "moving_to_storage" and self.boxes_carried == 0:
            if self.goal != "get_box":
                self.goal = "get_box"
                self.steps_to_goal = max(1, self.steps_to_goal)
                self.status = "moving_to_pickup"
                self.current_action = "Moving to pick up box..."
            return
        
        # If moving to shipping and carrying, continue moving
        if self.location == "moving_to_shipping" and self.boxes_carried > 0:
            if self.goal != "deliver_box":
                self.goal = "deliver_box"
                self.steps_to_goal = max(1, self.steps_to_goal)
                self.status = "moving_to_deliver"
                self.current_action = "Moving to shipping area..."
            return
        
        # If no boxes available, wait
        if self.location == "storage" and perception['boxes_available'] == 0:
            self.goal = "wait"
            self.status = "idle"
            self.current_action = f"Waiting for boxes... (Storage empty)"
            return
        
        # Default - keep current goal
        if not self.goal:
            self.goal = "wait"
            self.status = "idle"
            self.current_action = "Idle"
    
    def act(self):
        """Do one step toward current goal"""
        if self.goal == "get_box":
            self.steps_to_goal -= 1
            
            if self.steps_to_goal <= 0:
                # Arrived at storage, pick up box
                self.boxes_carried = 1
                self.location = "storage"  # Now at storage with box
                self.status = "has_box"
                self.current_action = "Box picked up! Ready to deliver"
                self.goal = None
                return "box_picked"
            return None
        
        elif self.goal == "deliver_box":
            self.steps_to_goal -= 1
            
            if self.steps_to_goal <= 0:
                # Arrived at shipping, deliver box
                self.boxes_carried = 0
                self.location = "shipping"  # Now at shipping area
                self.status = "delivered"
                self.current_action = "Box delivered!"
                self.goal = None
                return "box_delivered"
            return None
        
        elif self.goal == "return_to_storage":
            self.steps_to_goal -= 1
            
            if self.steps_to_goal <= 0:
                # Returned to storage
                self.location = "storage"
                self.status = "idle"
                self.current_action = "Back at storage, ready for next box"
                self.goal = None
                return "returned_to_storage"
            return None
        
        return None

class Warehouse:
    def __init__(self):
        self.boxes_in_storage = 3
        self.boxes_in_shipping = 0
        self.target_boxes = 5

class WarehouseRobotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Warehouse Robot Simulation")
        self.root.geometry("1100x700")
        self.root.configure(bg='#1a1a2e')
        self.root.minsize(900, 600)
        
        self.robot = Robot("BoxBot")
        self.warehouse = Warehouse()
        self.simulation_running = False
        self.speed = 1.0
        self.after_id = None
        self.step_count = 0
        
        self.setup_gui()
        self.update_display()
    
    def setup_gui(self):
        # Main container
        main_container = tk.Frame(self.root, bg='#1a1a2e')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        header_frame = tk.Frame(main_container, bg='#1a1a2e')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title = tk.Label(header_frame, text="🏭 WAREHOUSE ROBOT SIMULATION", 
                        font=('Arial', 18, 'bold'), fg='#00d4ff', bg='#1a1a2e')
        title.pack()
        
        subtitle = tk.Label(header_frame, text="Goal-Based AI Agent | Transport 5 Boxes to Shipping Area", 
                           font=('Arial', 9), fg='#a0a0a0', bg='#1a1a2e')
        subtitle.pack()
        
        # Main content area
        content_frame = tk.Frame(main_container, bg='#1a1a2e')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side - Visualization
        viz_frame = tk.Frame(content_frame, bg='#16213e', relief=tk.RAISED, bd=2)
        viz_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        viz_title = tk.Label(viz_frame, text="WAREHOUSE VIEW", 
                            font=('Arial', 12, 'bold'), fg='#00d4ff', bg='#16213e')
        viz_title.pack(pady=8)
        
        self.canvas = tk.Canvas(viz_frame, bg='#0f3460', highlightthickness=1, 
                                highlightbackground='#00d4ff', width=700, height=450)
        self.canvas.pack(padx=10, pady=8, fill=tk.BOTH, expand=True)
        
        # Right side - Control Panel with Scrollbar
        control_container = tk.Frame(content_frame, bg='#16213e', relief=tk.RAISED, bd=2, width=320)
        control_container.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(0, 0))
        control_container.pack_propagate(False)
        
        # Create canvas and scrollbar for scrolling
        control_canvas = tk.Canvas(control_container, bg='#16213e', highlightthickness=0)
        scrollbar = tk.Scrollbar(control_container, orient="vertical", command=control_canvas.yview)
        self.scrollable_frame = tk.Frame(control_canvas, bg='#16213e')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: control_canvas.configure(scrollregion=control_canvas.bbox("all"))
        )
        
        control_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=300)
        control_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        control_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel for scrolling
        def on_mousewheel(event):
            control_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        control_canvas.bind("<MouseWheel>", on_mousewheel)
        
        # Add all content to scrollable frame
        self.setup_scrollable_content()
    
    def setup_scrollable_content(self):
        """Setup all content in the scrollable frame"""
        # Robot Status Card
        status_card = tk.LabelFrame(self.scrollable_frame, text="🤖 ROBOT STATUS", 
                                    font=('Arial', 10, 'bold'), fg='#00d4ff', 
                                    bg='#16213e', foreground='#00d4ff')
        status_card.pack(fill=tk.X, padx=8, pady=8)
        
        # Status grid
        status_grid = tk.Frame(status_card, bg='#16213e')
        status_grid.pack(padx=10, pady=8)
        
        # Row 1: Robot Name
        tk.Label(status_grid, text="Name:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=10, anchor=tk.W).grid(row=0, column=0, sticky=tk.W, pady=4)
        self.robot_name_val = tk.Label(status_grid, text="BoxBot", font=('Arial', 9), 
                                       fg='#00d4ff', bg='#16213e', anchor=tk.W)
        self.robot_name_val.grid(row=0, column=1, sticky=tk.W, pady=4)
        
        # Row 2: Status
        tk.Label(status_grid, text="Status:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=10, anchor=tk.W).grid(row=1, column=0, sticky=tk.W, pady=4)
        self.status_val = tk.Label(status_grid, text="Idle", font=('Arial', 9), 
                                   fg='#f39c12', bg='#16213e', anchor=tk.W)
        self.status_val.grid(row=1, column=1, sticky=tk.W, pady=4)
        
        # Row 3: Current Action
        tk.Label(status_grid, text="Action:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=10, anchor=tk.W).grid(row=2, column=0, sticky=tk.W, pady=4)
        self.action_val = tk.Label(status_grid, text="None", font=('Arial', 8), 
                                   fg='#2ecc71', bg='#16213e', anchor=tk.W, wraplength=180)
        self.action_val.grid(row=2, column=1, sticky=tk.W, pady=4)
        
        # Row 4: Boxes Carried
        tk.Label(status_grid, text="Carrying:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=10, anchor=tk.W).grid(row=3, column=0, sticky=tk.W, pady=4)
        self.boxes_carried_val = tk.Label(status_grid, text="0", font=('Arial', 9, 'bold'), 
                                          fg='#e74c3c', bg='#16213e', anchor=tk.W)
        self.boxes_carried_val.grid(row=3, column=1, sticky=tk.W, pady=4)
        
        # Row 5: Current Goal
        tk.Label(status_grid, text="Goal:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=10, anchor=tk.W).grid(row=4, column=0, sticky=tk.W, pady=4)
        self.goal_val = tk.Label(status_grid, text="None", font=('Arial', 9), 
                                 fg='#3498db', bg='#16213e', anchor=tk.W)
        self.goal_val.grid(row=4, column=1, sticky=tk.W, pady=4)
        
        # Row 6: Location
        tk.Label(status_grid, text="Location:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=10, anchor=tk.W).grid(row=5, column=0, sticky=tk.W, pady=4)
        self.location_val = tk.Label(status_grid, text="Storage", font=('Arial', 9), 
                                     fg='#9b59b6', bg='#16213e', anchor=tk.W)
        self.location_val.grid(row=5, column=1, sticky=tk.W, pady=4)
        
        # Warehouse Stats Card
        stats_card = tk.LabelFrame(self.scrollable_frame, text="📊 STATISTICS", 
                                   font=('Arial', 10, 'bold'), fg='#00d4ff', 
                                   bg='#16213e', foreground='#00d4ff')
        stats_card.pack(fill=tk.X, padx=8, pady=8)
        
        stats_grid = tk.Frame(stats_card, bg='#16213e')
        stats_grid.pack(padx=10, pady=8)
        
        # Storage boxes
        tk.Label(stats_grid, text="📦 Storage:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=12, anchor=tk.W).grid(row=0, column=0, sticky=tk.W, pady=6)
        self.storage_val = tk.Label(stats_grid, text="3", font=('Arial', 13, 'bold'), 
                                    fg='#e67e22', bg='#16213e', anchor=tk.W)
        self.storage_val.grid(row=0, column=1, sticky=tk.W, pady=6)
        
        # Shipping boxes
        tk.Label(stats_grid, text="🚚 Shipped:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=12, anchor=tk.W).grid(row=1, column=0, sticky=tk.W, pady=6)
        self.shipping_val = tk.Label(stats_grid, text="0", font=('Arial', 13, 'bold'), 
                                     fg='#2ecc71', bg='#16213e', anchor=tk.W)
        self.shipping_val.grid(row=1, column=1, sticky=tk.W, pady=6)
        
        # Progress bar
        tk.Label(stats_grid, text="Progress:", font=('Arial', 9, 'bold'), 
                fg='#e0e0e0', bg='#16213e', width=12, anchor=tk.W).grid(row=2, column=0, sticky=tk.W, pady=6)
        
        progress_frame = tk.Frame(stats_grid, bg='#16213e')
        progress_frame.grid(row=2, column=1, sticky=tk.W, pady=6)
        
        self.progress_bar = ttk.Progressbar(progress_frame, length=120, mode='determinate', 
                                            maximum=self.warehouse.target_boxes, style="green.Horizontal.TProgressbar")
        self.progress_bar.pack()
        
        self.progress_label = tk.Label(progress_frame, text="0/5", font=('Arial', 8), 
                                       fg='#2ecc71', bg='#16213e')
        self.progress_label.pack(pady=2)
        
        # Control Buttons Card
        control_card = tk.LabelFrame(self.scrollable_frame, text="🎮 CONTROLS", 
                                     font=('Arial', 10, 'bold'), fg='#00d4ff', 
                                     bg='#16213e', foreground='#00d4ff')
        control_card.pack(fill=tk.X, padx=8, pady=8)
        
        button_frame = tk.Frame(control_card, bg='#16213e')
        button_frame.pack(padx=10, pady=10)
        
        # Button style
        btn_config = {'font': ('Arial', 9, 'bold'), 'padx': 15, 'pady': 6, 
                      'bd': 0, 'cursor': 'hand2', 'width': 10}
        
        # Start/Pause button
        self.start_pause_btn = tk.Button(button_frame, text="▶ START", command=self.toggle_simulation,
                                         bg='#2ecc71', fg='white', **btn_config)
        self.start_pause_btn.pack(pady=5)
        
        # Step button
        self.step_btn = tk.Button(button_frame, text="⏩ STEP", command=self.step_simulation,
                                  bg='#3498db', fg='white', **btn_config)
        self.step_btn.pack(pady=5)
        
        # Restart button
        self.restart_btn = tk.Button(button_frame, text="🔄 RESTART", command=self.restart_simulation,
                                     bg='#f39c12', fg='white', **btn_config)
        self.restart_btn.pack(pady=5)
        
        # Speed control
        speed_frame = tk.Frame(control_card, bg='#16213e')
        speed_frame.pack(fill=tk.X, padx=10, pady=8)
        
        tk.Label(speed_frame, text="Speed:", font=('Arial', 8, 'bold'), 
                fg='#e0e0e0', bg='#16213e').pack()
        
        self.speed_slider = tk.Scale(speed_frame, from_=0.2, to=2.0, resolution=0.1, 
                                     orient=tk.HORIZONTAL, bg='#16213e', fg='white',
                                     highlightthickness=0, troughcolor='#0f3460',
                                     command=self.change_speed, length=150)
        self.speed_slider.set(1.0)
        self.speed_slider.pack(pady=3)
        
        self.speed_display = tk.Label(speed_frame, text="1.0x", font=('Arial', 8), 
                                      fg='#00d4ff', bg='#16213e')
        self.speed_display.pack()
        
        # Log Card
        log_card = tk.LabelFrame(self.scrollable_frame, text="📝 EVENT LOG", 
                                 font=('Arial', 10, 'bold'), fg='#00d4ff', 
                                 bg='#16213e', foreground='#00d4ff')
        log_card.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        log_frame = tk.Frame(log_card, bg='#16213e')
        log_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        self.log_text = tk.Text(log_frame, height=6, bg='#0f3460', fg='#e0e0e0', 
                                font=('Consolas', 8), wrap=tk.WORD, relief=tk.FLAT)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        log_scrollbar = tk.Scrollbar(log_frame, command=self.log_text.yview)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=log_scrollbar.set)
        
        # Configure log colors
        self.log_text.tag_config("success", foreground="#2ecc71")
        self.log_text.tag_config("error", foreground="#e74c3c")
        self.log_text.tag_config("info", foreground="#3498db")
        self.log_text.tag_config("warning", foreground="#f39c12")
        
        # Initial log message
        self.add_log("System ready! Robot is at storage area", "success")
        self.add_log(f"Goal: Transport {self.warehouse.target_boxes} boxes to shipping", "info")
    
    def draw_warehouse(self):
        """Draw the warehouse with all elements"""
        self.canvas.delete("all")
        
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width < 100:
            width = 700
        if height < 100:
            height = 450
        
        # Calculate section widths
        storage_width = (width - 100) // 2
        shipping_start = storage_width + 100
        
        # Draw Storage Zone
        self.canvas.create_rectangle(50, 60, storage_width, 350, fill='#e67e22', outline='#f39c12', width=3)
        self.canvas.create_text(storage_width//2 + 25, 45, text="📦 STORAGE AREA", 
                                font=('Arial', 12, 'bold'), fill='white')
        
        # Storage boxes count
        self.canvas.create_rectangle(storage_width - 80, 45, storage_width - 10, 70, 
                                     fill='#2c3e50', outline='white', width=1)
        self.canvas.create_text(storage_width - 45, 58, text=f"Count: {self.warehouse.boxes_in_storage}", 
                                font=('Arial', 9, 'bold'), fill='white')
        
        # Draw Shipping Zone
        self.canvas.create_rectangle(shipping_start, 60, width - 50, 350, 
                                     fill='#27ae60', outline='#2ecc71', width=3)
        self.canvas.create_text((shipping_start + width - 50)//2, 45, 
                                text="🚚 SHIPPING AREA", font=('Arial', 12, 'bold'), fill='white')
        
        # Shipping boxes count
        self.canvas.create_rectangle((shipping_start + width - 50)//2 + 30, 45, 
                                     (shipping_start + width - 50)//2 + 100, 70, 
                                     fill='#2c3e50', outline='white', width=1)
        self.canvas.create_text((shipping_start + width - 50)//2 + 65, 58, 
                                text=f"Count: {self.warehouse.boxes_in_shipping}", 
                                font=('Arial', 9, 'bold'), fill='white')
        
        # Draw conveyor belt
        self.canvas.create_line(storage_width, 200, shipping_start, 200, fill='white', width=4, dash=(10, 5))
        self.canvas.create_text((storage_width + shipping_start)//2, 180, 
                                text="CONVEYOR BELT", font=('Arial', 9, 'bold'), fill='#bdc3c7')
        
        # Draw boxes in storage
        box_size = 35
        max_boxes = min(self.warehouse.boxes_in_storage, 12)
        for i in range(max_boxes):
            row = i // 4
            col = i % 4
            x = 65 + col * 45
            y = 100 + row * 45
            if x + box_size < storage_width - 10 and y + box_size < 330:
                self.canvas.create_rectangle(x, y, x+box_size, y+box_size, 
                                            fill='#e74c3c', outline='#c0392b', width=2)
                self.canvas.create_text(x+box_size//2, y+box_size//2, 
                                        text="📦", font=('Arial', 18))
        
        # Draw shipped boxes
        for i in range(min(self.warehouse.boxes_in_shipping, 12)):
            row = i // 4
            col = i % 4
            x = shipping_start + 20 + col * 45
            y = 100 + row * 45
            if x + box_size < width - 60 and y + box_size < 330:
                self.canvas.create_rectangle(x, y, x+box_size, y+box_size, 
                                            fill='#2ecc71', outline='#27ae60', width=2)
                self.canvas.create_text(x+box_size//2, y+box_size//2, 
                                        text="✅", font=('Arial', 18))
        
        # Draw Robot position based on location
        if self.robot.location == "storage":
            robot_x = storage_width // 2 + 25
            robot_y = 280
            location_text = "AT STORAGE"
        elif self.robot.location == "shipping":
            robot_x = (shipping_start + width - 50) // 2
            robot_y = 280
            location_text = "AT SHIPPING"
        elif self.robot.location == "moving_to_storage":
            robot_x = (storage_width // 2 + 25) - 50
            robot_y = 280
            location_text = "MOVING TO STORAGE"
        elif self.robot.location == "moving_to_shipping":
            robot_x = (storage_width + shipping_start) // 2
            robot_y = 280
            location_text = "MOVING TO SHIPPING"
        else:
            robot_x = (storage_width + shipping_start) // 2
            robot_y = 280
            location_text = "IN TRANSIT"
        
        # Robot shadow
        self.canvas.create_oval(robot_x-22, robot_y-22, robot_x+22, robot_y+22, 
                                fill='#2c3e50', outline='')
        
        # Robot body
        self.canvas.create_oval(robot_x-22, robot_y-22, robot_x+22, robot_y+22, 
                                fill='#3498db', outline='#2980b9', width=3)
        
        # Robot face
        self.canvas.create_text(robot_x, robot_y, text="🤖", font=('Arial', 28))
        
        # Robot eyes
        self.canvas.create_oval(robot_x-10, robot_y-8, robot_x-5, robot_y-3, 
                                fill='white', outline='black')
        self.canvas.create_oval(robot_x+5, robot_y-8, robot_x+10, robot_y-3, 
                                fill='white', outline='black')
        
        # Carrying indicator
        if self.robot.boxes_carried > 0:
            # Box being carried
            self.canvas.create_rectangle(robot_x-20, robot_y-48, robot_x+20, robot_y-22, 
                                        fill='#e74c3c', outline='#f1c40f', width=3)
            self.canvas.create_text(robot_x, robot_y-35, text="📦", font=('Arial', 20))
            
            # Carrying label
            self.canvas.create_text(robot_x, robot_y-55, text="CARRYING", 
                                   font=('Arial', 8, 'bold'), fill='#f1c40f')
        
        # Location label
        self.canvas.create_text(robot_x, robot_y+30, text=location_text, 
                               font=('Arial', 8, 'bold'), fill='#00d4ff')
        
        # Status label
        if self.robot.status and self.robot.status != "idle":
            status_display = self.robot.status.replace('_', ' ').upper()
            self.canvas.create_text(robot_x, robot_y+45, text=status_display, 
                                   font=('Arial', 7), fill='#2ecc71')
        
        # Legend
        legend_y = 390
        legend_x = 20
        
        self.canvas.create_rectangle(legend_x, legend_y, legend_x+20, legend_y+20, 
                                    fill='#e74c3c', outline='white', width=2)
        self.canvas.create_text(legend_x+30, legend_y+10, text="Box in Storage", 
                               font=('Arial', 8), fill='white', anchor=tk.W)
        
        self.canvas.create_rectangle(legend_x+180, legend_y, legend_x+200, legend_y+20, 
                                    fill='#2ecc71', outline='white', width=2)
        self.canvas.create_text(legend_x+210, legend_y+10, text="Box Shipped", 
                               font=('Arial', 8), fill='white', anchor=tk.W)
        
        self.canvas.create_rectangle(legend_x+340, legend_y, legend_x+360, legend_y+20, 
                                    fill='#3498db', outline='white', width=2)
        self.canvas.create_text(legend_x+370, legend_y+10, text="Robot", 
                               font=('Arial', 8), fill='white', anchor=tk.W)
    
    def update_display(self):
        """Update all GUI elements"""
        try:
            # Update robot status
            self.robot_name_val.config(text=self.robot.name)
            
            # Format status display
            if self.robot.status == "moving_to_deliver":
                status_display = "MOVING TO SHIPPING"
            elif self.robot.status == "moving_to_pickup":
                status_display = "MOVING TO STORAGE"
            elif self.robot.status == "has_box":
                status_display = "HAS BOX"
            elif self.robot.status == "returning":
                status_display = "RETURNING TO STORAGE"
            elif self.robot.status == "delivered":
                status_display = "BOX DELIVERED"
            else:
                status_display = self.robot.status.replace('_', ' ').title()
            
            self.status_val.config(text=status_display)
            self.action_val.config(text=self.robot.current_action[:35])
            self.boxes_carried_val.config(text=str(self.robot.boxes_carried))
            
            goal_text = self.robot.goal.replace('_', ' ').title() if self.robot.goal else "None"
            self.goal_val.config(text=goal_text)
            
            # Format location display
            if self.robot.location == "moving_to_storage":
                location_display = "Moving to Storage"
            elif self.robot.location == "moving_to_shipping":
                location_display = "Moving to Shipping"
            elif self.robot.location == "storage":
                location_display = "At Storage"
            elif self.robot.location == "shipping":
                location_display = "At Shipping"
            else:
                location_display = self.robot.location.replace('_', ' ').title()
            
            self.location_val.config(text=location_display)
            
            # Update warehouse stats
            self.storage_val.config(text=str(self.warehouse.boxes_in_storage))
            self.shipping_val.config(text=str(self.warehouse.boxes_in_shipping))
            
            # Update progress
            self.progress_bar['value'] = self.warehouse.boxes_in_shipping
            self.progress_label.config(text=f"{self.warehouse.boxes_in_shipping}/{self.warehouse.target_boxes}")
            
            # Change colors
            if self.warehouse.boxes_in_storage == 0:
                self.storage_val.config(fg='#e74c3c')
            else:
                self.storage_val.config(fg='#e67e22')
            
            if self.robot.boxes_carried > 0:
                self.boxes_carried_val.config(fg='#f1c40f')
            else:
                self.boxes_carried_val.config(fg='#e74c3c')
            
            # Draw warehouse
            self.draw_warehouse()
            
            # Check for goal achievement
            if self.warehouse.boxes_in_shipping >= self.warehouse.target_boxes:
                if self.simulation_running:
                    self.pause_simulation()
                    self.add_log("🏆 GOAL ACHIEVED! All boxes delivered!", "success")
                    messagebox.showinfo("Success!", f"🎉 Congratulations!\n\nAll {self.warehouse.target_boxes} boxes delivered successfully!\n\nTotal steps: {self.step_count}")
        
        except Exception as e:
            print(f"Display error: {e}")
    
    def add_log(self, message, tag=None):
        """Add message to event log"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        if tag:
            line_start = self.log_text.index("end-2l")
            line_end = self.log_text.index("end-1c")
            self.log_text.tag_add(tag, line_start, line_end)
        
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def add_boxes_randomly(self):
        """Randomly add new boxes to storage"""
        if random.random() < 0.25:
            new_boxes = random.randint(1, 2)
            self.warehouse.boxes_in_storage += new_boxes
            self.add_log(f"📦 +{new_boxes} new boxes arrived! (Storage: {self.warehouse.boxes_in_storage})", "success")
    
    def simulation_step(self):
        """Perform one simulation step"""
        if not self.simulation_running:
            return
        
        self.step_count += 1
        
        # Random box arrival
        self.add_boxes_randomly()
        
        # Robot perceives and decides
        perception = self.robot.perceive(self.warehouse)
        self.robot.decide_goal(perception)
        
        # Robot acts
        result = self.robot.act()
        
        # Process results
        if result == "box_picked":
            self.warehouse.boxes_in_storage -= 1
            self.add_log(f"✅ Robot picked up a box from storage! Now carrying to shipping", "success")
        
        elif result == "box_delivered":
            self.warehouse.boxes_in_shipping += 1
            self.add_log(f"🎉 Box delivered to shipping area! ({self.warehouse.boxes_in_shipping}/{self.warehouse.target_boxes})", "success")
            # The robot will automatically start returning to storage in the next step
        
        elif result == "returned_to_storage":
            self.add_log(f"🤖 Robot returned to storage. Ready for next box!", "info")
        
        # Log movement progress
        elif self.robot.status == "moving_to_deliver" and self.robot.boxes_carried > 0:
            if self.robot.steps_to_goal > 0:
                self.add_log(f"🚚 Moving to shipping... {self.robot.steps_to_goal} steps remaining", "info")
        
        elif self.robot.status == "moving_to_pickup" and self.robot.boxes_carried == 0:
            if self.robot.steps_to_goal > 0:
                self.add_log(f"🤖 Moving to storage... {self.robot.steps_to_goal} steps remaining", "info")
        
        elif self.robot.status == "returning":
            if self.robot.steps_to_goal > 0:
                self.add_log(f"🔄 Returning to storage... {self.robot.steps_to_goal} steps remaining", "info")
        
        # Update display
        self.update_display()
        
        # Check completion
        if self.warehouse.boxes_in_shipping >= self.warehouse.target_boxes:
            self.pause_simulation()
            return
        
        # Schedule next step
        delay = int(1000 / self.speed)
        self.after_id = self.root.after(delay, self.simulation_step)
    
    def toggle_simulation(self):
        """Toggle between start and pause"""
        if not self.simulation_running:
            self.start_simulation()
        else:
            self.pause_simulation()
    
    def start_simulation(self):
        """Start simulation"""
        if not self.simulation_running:
            self.simulation_running = True
            self.start_pause_btn.config(text="⏸ PAUSE", bg='#e74c3c')
            self.step_btn.config(state=tk.DISABLED)
            self.restart_btn.config(state=tk.DISABLED)
            self.add_log("▶ Simulation started", "success")
            self.simulation_step()
    
    def pause_simulation(self):
        """Pause simulation"""
        self.simulation_running = False
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        
        self.start_pause_btn.config(text="▶ START", bg='#2ecc71')
        self.step_btn.config(state=tk.NORMAL)
        self.restart_btn.config(state=tk.NORMAL)
        self.add_log("⏸ Simulation paused", "warning")
    
    def step_simulation(self):
        """Perform one step manually"""
        if not self.simulation_running:
            self.step_count += 1
            self.add_log(f"--- Manual Step {self.step_count} ---", "info")
            
            # Random box arrival
            self.add_boxes_randomly()
            
            # Robot decision and action
            perception = self.robot.perceive(self.warehouse)
            self.robot.decide_goal(perception)
            result = self.robot.act()
            
            # Process results
            if result == "box_picked":
                self.warehouse.boxes_in_storage -= 1
                self.add_log(f"✅ Box picked up! Now carrying to shipping", "success")
            elif result == "box_delivered":
                self.warehouse.boxes_in_shipping += 1
                self.add_log(f"🎉 Box delivered! ({self.warehouse.boxes_in_shipping}/{self.warehouse.target_boxes})", "success")
            elif result == "returned_to_storage":
                self.add_log(f"🤖 Returned to storage", "info")
            elif self.robot.status == "moving_to_deliver":
                self.add_log(f"🚚 Moving toward shipping... {self.robot.steps_to_goal} steps left", "info")
            elif self.robot.status == "moving_to_pickup":
                self.add_log(f"🤖 Moving toward storage... {self.robot.steps_to_goal} steps left", "info")
            elif self.robot.status == "returning":
                self.add_log(f"🔄 Returning to storage... {self.robot.steps_to_goal} steps left", "info")
            
            self.update_display()
            
            if self.warehouse.boxes_in_shipping >= self.warehouse.target_boxes:
                self.add_log("🏆 GOAL ACHIEVED!", "success")
                messagebox.showinfo("Success", f"🎉 Goal achieved in {self.step_count} steps!")
    
    def restart_simulation(self):
        """Restart simulation from beginning"""
        self.pause_simulation()
        
        # Reset all values
        self.robot = Robot("BoxBot")
        self.warehouse = Warehouse()
        self.step_count = 0
        
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Add restart messages
        self.add_log("🔄 System restarted", "warning")
        self.add_log("Robot reset to storage area", "success")
        self.add_log(f"Goal: Transport {self.warehouse.target_boxes} boxes to shipping", "info")
        self.add_log(f"Storage has {self.warehouse.boxes_in_storage} boxes available", "info")
        
        # Update display
        self.update_display()
        
        # Reset button states
        self.start_pause_btn.config(text="▶ START", bg='#2ecc71', state=tk.NORMAL)
        self.step_btn.config(state=tk.NORMAL)
        self.restart_btn.config(state=tk.NORMAL)
        
        self.add_log("Ready to start! Click START to begin", "info")
    
    def change_speed(self, value):
        """Change simulation speed"""
        self.speed = float(value)
        self.speed_display.config(text=f"{self.speed:.1f}x")

def main():
    root = tk.Tk()
    
    # Create custom style for progress bar
    style = ttk.Style()
    style.theme_use('clam')
    style.configure("green.Horizontal.TProgressbar", background='#2ecc71', troughcolor='#0f3460')
    
    app = WarehouseRobotGUI(root)
    
    def on_closing():
        if app.simulation_running:
            app.pause_simulation()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()